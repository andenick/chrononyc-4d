"""Run on a trusted preview of the private pilot build. No external uploads."""
import argparse
import json
import shutil
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

AREAS = ("union_square", "astoria_33_31", "charlotte_st", "eastern_pkwy")


def check(browser, output, url, width, height):
    page = browser.new_page(viewport=dict(width=width, height=height),
                            has_touch=True, is_mobile=True, device_scale_factor=2)
    page.set_default_timeout(45000)
    errors = []
    page.on("console", lambda m: errors.append(m.text[:160]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)[:160]))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url.split('?')[0]}")
            if r.status >= 400 else None)
    cdp = page.context.new_cdp_session(page)
    rows = []
    page.goto(url.rstrip("/") + "/?pilot=eastern_pkwy", wait_until="domcontentloaded")
    page.wait_for_function("()=>/Tiles: [1-9]/.test(document.querySelector('#hud-tiles-stats')?.textContent)")
    print("Pilot ready",flush=True)
    page.locator('a[href="?review=union_square"]').first.tap()
    for i, area in enumerate(AREAS):
        print(area,flush=True)
        if i:
            page.locator(f'nav a[href="?review={area}"]').tap()
        canvas = page.locator(f'#review-scene[data-area="{area}"][data-state="ready"]')
        canvas.wait_for()
        page.locator("#orbit").tap()
        page.locator('#orbit[aria-pressed="true"]').wait_for()
        canvas.wait_for()
        page.wait_for_function("()=>Number(document.querySelector('#review-scene').dataset.draws)>1")
        def camera():
            return json.loads(canvas.get_attribute("data-camera"))
        box = canvas.bounding_box()
        assert box and 0 <= box["x"] and box["x"]+box["width"] <= width+1
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        cx, cy = round(box["x"] + box["width"]/2), round(box["y"] + box["height"]*.49)

        def capture(name):
            page.wait_for_timeout(330)
            path = output / f"{width}-{area}-{name}.jpg"
            page.screenshot(path=path, quality=89, scale="css")
            return Image.open(path).crop((cx-125, cy-75, cx+125, cy+75)).convert("RGB")

        def gesture(start, end):
            for step in range(6):
                points = [dict(x=round(cx+x+(y-x)*step/5), y=cy, id=j+1)
                          for j,(x,y) in enumerate(zip(start,end))]
                cdp.send("Input.dispatchTouchEvent", dict(type="touchMove" if step else "touchStart",
                                                         touchPoints=points))
            cdp.send("Input.dispatchTouchEvent", dict(type="touchEnd", touchPoints=[]))

        initial = capture("3d")
        home = camera()
        gesture([-42], [42])
        drag = capture("orbit")
        rotated = camera()
        assert rotated["quaternion"] != home["quaternion"], area
        gesture([-36,36], [-79,79])
        pinch = capture("zoom")
        zoomed = camera()
        assert zoomed["projection"][0] > rotated["projection"][0], area
        page.locator("#reset").tap()
        fit = capture("fit")
        assert abs(camera()["projection"][0] - home["projection"][0]) < 1e-6, area
        def delta(a, b):
            return round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,2)
        metrics = dict(area=area, width=width, landmark_meshes=int(canvas.get_attribute("data-mesh-count")),
                       mosaic=canvas.get_attribute("data-displayed-year"),
                       records=page.locator("#study-date").input_value(),
                       zoom_factor=round(zoomed["projection"][0] / rotated["projection"][0], 3),
                       drag=delta(initial,drag), pinch=delta(drag,pinch), fit=delta(pinch,fit))
        print(metrics,errors,flush=True)
        assert min(metrics[k] for k in ("drag","pinch","fit")) > 1
        rows.append(metrics)
    page.close()
    assert not errors, errors
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        results = [row for w,h in [(390,844),(360,800)]
                   for row in check(browser, args.output, args.base_url, w,h)]
        (args.output/"results.json").write_text(json.dumps(results,indent=2)+"\n")
        browser.close()


if __name__ == "__main__":
    main()

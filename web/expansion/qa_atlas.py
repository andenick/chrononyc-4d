"""Verify the offline atlas in Chromium with all outgoing network access disabled.

Use .venv/bin/python web/expansion/qa_atlas.py /path/to/built.html [--screenshots DIR]
"""
import argparse
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def exercise(browser, html, width, height, screenshots):
    errors = []
    requests = []
    mobile = width < 720
    context = browser.new_context(
        viewport={"width": width, "height": height},
        has_touch=mobile, is_mobile=mobile, offline=True, device_scale_factor=2 if mobile else 1,
    )
    page = context.new_page()
    page.set_default_timeout(5500)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("request", lambda r: requests.append(r.url))
    # Load one local document through a mock origin, even with file navigation disabled.
    page.route("https://atlas.invalid/", lambda r: r.fulfill(path=html, content_type="text/html"))
    page.goto("https://atlas.invalid/")

    def hit(selector):
        target = page.locator(selector)
        if mobile:
            target.tap()
        else:
            target.click()

    def inspect_view(name):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if screenshots:
            page.screenshot(path=screenshots / f"{name}-{width}.png")
        assert not errors, errors

    for district in ("union", "astoria"):
        hit("#" + district)
        expect(page.locator("#" + district)).to_have_attribute("aria-pressed", "true")
        expect(page.locator("h1")).to_contain_text("Astoria" if district == "astoria" else "Union Square")
        assert page.locator("header").bounding_box()["y"] >= 0
        inspect_view(district)
        # Local source entries open in the index, even without network access.
        lead = "hist-crossing" if district == "astoria" else "hist-abbott"
        assert page.locator("#leads button").count() >= 2
        hit(f"[data-lead={lead}]")
        expect(page.locator("#results article")).to_have_count(1)
        expect(page.locator("#results")).to_contain_text(lead)
        hit("#close")
        hit("#" + district)
        # Check real map pixels change with scale, overlays and massing.
        canvas = page.locator("#map")
        def raster():
            return canvas.evaluate("""async c => {
                await new Promise(requestAnimationFrame);
                await new Promise(requestAnimationFrame);
                return c.toDataURL()
            }""")

        def position():
            return page.evaluate("({zoom,mx,my,k,width,height,selection:inspected?.id})")
        start = raster()
        initial = position()
        # Pick an actual visible roof from its drawn fill color, independent of
        # the hit test. The inspector must identify that record and its source.
        roof = canvas.evaluate("""c => {
            const data = c.getContext("2d").getImageData(0,0,c.width,c.height).data;
            const midX = Math.floor(c.width/2), midY = Math.floor(c.height/2);
            const isRoof = i => [0x508581,0x77a39d,0x92bab0].includes(
                (data[i]<<16)+(data[i+1]<<8)+data[i+2]
            );
            for(let y=midY; y<c.height*.8; y++){
                for(let x=midX; x<c.width*.76; x++) {
                    const i=4*(y*c.width+x);
                    if([0, 4, -4, c.width*4, -4*c.width].every(delta=>isRoof(i+delta)))
                        return {x:x*c.clientWidth/c.width,y:y*c.clientHeight/c.height};
                }
            }
        }""")
        assert roof
        if mobile:
            canvas.tap(position=roof)
        else:
            canvas.click(position=roof)
        expect(page.locator("#feature")).to_contain_text("5zhs-2jue")
        expect(page.locator("#feature")).to_contain_text("Record ID")
        hit("#view-source")
        expect(page.locator("dialog")).to_be_visible()
        expect(page.locator("#results")).to_contain_text("5zhs-2jue")
        hit("#close")
        hit("#" + district)
        # Real two-pointer gesture using Chromium touch input. Single-point
        # navigation should also work without a touchscreen.
        if mobile:
            touch = context.new_cdp_session(page)
            rect = canvas.bounding_box()
            x, y = rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2
            def pinch(event, half_span):
                fingers = [{"x": x + sign*half_span, "y": y, "id": i}
                           for i, sign in enumerate([-1, 1])] if half_span else []
                touch.send("Input.dispatchTouchEvent", {"type": event, "touchPoints": fingers})
            pinch("touchStart", 25)
            pinch("touchMove", 45)
            pinch("touchMove", 65)
            pinch("touchEnd", 0)
            page.wait_for_function("pointerPositions.size===0 && !frame && zoom>1")
            # Chromium can suppress the next synthetic click during post-pinch
            # gesture disambiguation. Model the user lifting and retargeting.
            page.wait_for_timeout(400)
            touch.detach()
        else:
            canvas.press("ArrowLeft")
        assert start != raster(), "Touch pinch or keyboard pan did not change map"
        hit("#reset")
        restored = raster()
        assert position() == initial, (district, initial, position())
        assert start == restored, (district, width, "Map did not recover after touch or keyboard pan")
        hit("#plus")
        assert start != raster(), "Zoom did not change map"
        hit("#reset")
        assert start == raster(), "Reset did not restore viewport"
        hit("#massing")
        assert start != raster(), "No massing change"
        hit("#history")
        expect(page.locator("#history")).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#history-note")).to_be_visible()
        inspect_view(district + "-history")
        hit("#history")
        hit("#massing")
        # The selection must change when stepping a record and zooming to it.
        hit("#next")
        # Stepping starts near the reference point, rather than an arbitrary
        # partial roof cut by the survey boundary.
        anchor = page.evaluate("inspected.mid")
        assert abs(anchor[0]) < 150 and abs(anchor[1]) < 150, anchor
        first = page.locator("#feature").inner_text()
        assert "BIN" in first and "BBL" in first
        hit("#next")
        assert first != page.locator("#feature").inner_text()
        hit("#locate")
        assert start != raster()
        inspect_view(district + "-selection")
        hit("#reset")
        if district == "astoria":
            page.locator("#lookup").fill("33-02 31 AVENUE")
            hit("#matches button:first-child")
            expect(page.locator("#feature")).to_contain_text("4008898")
            page.locator("#lookup").fill("31 AVENUE · 2024")
            hit("#matches button:first-child")
            expect(page.locator("#feature")).to_contain_text("2024-12-29")
            expect(page.locator("#feature")).to_contain_text("Scheduled days")
        else:
            page.locator("#lookup").fill("George Washington")
            hit("#matches button:first-child")
            expect(page.locator("#feature")).to_contain_text("6rrm-vxj9")

    hit("#sources")
    expect(page.locator("dialog")).to_be_visible()
    rows = page.locator("#results article")
    count = rows.count()
    assert count > 0
    for name in ["#status", "#tier", "#area"]:
        assert page.locator(name).bounding_box()["width"] >= 88, f"Unreadable filter {name}"
    page.locator("#query").fill("5zhs-2jue")
    assert 0 < rows.count() < count
    page.locator("#query").fill("no-such-source-ZZZ")
    assert rows.count() == 0
    page.locator("#query").clear()
    page.locator("#status").select_option(index=1)
    assert 0 < rows.count() < count
    inspect_view("sources")
    page.keyboard.press("Escape")
    expect(page.locator("dialog")).to_be_hidden()
    assert requests == ["https://atlas.invalid/"], requests
    assert not errors, errors
    print(f"{width}×{height} passed. {count} sources, no network subrequests or page errors.")
    context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    assert args.html.is_file(), f"Missing atlas: {args.html}"
    assert "__ATLAS_JSON__" not in args.html.read_text(encoding="utf-8"), "Missing survey data"
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"), headless=True)
        try:
            for size in [(390, 844), (1440, 900)]:
                exercise(browser, args.html.resolve(), *size, args.screenshots)
        finally:
            browser.close()


if __name__ == "__main__":
    main()

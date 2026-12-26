"""Run after npm run build && npm run preview. Requires Playwright and Chromium."""
import argparse
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def run(page, url, output):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.set_default_timeout(90000)
    page.goto(url)
    page.locator("#moment-presets button").first.wait_for()
    hud = page.locator("#hud-tiles-stats")
    inspector = page.locator("#inspector-body")

    def settle(label):
        # HUD refreshes every 20 frames. Wait for streaming and cached shadows.
        page.evaluate("""async () => {
          for (let i=0; i<42; i++) await new Promise(requestAnimationFrame);
        }""")
        stats = hud.inner_text()
        print(label, stats, flush=True)
        assert "Tiles: 0 loaded" not in stats
        assert 0 < int(stats.split("Calls: ")[1]) < 250, stats
        if output:
            page.screenshot(path=output / f"{label}.png")
        assert not errors, errors

    settle("bronx-1977")
    for preset in ("1940 WPA Baseline", "1986 Charlotte Gardens", "2026 Modern"):
        page.get_by_text(preset, exact=True).click()
        settle("bronx-" + preset[:4])
    with page.expect_response("**/eastern_pkwy_buildings.geojson"):
        page.click('[data-pilot="eastern_pkwy"]')
    page.get_by_text("2026 Cultural Spine").click()
    settle("brooklyn-2026")
    mini = page.locator("#minimap canvas")
    for surface, positions in (("3D", [(742, 728), (632, 453)]), ("map", [(113, 84), (201, 138)])):
        for (x, y), lp in zip(positions, ("LP-00821", "LP-01963")):
            if surface == "3D":
                page.mouse.click(x, y)
            else:
                mini.click(position={"x": x, "y": y})
            expect(inspector).to_contain_text(lp)
            expect(page.locator("#inspector-badge")).to_contain_text("v2.0")
            if lp == "LP-00821":
                expect(inspector).to_contain_text("LOCKED OFF")
                expect(inspector.get_by_text("false", exact=True)).to_be_visible()
            print(surface, lp, flush=True)
    page.get_by_text("1924 Ridge & Park").click()
    settle("brooklyn-1924")
    page.get_by_text("2026 Cultural Spine").click()
    page.mouse.move(300, 500)
    page.mouse.down()
    page.mouse.move(725, 500, steps=4)
    page.mouse.up()
    settle("brooklyn-west")
    page.mouse.move(480, 310)
    page.mouse.down()
    page.mouse.move(480, 570, steps=5)
    page.mouse.up()
    page.mouse.wheel(0, 2150)
    settle("brooklyn-overview")
    assert not errors, errors
    print("No console or page errors.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:4173/")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=shutil.which("chromium"),
                                     args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        run(browser.new_page(viewport={"width": 1440, "height": 900}), args.url, args.screenshots)
        browser.close()

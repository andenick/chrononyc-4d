"""Run after npm run build && npm run preview. Requires Playwright and Chromium."""
import argparse
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def run(page, url, output, check_2k=False):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.set_default_timeout(90000)
    desktop_requests = []
    page.on("request", lambda req: desktop_requests.append(req.url) if "/materials_ktx2_2k/" in req.url else None)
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
    rails = page.locator("#toggle-rails")
    expect(rails).to_be_disabled()
    expect(page.locator("#context-banner")).to_contain_text("single dimming estimate")
    expect(page.locator("#rail-note")).to_contain_text("Boston Road")
    for preset in ("1940 WPA Baseline", "1986 Charlotte Gardens", "2026 Modern"):
        page.get_by_text(preset, exact=True).click()
        settle("bronx-" + preset[:4])
        if preset.startswith("1940"):
            expect(rails).to_be_disabled()
            page.click('[data-ortho="1924"]')
            expect(rails).to_be_enabled()
            expect(rails).not_to_be_checked()
            rails.check()
            expect(page.locator("#rail-status")).to_contain_text("Class C")
            rails.uncheck()
            expect(page.locator("#rail-status")).to_be_hidden()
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
    expect(rails).to_be_enabled()
    expect(page.locator("#rail-note")).to_contain_text("Eastern Parkway")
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
    assert not desktop_requests, "The default viewer fetched 2K assets"
    if check_2k:
        tier = page.locator("#btn-pbr-tier")
        status = page.locator("#pbr-tier-status")
        tier.click()
        expect(status).to_have_text("2K active (16 sets)", timeout=150000)
        expect(tier).to_have_attribute("aria-pressed", "true")
        assert len({u for u in desktop_requests if u.endswith(".ktx2")}) == 49
        tier.click()
        expect(status).to_have_text("1K default active", timeout=30000)
        expect(tier).to_have_attribute("aria-pressed", "false")
        print("Verified 1K → 2K → 1K and 49 lazy textures")
    assert not errors, errors
    print("No console or page errors.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:4173/")
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--check-2k", action="store_true", help="Requires the local full desktop pack")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=shutil.which("chromium"),
                                     args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        run(browser.new_page(viewport={"width": 1440, "height": 900}), args.url, args.screenshots, args.check_2k)
        browser.close()

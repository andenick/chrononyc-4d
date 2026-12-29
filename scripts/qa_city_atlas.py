"""Private offline atlas QA. Run with a trusted HTML bundle and a private output folder."""

import argparse
import hashlib
import json
import shutil
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright


YEARS = {"1924", "1951", "1996", "2024"}
SAMPLES = (
    ("BK1602", "Brownsville", "1924", "2024"),
    ("MN0901", "Morningside Heights", "1951", "1996"),
    ("QN0301", "Jackson Heights", "1924", "1951"),
    ("BX0101", "Mott Haven", "1996", "2024"),
    ("SI0202", "New Dorp", "1996", "2024"),
    ("MN1191", "Randall", "1924", "1996"),
)
GAPS = (("SI0301", "1951"), ("SI9591", "1996"), ("SI9593", "1951"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def clip_delta(a, b):
    """Compare interior pixels, omitting both divider positions and the slider."""
    assert a.size == b.size
    w, h = a.size
    assert min(w, h) >= 100, (w, h)
    crop = (int(.36*w), int(.3*h), int(.64*w), int(.7*h))
    diff = ImageChops.difference(a.crop(crop), b.crop(crop))
    return round(sum(ImageStat.Stat(diff).mean) / 3, 3)


def check(browser, path, out, width, height, touch):
    ctx = browser.new_context(viewport={"width": width, "height": height},
                              has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1,
                              offline=True, service_workers="block")
    page = ctx.new_page()
    page.set_default_timeout(10000)
    errors, shots, readings = [], {}, []
    page.on("pageerror", lambda exc: errors.append(str(exc)[:240]))
    page.on("console", lambda m: errors.append(m.text[:240]) if m.type == "error" else None)
    page.on("request", lambda r: errors.append("Unexpected external request " + r.url[:100])
            if r.url.startswith(("http:", "https:")) else None)

    def loc(key):
        return page.locator("#" + key)

    def press(key):
        button = loc(key)
        if key == "level" and button.evaluate("e => e.tagName === 'SELECT'"):
            button.select_option(index=1 - button.evaluate("e => e.selectedIndex"))
        elif touch:
            button.tap()
        else:
            button.click()
        settle()

    def settle():
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

    def shot(label, anchor=None):
        if anchor:
            loc(anchor).scroll_into_view_if_needed()
        settle()
        size = page.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
        assert size[0] <= size[1] + 1 and size[1] == width, (label, size)
        assert not errors, (label, errors)
        name = f"{width}-{label}.png"
        shots[name] = sha(page.screenshot(path=out/name, scale="css", animations="disabled"))

    def option(key, value):
        loc(key).select_option(value=value)
        assert loc(key).input_value() == value, (key, value)

    def ready(key):
        page.wait_for_function("""id => {
          const el = document.getElementById(id)
          return el && el.getAttribute('src') && el.complete && el.naturalWidth > 0
        }""", arg=key)
        return loc(key).evaluate("""async e => {
          await e.decode()
          return [e.naturalWidth, e.naturalHeight]
        }""")

    def frame(code, left, right):
        option("area", code)
        option("left", left)
        option("right", right)

    def swipe(value):
        loc("swipe").fill(str(value))
        settle()
        assert abs(int(loc("swipe").input_value()) - value) <= 2
        # A locator screenshot captures the rendered overlap, including the other layer.
        snap = loc("before").screenshot(scale="css", animations="disabled")
        return Image.open(BytesIO(snap)).convert("RGB")

    def search(query, expected):
        loc("search").fill(query)
        page.wait_for_function(
            "q => document.getElementById('headline').textContent.toLowerCase().includes(q)",
            arg=expected.lower())
        settle()

    try:
        page.set_content(path.read_text(), wait_until="load", timeout=60000)
        loc("area").wait_for()
        assert loc("borough").input_value() == ""
        codes = loc("area").evaluate("e => [...e.options].map(o => o.value).filter(Boolean)")
        assert len(codes) == len(set(codes)) == 262
        assert {v[:2] for v in codes} == {"MN", "BK", "QN", "BX", "SI"}
        for side in ("left", "right"):
            assert set(loc(side).evaluate("e => [...e.options].map(o => o.value)")) == YEARS

        frame("BK1602", "1924", "2024")
        if ready("before")[0] > 256:
            press("level")
        assert ready("before") == ready("after") == [256, 256]
        low = swipe(20)
        shot("BK1602-swipe20", "before")
        high = swipe(80)
        shot("BK1602-swipe80", "before")
        delta = clip_delta(low, high)
        assert delta > 2.0, f"Rendered central area stayed unchanged: {delta}"
        loc("swipe").fill("50")
        for code, expected, left, right in SAMPLES:
            frame(code, left, right)
            assert ready("before") == ready("after") == [256, 256]
            title = loc("title").inner_text().strip()
            assert expected.lower() in title.lower(), (code, title)
            pair = page.evaluate("""() => ['before','after'].map(id =>
                document.getElementById(id).getAttribute('src'))""")
            assert pair[0] != pair[1], (code, "same source on both sides")
            readings.append(dict(area=code, title=title, left=left, right=right,
                                 sources=[sha(v.encode()) for v in pair]))
            shot(code, "before")

        press("level")
        assert ready("before")[0] > 256 and ready("after")[0] > 256
        shot("overview", "before")
        press("level")
        assert ready("before") == ready("after") == [256, 256]
        for code, year in GAPS:
            frame(code, year, "2024")
            assert ready("after") == [256, 256]
            assert loc("before").get_attribute("src") is None, (code, year, "stale left")
            shot(f"{code}-gap-{year}", "after")
            frame(code, "1924", year)
            assert ready("before") == [256, 256]
            assert loc("after").get_attribute("src") is None, (code, year, "stale right")
        frame("BK1602", "1924", "2024")
        assert ready("before") == ready("after") == [256, 256]

        press("archiveTab")
        search("Union Square from Fourth Avenue", "Union Square")
        page.wait_for_function("""() => {
          const p = document.getElementById('picture')
          const img = p?.matches('img') ? p : p?.querySelector('img')
          return img && img.complete && img.naturalWidth > 0 && img.getBoundingClientRect().width > 0
        }""")
        assert loc('back').is_hidden() and loc('more').is_hidden()
        assert loc('search').evaluate('e => e.scrollLeft===0')
        shot("archive-union", "picture")
        press("clear")
        assert loc("search").input_value() == ""
        headline = loc("headline").inner_text()
        press("more")
        page.wait_for_function("old => document.getElementById('headline').innerText !== old",
                               arg=headline)
        shot("archive-next", "headline")
        search("Nouvelle Iorc", "Nouvelle Iorc")
        assert loc("picture").evaluate("""p => {
            const img = p.matches('img') ? p : p.querySelector('img')
            return !img || !img.getAttribute('src')
        }"""), "Withheld reference still displays an image"
        shot("archive-withheld", "headline")
        press("clear")
        press("indexTab")
        eras, tracks = page.locator("#eraGrid article"), page.locator("#tracks li")
        eras.first.wait_for()
        assert eras.count() == 10 and tracks.count() == 12, (eras.count(), tracks.count())
        assert all(s.strip() for s in eras.all_inner_texts() + tracks.all_inner_texts())
        shot("eras", "eraGrid")
        page.locator('#landscape summary').click()
        assert page.locator('#landscape a').count() == 10
        shot('landscape', 'landscape')
        page.locator('#landscape summary').click()
        shot("tracks", "tracks")
        press("compareTab")
        assert ready("before") == ready("after") == [256, 256]
        shot("returned", "before")
        assert not errors, errors
        return dict(width=width, height=height, touch=touch, areas=len(codes), eras=10,
                    tracks=12, views=readings, missing_both_sides=GAPS, swipe_delta=delta,
                    screenshots=shots, errors=errors)
    except Exception:
        print(f"Failure at {width}px, browser errors: {errors}", flush=True)
        page.screenshot(path=out/f"{width}-failure.png", scale="css")
        raise
    finally:
        ctx.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    path = args.html.resolve(strict=True)
    if not __debug__:
        ap.error('Enable Python assertions for browser tests')
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        ap.error('Choose a private output directory outside the repository')
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"html": sha(path.read_bytes()), "views": []}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        report["chromium"] = browser.version
        for w, h, touch in [(390, 844, True), (1360, 900, False)]:
            result = check(browser, path, args.output, w, h, touch)
            print(w, "px", len(result["screenshots"]), "screens verified, swipe delta",
                  result["swipe_delta"], flush=True)
            report["views"].append(result)
        browser.close()
    (args.output/"report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

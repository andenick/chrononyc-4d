"""Compare exact OTI pyramid extents without ever filling the original alpha masks."""
import argparse
import base64
from collections import Counter
import io
import json
from pathlib import Path
import shutil
import time

import numpy as np
from PIL import Image, ImageDraw

if __package__:
    from .city_sample import BASE, SERVICES, digest, private_root, sample_url
else:
    from city_sample import BASE, SERVICES, digest, private_root, sample_url

SOURCE = Path(__file__).resolve().parents[1] / "research/citywide"
LOCAL_PIN = "a5a560468d8dfbe258792f2bf6a76c9bb87d3cfba86c6ebc5ba861a15151ff03"
LEVELS = (14, 15, 16, 17, 18)
SIZE = 256


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source(path, url, fetch):
    """Keep missing HTTP addresses distinct from returned, transparent images."""
    missing = path.with_suffix(path.suffix + ".http")
    require(not (path.is_symlink() or missing.is_symlink()), "Symlink in private cache")
    require(not (path.exists() and missing.exists()), "Conflicting receipts")
    if fetch and not (path.exists() or missing.exists()):
        import requests
        time.sleep(0.4)
        with requests.get(url, timeout=25, allow_redirects=False, stream=True,
                          headers={"User-Agent": "ChronoNYC4D-Research/1.0 (private comparison)"}) as response:
            require(response.status_code in (200, 404), f"HTTP {response.status_code} at {url}")
            body = response.raw.read(1_000_001, decode_content=True)
            require(len(body) <= 1_000_000, "Unexpected response size")
            if response.status_code == 404:
                with missing.open("x") as fp:
                    json.dump(dict(url=url, status=404, sha256=digest(body), size=len(body)), fp)
            else:
                with path.open("xb") as fp:
                    fp.write(body)
    if missing.exists():
        rec = json.loads(missing.read_bytes())
        require(rec["url"] == url and rec["status"] == 404, "Mismatched HTTP receipt")
        return None, rec
    body = path.read_bytes()
    return body, dict(url=url, status=200, sha256=digest(body), size=len(body))


def service(year, cache, fetch):
    url = BASE + SERVICES[year] + "/MapServer?f=pjson"
    raw, rec = source(cache / f"meta{year}.json", url, fetch)
    require(raw is not None, url)
    meta = json.loads(raw)
    grid = meta["tileInfo"]
    require(meta["name"] == SERVICES[year] and grid["rows"] == grid["cols"] == SIZE
            and grid["spatialReference"].get("latestWkid", grid["spatialReference"]["wkid"]) in (3857, 102100)
            and abs(grid["origin"]["x"] + 20037508.342789) < 0.001
            and abs(grid["origin"]["y"] - 20037508.342789) < 0.001, "Unexpected grid")
    lod = {q["level"]: q["resolution"] for q in grid["lods"]}
    for z in LEVELS:
        require(abs(lod[z] * 2 ** (z - 16) - 2.388657) < 0.00001, "Check Web Mercator scale")
    return dict(rec, year=year, item=meta["serviceItemId"], credit=meta["copyrightText"])


def window(tiles, cache, fetch, area, year, z):
    x, y = area["x"], area["y"]
    ref = area["years"][str(year)]
    scale = 2 ** max(0, z - 16)
    parent = 2 ** max(0, 16 - z)
    n = SIZE // parent
    left, top = (x % parent) * n, (y % parent) * n
    span = n * scale
    rgba = Image.new("RGBA", (span, span))
    known = np.zeros((span, span), dtype=bool)
    receipts = []
    for j in range(scale):
        for i in range(scale):
            tx, ty = x * scale // parent + i, y * scale // parent + j
            url = sample_url(year, tx, ty, z)
            if z == 16:
                require(url == ref["url"], "Changed study address")
                body = (tiles / f"{year}-{tx}-{ty}.tile").read_bytes()
                require(digest(body) == ref["sha256"], f"Original changed at {url}")
                rec = dict(url=url, sha256=ref["sha256"], status=200, size=len(body))
            else:
                body, rec = source(cache / f"{year}-{z}-{tx}-{ty}.tile", url, fetch)
            receipts.append(rec)
            if body is None:
                continue
            with Image.open(io.BytesIO(body)) as tile:
                require(tile.size == (SIZE, SIZE) and tile.format in ("PNG", "JPEG"), url)
                region = tile.convert("RGBA").crop((left, top, left+n, top+n))
                rgba.paste(region, (i*n, j*n))
                known[j*n:(j+1)*n, i*n:(i+1)*n] = True
    alpha = np.asarray(rgba.getchannel("A"))
    require(np.all((alpha == 0) | (alpha == 255)), "Nonbinary alpha needs separate review")
    return rgba, known, dict(side=span, source_offset=[left, top], receipts=receipts)


def count(mask, side):
    """Count subpixels on the z16 lattice. Never interpolate color or alpha."""
    if side < SIZE:
        ratio = SIZE // side
        return mask.repeat(ratio, 0).repeat(ratio, 1).astype(int)
    k = side // SIZE
    return mask.reshape(SIZE, k, SIZE, k).sum(axis=(1, 3))


def audit(tiles, cache, fetch, sheets):
    raw = (SOURCE / "local.json").read_bytes()
    require(digest(raw) == LOCAL_PIN, "Review changed study area snapshot")
    cases = []
    services = [service(y, cache, fetch) for y in (1924, 1951, 1996)]
    for area in json.loads(raw):
        for label, ref in area["years"].items():
            if ref["opaque"] == 1:
                continue
            year = int(label)
            case = dict(code=area["code"], year=year, x=area["x"], y=area["y"], levels={})
            layers = {z: window(tiles, cache, fetch, area, year, z) for z in LEVELS}
            gap = np.asarray(layers[16][0].getchannel("A")) == 0
            require(round(1 - gap.mean(), 5) == ref["opaque"], "Original mask differs")
            case["original_missing"] = int(gap.sum())
            # A one-cell fringe test in the original grid, without resizing the provider masks.
            padded = np.pad(~gap, 1)
            edge = np.lib.stride_tricks.sliding_window_view(padded, (3, 3)).any(axis=(2, 3))

            for z, (image, known, rec) in layers.items():
                side = rec["side"]
                support = np.asarray(image.getchannel("A")) == 255
                denom = max(1, side // SIZE) ** 2
                parts = count(support, side)
                rec.update(alpha_sha256=digest(image.getchannel("A").tobytes()) if known.all() else None,
                           opaque=int(support.sum()), transparent=int((known & ~support).sum()),
                           unknown=int((~known).sum()), units_per_pixel=denom,
                           coverage_eq=float(parts.sum()/denom),
                           gap_overlap_eq=float(parts[gap].sum()/denom),
                           gap_unknown_eq=float(count(~known, side)[gap].sum()/denom),
                           gap_interior_eq=float(parts[gap & ~edge].sum()/denom),
                           gap_full=int((parts[gap] == denom).sum()),
                           gap_partial=int(((parts[gap] > 0) & (parts[gap] < denom)).sum()))
                case["levels"][str(z)] = rec
            cases.append(case)
            if sheets:
                draw_sheet(cache, case, layers)
    return dict(local_sha256=LOCAL_PIN, public_export=False,
                source="NYC OTI tiled orthophotos, nominal mosaic years",
                unit="eq = area of one original z16 pixel. HTTP 404 = unknown.",
                services=services, cases=cases)


def draw_sheet(cache, case, layers):
    """Private diagnostic. Only nearest-neighbor sampling is used for display."""
    sheet = Image.new("RGB", (260*len(LEVELS), 290), "white")
    draw = ImageDraw.Draw(sheet)
    for col, (z, (image, known, rec)) in enumerate(layers.items()):
        rgb = np.array(image.convert("RGB"))
        rgb[np.asarray(image.getchannel("A")) == 0] = (20, 63, 106)
        rgb[~known] = (180, 91, 38)
        x = 260*col
        draw.text((x+2, 5), f"{case['code']}  {case['year']}   z{z}", fill="black")
        sheet.paste(Image.fromarray(rgb).resize((SIZE, SIZE), Image.Resampling.NEAREST), (x+2, 25))
    dest = cache / f"{case['code']}-{case['year']}.png"
    require(not dest.is_symlink(), "Review path is a symlink")
    sheet.save(dest)


def verify_atlas(path, report):
    """Inspect the local payload only, without executing HTML or loading remote resources."""
    raw = path.read_bytes()
    marker = b'<script id="payload" type="application/json">'
    require(raw.count(marker) == 1, "Atlas payload missing")
    payload = json.loads(raw.split(marker, 1)[1].split(b"</script>", 1)[0])
    rows = {(a["code"], int(y)): (a, r) for a in payload["areas"]
            for y, r in a["years"].items() if r["opaque"] < 1}
    require(len(rows) == len(report["cases"]), "Atlas gap inventory differs")
    for case in report["cases"]:
        key = (case["code"], case["year"])
        area, r = rows[key]
        original = case["levels"]["16"]
        ref = original["receipts"][0]
        require((area["x"], area["y"]) == (case["x"], case["y"])
                and r["url"] == ref["url"] and r["sha256"] == ref["sha256"]
                and r["opaque"] == round(original["opaque"]/SIZE**2, 5), f"Wrong atlas source {key}")
        if original["opaque"] == 0:
            require("src" not in r, f"Unexpected preview in blank slot {key}")
            continue
        prefix = "data:image/webp;base64,"
        require(r["src"].startswith(prefix), f"Wrong format {key}")
        data = base64.b64decode(r["src"][len(prefix):], validate=True)
        with Image.open(io.BytesIO(data)) as frame:
            require(frame.size == (SIZE, SIZE) and frame.format == "WEBP"
                    and digest(frame.convert("RGBA").getchannel("A").tobytes()) == original["alpha_sha256"],
                    f"Atlas alpha differs at {key}")
    print("Atlas masks verified", len(rows), "HTML SHA-256", digest(raw))


def inspect_viewer(cache, atlas, report):
    """Optional private screenshots with both selectors on the same year to expose gaps."""
    from playwright.sync_api import sync_playwright

    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        ctx = browser.new_context(offline=True, service_workers="block", has_touch=True,
                                  viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda r: errors.append(r.url[:120]) if r.url.startswith(("http:", "https:")) else None)
        page.set_content(atlas.read_text(encoding="utf-8"), timeout=90000)
        for c in report["cases"]:
            code, year = c["code"], str(c["year"])
            for key, value in (("area", code), ("left", year), ("right", year)):
                page.locator("#" + key).select_option(value)
            if "local" not in page.locator("#frame").get_attribute("class").split():
                page.locator("#level").click()
            page.locator("#swipe").fill("100")
            status = "missing" if c["original_missing"] == SIZE**2 else "partial"
            require(page.locator("#mask").inner_text() == year + " " + status, f"Missing warning {code}")
            for selector in ("#before", "#after"):
                node = page.locator(selector)
                if status == "missing":
                    require(node.is_hidden() and node.get_attribute("src") is None, "Stale image")
                else:
                    node.evaluate("el => el.decode()")
            dest = cache / f"app-{code}-{year}.png"
            require(not dest.is_symlink(), "Review path is a symlink")
            page.locator("#frame").screenshot(path=dest, scale="css")
        print("Offline Chromium", browser.version, len(report["cases"]), "touch views")
        browser.close()
    require(not errors, f"Viewer errors or external requests {errors}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tiles", type=Path, help="Original private city_sample.py cache, read only")
    parser.add_argument("cache", type=Path, help="Separate private resolution cache outside checkout")
    parser.add_argument("--browser", action="store_true", help="Inspect trusted --atlas in Chromium offline")
    parser.add_argument("--atlas", type=Path, help="Also compare local alpha masks in a packed private HTML")
    parser.add_argument("--fetch", action="store_true", help="Restore absent OTI receipts")
    parser.add_argument("--sheets", action="store_true", help="Create private inspection sheets in cache")
    parser.add_argument("--candidate", action="store_true", help="Save candidate JSON in cache instead of verifying")
    args = parser.parse_args()
    cache, tiles = private_root(args.cache), private_root(args.tiles)
    require(cache != tiles, "Choose a distinct private cache")
    if args.fetch:
        cache.mkdir(parents=True, exist_ok=True)
    report = audit(tiles, cache, args.fetch, args.sheets)
    if args.atlas:
        verify_atlas(args.atlas, report)
    if args.browser:
        require(args.atlas, "Choose --atlas for browser review")
        inspect_viewer(cache, args.atlas, report)
    if args.candidate:
        with (cache / "candidate.json").open("x", encoding="utf-8") as fp:
            json.dump(report, fp, ensure_ascii=False, indent=2)
            fp.write("\n")
    else:
        require(report == json.loads((SOURCE / "gap-audit.json").read_bytes()),
                "Changed receipts or coverage. Compare a private --candidate before any revision.")
    print(len(report["cases"]), "windows", Counter(r["status"] for c in report["cases"]
          for z in c["levels"].values() for r in z["receipts"]))


if __name__ == "__main__":
    main()

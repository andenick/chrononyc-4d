"""Offline, independent verification of the 16-window intermediate aerial cache."""
import argparse
from base64 import b64decode, b64encode
from collections import Counter
import hashlib
import html
from io import BytesIO
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REG = Path(__file__).resolve().parents[1] / "research/citywide"
AREAS = ("union_square astoria_33_31 charlotte_st eastern_pkwy MN0902 BX0491 BK1061 "
         "QN8081 QN8381 SI0291 BK1091 QN0707 SI9591-1 SI9591-2 BX0291-1 BX0291-2").split()
TERMS = "https://www.nyc.gov/home/terms-of-use.page"
ORG = "yG5s3afENB5iO9fj"
# Source wording and its reader interpretation. The last two are edition labels only.
DATES = {
    "2010": ("April 1–10 outside Manhattan, June 15 in Manhattan.",
             "April 1 - April 10: Bronx, Brooklyn, Queens, Staten Island June 15: Manhattan"),
    "2012": ("March 30–April 6 outside Manhattan, June 15–16 and 20 in Manhattan.",
             "March 30 - April 6: Bronx, Brooklyn, Queens, Staten Island June 15 -16 & June 20: Manhattan"),
    "2014": ("April 1–3 outside Manhattan, April 25 water, June 1 in Manhattan.",
             "April 1 - April 3: Bronx, Brooklyn, Queens, Staten Island April 25: Water June 1: Manhattan"),
    "2016": ("March 26–April 5.", "March 26 - April 5"),
    "2018": ("April 14–May 2.", "April 14 - May 2"),
    "2020": ("State program 2020. No frame date supplied.", "NY State Orthoimagery Program - 2020"),
    "2022": ("Final city mosaic. No frame date supplied.", "This is the final Orthos for all of NYC."),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError("Check " + str(label))


def catalog(folder, year, receipt):
    item, service = [
        (folder / f"{kind}{year}.json").read_bytes() for kind in ("item", "service")]
    require(sha(item) == receipt["item_sha256"] and sha(service) == receipt["service_sha256"], year)
    a, s = json.loads(item), json.loads(service)
    name = "NYC_Orthos_-_2020" if year == "2020" else f"NYC_Orthos_{year}"
    base = f"https://tiles.arcgis.com/tiles/{ORG}/arcgis/rest/services/{name}/MapServer"
    require(a["orgId"] == s["server"] == ORG and a["owner"] == "maps.nyc.data" and
            a["id"] == s["serviceItemId"] and a["access"] == "public" and
            a["type"] == "Map Service" and year in a["title"] and
            receipt["item"] == f"https://www.arcgis.com/sharing/rest/content/items/{a['id']}?f=json" and
            s["name"] == receipt["layer"] == name and a["url"] == receipt["url"] == base, year + " identity")
    description = " ".join(html.unescape(re.sub("<[^>]*>", " ", a["description"])).split())
    require(a["description"] == s["description"] and DATES[year][1] in description and
            receipt["when"] == DATES[year][0], year + " season")
    credit = a["accessInformation"] or (description if year == "2020" else "")
    require(receipt["terms"] == TERMS and f"href='{TERMS}'" in a["licenseInfo"] and
            receipt["credit"] == credit and (s["copyrightText"] or "") == (a["accessInformation"] or "") and
            receipt["export_tiles_allowed"] is s["exportTilesAllowed"] is (year == "2022") and
            receipt["public_export"] is False, year + " terms")
    grid = s["tileInfo"]
    radius = math.pi * 6378137
    require(s["spatialReference"]["latestWkid"] == grid["spatialReference"]["latestWkid"] == 3857 and
            grid["rows"] == grid["cols"] == 256 and abs(grid["origin"]["x"] + radius) < .00001 and
            abs(grid["origin"]["y"] - radius) < .00001, year + " grid")
    for z in (16, 17):
        lod, = [v for v in grid["lods"] if v["level"] == z]
        require(s["minLOD"] <= z <= s["maxLOD"] and
                abs(lod["resolution"] * (256 << z) - 2 * radius) < .01, year + " resolution")
    return base


def geometry(window):
    # Derive half-pixel coordinates from the published WGS84 corners, independently
    # of the acquisition program's use of the original integer pixel offsets.
    code = window["code"]
    west, south, east, north = window["bounds"]
    z = 16 if window["kind"] == "sample" else 17
    def point(lon, lat):
        u = (lon + 180) / 360
        v = .5 - math.asinh(math.tan(math.radians(lat))) / (2 * math.pi)
        pos = np.array([u, v]) * (512 << z)
        require(max(abs(pos - np.rint(pos))) < .001, code + " bounds")
        return np.rint(pos).astype(int).tolist()
    x, y = point(west, north)
    right, bottom = point(east, south)
    size = window["size"] if z == 16 else window["size"] // 2
    require(window["z"] == (16 if z == 16 else 18) and right - x == bottom - y == 2 * size and
            [x, y] == [window[k] * (2 if z == 16 else 1) for k in ("left", "top")], code)
    return z, x, y, size


def pixels(folder, base, coords, tiles, used):
    z, x, y, size = coords
    # Enumerate all source samples, including the neighbor across a half-pixel edge.
    xs = np.arange(x // 2, x // 2 + size + x % 2)
    ys = np.arange(y // 2, y // 2 + size + y % 2)
    data = np.empty((len(ys), len(xs), 4), np.uint8)
    urls = []
    for j in np.unique(ys // 256):
        for i in np.unique(xs // 256):
            url = f"{base}/tile/{z}/{j}/{i}"
            body = (folder / "tiles" / (sha(url.encode()) + ".tile")).read_bytes()
            require(sha(body) == tiles[url], url)
            used.add(url)
            urls.append(url)
            with Image.open(BytesIO(body)) as im:
                require(im.size == (256, 256), url)
                a = np.asarray(im.convert("RGBA"))
                rows, cols = ys // 256 == j, xs // 256 == i
                data[np.ix_(rows, cols)] = a[np.ix_(ys[rows] % 256, xs[cols] % 256)]
    if x % 2 or y % 2:
        # Premultiplied alpha protects transparent edges. Each half step is
        # an equal-weight average, rounded per axis, horizontal before vertical.
        data = np.asarray(Image.fromarray(data).convert("RGBa"), dtype=np.uint16)
        if x % 2:
            data = (data[:, 1:] + data[:, :-1] + 1) // 2
        if y % 2:
            data = (data[1:] + data[:-1] + 1) // 2
        data = np.asarray(Image.frombytes("RGBa", (size, size), data.astype("u1").tobytes()).convert("RGBA"))
    return data, urls


def verify_photo(key, data, photo):
    require(sha(data.tobytes()) == photo["pixels_sha256"], key + " RGBA")
    content = photo["src"].encode("ascii")
    require(sha(content) == photo["encoded_sha256"], key + " encoding")
    out = BytesIO()
    Image.fromarray(data).save(out, format="WEBP", quality=75, method=3)
    require(b64encode(out.getvalue()) == content, key + " WebP")
    with Image.open(BytesIO(b64decode(content, validate=True))) as image:
        decoded = np.asarray(image.convert("RGBA"))
    require(decoded.shape == data.shape and np.array_equal(decoded[:, :, 3], data[:, :, 3]), key + " alpha")
    alpha = data[:, :, 3]
    visible = alpha > 0
    white = visible & (data[:, :, :3].min(axis=2) >= 249)
    dark = visible & (data[:, :, :3].max(axis=2) <= 6)
    require(round(visible.mean(), 6) == photo["coverage"] and round(white.mean(), 6) == photo["white"] and
            white.all(1).sum() == photo["white_rows"] and white.all(0).sum() == photo["white_columns"], key)
    require(visible.any() and not white.all() and not dark.all(), key + " blank")
    error = float(np.abs(data[:, :, :3].astype(int) - decoded[:, :, :3])[visible].mean())
    flags = {}
    if (alpha < 255).any():
        flags.update(transparent=int((alpha == 0).sum()), mixed=int(((alpha > 0) & (alpha < 255)).sum()))
        interior = np.argwhere(alpha[:-8] < 255)
        if len(interior):
            flags["above_last_eight_rows"] = len(interior)
            flags["first_xy"] = interior[0][::-1].tolist()
        flags["empty_rows"] = int((alpha == 0).all(1).sum())
    for reason, mask in [("white", white), ("dark", dark)]:
        if mask.mean() > .04 or mask.all(1).any() or mask.all(0).any():
            flags[reason] = [round(float(mask.mean()), 6), int(mask.all(1).sum()), int(mask.all(0).sum())]
    return flags, error


def contact_sheets(photos, dest):
    """Four private 7 × 4 panels. Magenta marks missing or partially transparent pixels."""
    require(not dest.resolve().is_relative_to(REG.parents[1]), "private sheet destination")
    dest.mkdir(parents=True, exist_ok=False)
    font = ImageFont.load_default(size=14)
    for start in range(0, len(AREAS), 4):
        page = Image.new("RGB", (7 * 224, 4 * 248), "#f5f3ed")
        draw = ImageDraw.Draw(page)
        for row, code in enumerate(AREAS[start:start + 4]):
            for col, year in enumerate(DATES):
                key = f"{code}/{year}"
                with Image.open(BytesIO(b64decode(photos[key]["src"]))) as image:
                    im = image.convert("RGBA")
                preview = Image.new("RGB", im.size, "#e300aa")
                preview.paste(im, mask=im.getchannel("A"))
                x, y = col * 224, row * 248
                page.paste(preview.resize((222, 222), Image.Resampling.LANCZOS), (x, y + 22))
                draw.text((x + 3, y + 3), key, font=font, fill="black")
        page.save(dest / f"phase-{start // 4 + 1}.png")


def audit(folder, sheets=None):
    raw = (folder / "phase-sources.json").read_bytes()
    pin = REG / "phase-sources.json"
    require(raw == pin.read_bytes(), "pinned manifest")
    meta = json.loads(raw)
    photo_bytes = (folder / "photos.json").read_bytes()
    photos = json.loads(photo_bytes)
    original = (REG / "frame-sources.json").read_bytes()
    require(sha(original) == meta["source_manifest"] and meta["approved"] is False and
            meta["public_export"] is False, "inventory or release flags")
    cases = {f"{code}/{year}" for code in AREAS for year in DATES}
    require(set(meta["frames"]) == set(photos) == cases and set(meta["layers"]) == set(DATES), "case list")
    prior = {r["code"]: r for r in json.loads(original)["windows"]}
    used, flags, errors = set(), {}, {}
    shifts, counts = {}, Counter()
    references = 0
    for year in DATES:
        base = catalog(folder, year, meta["layers"][year])
        for code in AREAS:
            key = f"{code}/{year}"
            photo = photos[key]
            require({k: v for k, v in photo.items() if k != "src"} == meta["frames"][key], key + " receipts")
            coords = geometry(prior[code])
            z, x, y, size = coords
            require(photo["z"] == z and photo["side"] == size, key + " shape")
            counts[str(z)] += 1
            if x % 2 or y % 2:
                shifts[code] = [x % 2 / 2, y % 2 / 2]
            data, urls = pixels(folder, base, coords, meta["tiles"], used)
            require(urls == photo["tiles"], key + " tile order")
            references += len(urls)
            found, errors[key] = verify_photo(key, data, photo)
            if found:
                flags[key] = found
    require(len(used) == 462 and set(meta["tiles"]) == used and len(cases) == 112, "tile inventory")
    require(len({f["pixels_sha256"] for f in photos.values()}) == len(photos), "duplicate crop")
    require(len({f["encoded_sha256"] for f in photos.values()}) == len(photos), "duplicate preview")
    require(len(shifts) == 7 and counts == {"16": 56, "17": 56} and references == 483, "grid totals")
    if sheets is not None:
        contact_sheets(photos, sheets)
    worst = max(errors, key=errors.get)
    brightest = max(photos, key=lambda k: photos[k]["white"])
    return dict(phase_sha256=sha(raw), photos_sha256=sha(photo_bytes), historical_approval=False,
                public_export=False, windows=len(AREAS), editions=list(DATES), frame_count=len(cases),
                zoom_counts=counts, half_pixel_xy=shifts, tile_references=references, unique_urls=len(used),
                unique_bodies=len(set(meta["tiles"].values())), matched_rgba=len(errors),
                matched_webp=len(errors), worst_visible_rgb_mae=[worst, round(errors[worst], 4)],
                highest_white_fraction=[brightest, photos[brightest]["white"]],
                half_pixel_frames=len(shifts) * len(DATES),
                api_export_enabled=[y for y in DATES if meta["layers"][y]["export_tiles_allowed"]],
                flags=flags)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Private phase source directory")
    parser.add_argument("report", type=Path, help="Destination for small JSON results")
    parser.add_argument("--sheets", type=Path, help="New private contact sheet directory outside checkout")
    args = parser.parse_args()
    summary = json.dumps(audit(args.folder, args.sheets), indent=2, sort_keys=True) + "\n"
    args.report.write_text(summary, encoding="utf-8")
    print(summary, end="")

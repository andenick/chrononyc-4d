"""Build a district-level NYC finding aid from NARA's public 1950 metadata only."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import xml.etree.ElementTree as ET

BASE = "https://nara-1950-census.s3.amazonaws.com/"
INDEX = BASE + "metadata/json/ny.json"
INDEX_HASH = "0019260f3aa1f6d194f50e0b38a00f7341d01cf7212195ccec7e1edf40c0a044"
MAPS = "1950census-maps/New_York/"
DESCRIPTIONS = "1950census-descriptions/New_York/"
SUMMARY = Path(__file__).resolve().parents[1] / "research/citywide/census-index.json"
COUNTIES = {
    "Bronx": ("Bronx", 3, 2105, 7),
    "Kings": ("Brooklyn", 24, 3811, 9),
    "New York": ("Manhattan", 31, 2445, 4),
    "Queens": ("Queens", 41, 2193, 14),
    "Richmond": ("Staten Island", 43, 290, 7),
}
# The two cross-county links are replaced only where the printed ED was checked.
# The Queens page prints 31-1695 too. Leave 41-1695 unassigned.
CORRECTIONS = {
    "31-1695": ("New_York-0041_0592.jpg", "New_York-0031_0505.jpg"),
    "43-30": ("New_York-0047_0005.jpg", "New_York-0043_0010.jpg"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(cache, name, url, fetch):
    file = cache / name
    if fetch and not file.exists():
        with urlopen(url, timeout=90) as response:
            content = response.read()
        file.write_bytes(content)
    return file.read_bytes()


def listing(cache, prefix, number, fetch):
    """Validate every page and its continuation token, including the second Kings page."""
    params = {"list-type": "2", "prefix": prefix}
    keys = set()
    page = 1
    while True:
        name = f"listing-{number}-{page}.xml" if number else "ny"
        doc = ET.fromstring(read(cache, name, BASE + "?" + urlencode(params), fetch))
        require(doc.findtext("{*}Name") == "nara-1950-census"
                and doc.findtext("{*}Prefix") == prefix
                and doc.findtext("{*}ContinuationToken") == params.get("continuation-token"), name)
        objects = doc.findall("{*}Contents")
        require(len(objects) == int(doc.findtext("{*}KeyCount")), name)
        for item in objects:
            key = item.findtext("{*}Key")
            require(key.startswith(prefix) and key not in keys and int(item.findtext("{*}Size")) > 0, key)
            keys.add(key)
        token = doc.findtext("{*}NextContinuationToken")
        require(doc.findtext("{*}IsTruncated") == ("true" if token else "false"), name)
        if not token:
            return keys
        require(number and page == 1 and number == 24, "Listing pagination changed")
        params["continuation-token"] = token
        page += 1


def description(raw, ed, folder, keys):
    original = ""
    if raw is not None:
        match = re.fullmatch(re.escape(DESCRIPTIONS) + r"(New_York-[0-9]{4})\1_([0-9]{4})\.jpg", raw)
        require(match, ed)
        original = f"{match[1]}_{match[2]}.jpg"
    if ed in CORRECTIONS:
        expected, chosen = CORRECTIONS[ed]
        require(original == expected, ed)
        status = "printed_ed_correction"
    elif not original:
        return "", "", "printed_conflict" if ed == "41-1695" else "no_index_image"
    else:
        chosen, status = original, "index"
    key = f"{DESCRIPTIONS}{folder}/{chosen}"
    require(chosen.startswith(folder + "_") and key in keys, ed)
    return original, BASE + key, status


def build(cache, fetch, receipts):
    data = read(cache, "nymeta", INDEX, fetch)
    require(hashlib.sha256(data).hexdigest() == INDEX_HASH, "State index changed, review required")
    counties = {}
    for entry in json.loads(data)["county/city"]:
        county = entry["name"]
        if county in COUNTIES:
            require(county not in counties, county)
            counties[county] = entry["enumeration"]
    map_keys = listing(cache, MAPS, None, fetch)
    seen = set()
    scans = set()
    images = set()
    report = {"index": INDEX, "sha256": INDEX_HASH, "counties": {}, "reviewed_image_sha256": receipts}
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["source_id", "borough", "county", "ed", "index_description_file",
                     "description_url", "assignment", "description_access",
                     "county_map_directory", "county_map_files", "county_map_access"])
    missing = corrections = linked_verified = 0
    for county, (borough, n, expected, map_count) in COUNTIES.items():
        rows = counties[county]
        require(len(rows) == expected, county)
        folder = f"New_York-{n:04d}"
        keys = listing(cache, DESCRIPTIONS + folder + "/", n, fetch)
        directory = MAPS + county.replace(" ", "_")
        names = []
        for raw in rows[0]["map_image"]:
            name = raw.removeprefix(directory)
            require(raw.startswith(directory) and re.fullmatch(r"16-a2-[0-9]{3}-[0-9]{5}[a-z]\.jpg", name), raw)
            names.append(name)
        maps = {directory + "/" + name for name in names}
        require(len(maps) == len(names) == map_count
                and maps == {key for key in map_keys if key.startswith(directory + "/")}, county)
        images.update(BASE + key for key in maps)
        verified_maps = sum(name in receipts for name in names)
        require(verified_maps in (0, map_count), county)
        map_access = "scan_verified" if verified_maps else "listed_only"
        local = set()
        gaps = fixes = 0
        for row in rows:
            ed = row["ed"]
            require(ed not in seen and re.fullmatch(fr"{n}-[0-9]+[A-D]?", ed)
                    and row["map_image"] == rows[0]["map_image"], ed)
            seen.add(ed)
            original, url, assignment = description(row["description_image"], ed, folder, keys)
            access = "unassigned"
            if url:
                local.add(url)
                verified = url.rsplit("/", 1)[1] in receipts
                require(verified or ed not in CORRECTIONS, ed)
                linked_verified += verified
                access = "scan_verified" if verified else "listed_only"
            else:
                gaps += 1
            fixes += ed in CORRECTIONS
            writer.writerow([f"NY-1950-{ed}", borough, county, ed, original, url, assignment, access,
                             BASE + directory + "/", " ".join(names), map_access])
        require(local.isdisjoint(scans), county)
        scans.update(local)
        missing += gaps
        corrections += fixes
        report["counties"][county] = {
            "districts": len(rows), "unassigned": gaps, "corrected": fixes,
            "description_scans": len(local), "county_maps": [BASE + key for key in sorted(maps)],
        }
    files = {url.rsplit("/", 1)[1] for url in scans | images}
    require(receipts.keys() <= files and len(files) == len(scans) + len(images), "Image identifiers")
    content = output.getvalue().encode("utf-8")
    report["totals"] = {
        "districts": len(seen), "assigned": len(seen) - missing, "unassigned": missing,
        "corrected": corrections, "description_scans": len(scans), "county_maps": len(images),
        "verified_description_scans": sum(url.rsplit("/", 1)[1] in receipts for url in scans),
        "verified_county_maps": sum(url.rsplit("/", 1)[1] in receipts for url in images),
        "districts_linking_to_verified_scans": linked_verified,
    }
    report["csv_sha256"] = hashlib.sha256(content).hexdigest()
    return content, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="Private metadata cache")
    parser.add_argument("output", type=Path, help="Destination CSV outside the checkout")
    parser.add_argument("--fetch-index", action="store_true", help="Fetch missing metadata only")
    args = parser.parse_args()
    from city_frames import private_root
    args.cache, args.output = private_root(args.cache), private_root(args.output)
    require(args.output.suffix.lower() == ".csv", "Expected a separate CSV")
    if args.fetch_index:
        args.cache.mkdir(parents=True, exist_ok=True)
    expected = json.loads(SUMMARY.read_text(encoding="utf-8"))
    content, report = build(args.cache, args.fetch_index, expected["reviewed_image_sha256"])
    require(report == expected, "Catalog differs from reviewed snapshot")
    args.output.write_bytes(content)
    print(json.dumps(report["totals"]))


if __name__ == "__main__":
    main()

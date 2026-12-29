"""Verify private citywide archive previews offline. Use --fetch to restore missing files.

Example: python scripts/city_replay.py /private/cache
Use the same directory as city_atlas.py --cache. Keep it unsynced and outside
the checkout. Held records stay metadata-only. Changed files are never replaced.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import time
from urllib.parse import urljoin, urlsplit

from PIL import Image

if __package__:
    from .city_early import HOLDS
    from . import city_photos
else:
    from city_early import HOLDS
    import city_photos

# Offline validation needs Pillow, without the atlas builder's geospatial stack.
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research/citywide"
CACHES = {"early": "nyc-early", "federal": "nyc-federal", "photos": "nyc-photo",
          "midcentury": "nyc-midcentury", "modern": "nyc-modern"}
HELD = {"map-" + code for code in HOLDS} | {"fed-1", "fed-4"}
LICENSES = {"Public domain", "CC0", "CC BY 2.0", "CC BY 3.0", "CC BY 4.0",
            "CC BY-SA 3.0", "CC BY-SA 4.0"}
# These older registers do not have a separate license field. Require a known
# declaration in addition to the explicit, per-item private preview approval.
DECLARATIONS = {
    "early": ("Commons public-domain designation.",),
    "federal": ("The Met Open Access, CC0, isPublicDomain=true.",
                "Wikimedia Commons public domain designation."),
    "photos": ("US public domain edition published before 1931.",),
    "midcentury": ("US public domain per Commons.",),
}
# Internet Archive d1/d2 hosts and item directories from the six catalog records.
BOOKS = {
    "SIMdc2023.53": ("01602", 7),
    "greaternewyorkal00rand": ("01606", 34),
    "historicgreenpoi00felt": ("01607", 10),
    "illustratedflush00rich": ("00801", 28),
    "newyorkillustrat00unse": ("01402", 28),
    "parksparkwaysinb1914maca": ("01401", 27),
}
UA = "ChronoNYC4D-ResearchBot/1.0 (https://github.com/andenick/chrononyc-4d)"


def validate_record(row):
    if (row.get("public_export") is not False
            or row.get("export_allowed_public_tiles", False) is not False
            or not isinstance(row.get("preview_ok"), bool)):
        raise ValueError("Missing or conflicting permission")
    for key in ("id", "title", "date", "author", "rights", "observation", "limit", "url", "file", "sha256"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"Missing {key}")
    if not row["url"].startswith("https://") or not re.fullmatch("[a-f0-9]{64}", row["sha256"]):
        raise ValueError(f"{row['id']} invalid locator or digest")


def image_url(group, row):
    # Remove catalog tracking parameters. Never pass them to a download host.
    source = row["url"]
    media = urlsplit(row["image_url"])
    if media.scheme == "https" and not media.fragment:
        if (source.startswith("https://commons.wikimedia.org/wiki/File:")
                and media.netloc in {"thumb.wikimedia.org", "upload.wikimedia.org"}
                and media.path.startswith("/wikipedia/commons/")):
            return media._replace(query="").geturl()
        if (group == "federal" and source.startswith("https://www.metmuseum.org/art/collection/search/")
                and media.netloc == "images.metmuseum.org"
                and media.path.startswith("/CRDImages/") and not media.query):
            return media.geturl()
    raise ValueError(f"{row['id']} unapproved media locator")


def inventory(cache):
    seen_ids, seen_paths, seen_hashes = set(), set(), set()
    jobs = []
    held = 0
    for group, folder in CACHES.items():
        rows = json.loads((SOURCE / (group + ".json")).read_text(encoding="utf-8"))
        if group == "photos":
            city_photos.validate([r for r in rows if r.get('preview_ok') is True])
        directory = cache / folder
        if directory.is_symlink() or directory.resolve().is_relative_to(ROOT):
            raise ValueError(f"Unsafe cache directory {directory}")
        for row in rows:
            validate_record(row)
            key = row["id"]
            if group == "modern" and (
                    row.get("export_allowed_public_tiles") is not False
                    or row.get("license") not in LICENSES
                    or not row.get("license_url", "").startswith("https://")):
                raise ValueError(f"{key} missing or unapproved rights")
            name = Path(row["file"]).name
            if not re.fullmatch(r"[A-Za-z0-9_-]+\.(jpg|png)", name):
                raise ValueError(f"{key} unexpected basename")
            path = directory / name
            if key in seen_ids or path in seen_paths or row["sha256"] in seen_hashes:
                raise ValueError(f"{key} duplicate ID, path or digest")
            seen_ids.add(key)
            seen_paths.add(path)
            seen_hashes.add(row["sha256"])
            if not row["preview_ok"]:
                held += 1
                continue
            if group == "modern":
                permitted = row["rights"].startswith(row["license"])
            else:
                permitted = row["rights"].startswith(DECLARATIONS[group])
            if not permitted or "withhold" in row["rights"].lower():
                raise ValueError(f"{key} unreviewed rights statement")
            if key in HELD or path.is_symlink():
                raise ValueError(f"{key} held record or symlink")
            if group == "photos":
                if row["archive_id"] not in BOOKS:
                    raise ValueError(f"{key} unapproved edition")
            else:
                image_url(group, row)
            jobs.append((group, row, path))
    return jobs, held


def download(url, limit, mirrors=()):
    import requests

    time.sleep(1)
    with requests.get(url, timeout=30, stream=True, allow_redirects=False,
                      headers={"User-Agent": UA}) as response:
        if response.is_redirect:
            target = urljoin(url, response.headers["Location"])
            if target not in mirrors:
                raise ValueError(f"Unapproved redirect from {url}")
            return download(target, limit)  # At most one exact, approved PDF mirror.
        if response.status_code != 200:
            raise ValueError(f"HTTP {response.status_code} for {url}")
        data = response.raw.read(limit + 1, decode_content=True)
        if len(data) > limit:
            raise ValueError(f"Download too large for {url}")
        return data


def verify(row, data):
    if hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"{row['id']} changed bytes, inspect before use")
    with Image.open(io.BytesIO(data)) as image:
        if "width" in row and image.size != (row["width"], row["height"]):
            raise ValueError(f"{row['id']} changed image dimensions")
        image.verify()


def restore_pages(rows, directory):
    for book in sorted({row["archive_id"] for row in rows}):
        pages = [row for row in rows if row["archive_id"] == book]
        pdf = directory / (book + ".pdf")
        if pdf.is_symlink():
            raise ValueError(f"Unsafe PDF {pdf}")
        if not pdf.exists():
            suffix, number = BOOKS[book]
            mirrors = {f"https://ia{prefix}{suffix}.us.archive.org/{number}/items/{book}/{book}.pdf"
                       for prefix in ("6", "8")}
            body = download(f"https://archive.org/download/{book}/{book}.pdf",
                            32_000_000, mirrors)
            if hashlib.sha256(body).hexdigest() != pages[0]["pdf_sha256"]:
                raise ValueError(f"{book} changed PDF")
            with pdf.open("xb") as stream:
                stream.write(body)
        # The shared renderer checks the PDF and each rotated PNG before writing.
        city_photos.render(pages, directory, directory)


def replay(cache, fetch=False):
    cache = cache.expanduser().resolve()
    if cache.is_relative_to(ROOT):
        raise ValueError("Use a private unsynced directory outside this checkout")
    jobs, held = inventory(cache)
    missing = []
    for job in jobs:
        _, row, path = job
        if not path.exists():
            missing.append(job)
        else:
            verify(row, path.read_bytes())
    if missing and not fetch:
        raise FileNotFoundError(f"{len(missing)} missing previews, first {missing[0][2]}")
    pages = []
    for group, row, path in missing:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if group == "photos":
            pages.append(row)
            continue
        data = download(image_url(group, row), 2_000_000)
        verify(row, data)
        with path.open("xb") as stream:
            stream.write(data)
    if pages:
        restore_pages(pages, cache / CACHES["photos"])
    for _, row, path in missing:
        verify(row, path.read_bytes())
    return {"verified": len(jobs), "withheld": held, "restored": len(missing)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="parent of nyc-early, nyc-photo and peers")
    parser.add_argument("--fetch", action="store_true",
                        help="retrieve missing approved previews and their source PDFs")
    args = parser.parse_args()
    print(json.dumps(replay(args.cache, args.fetch)))

"""Check early NYC map evidence. No network or scratch dependency by default."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/citywide/early.json"
UA = "ChronoNYCResearch/1.0 (https://github.com/andenick/chrononyc-4d; research contact via issues)"
LIMIT = 2_000_000
HOLDS = {"001", "013", "028", "031", "036", "040", "055", "068", "189", "205"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def records():
    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for field in ("id", "sha256", "url", "image_url", "observation"):
        require(len(set(r[field] for r in rows)) == len(rows), f"duplicate {field}")
    for r in rows:
        key = r["id"]
        require(re.fullmatch(r"map-[0-9]{3}", key), key)
        require(r["borough"] in {"NYC", "MN", "BK", "BX", "QN", "SI"}, key)
        for field in ("date", "title", "author", "observation", "limit", "rights"):
            require(isinstance(r[field], str) and r[field].strip(), f"{key} {field}")
        for field in ("sha256", "record_sha256"):
            require(re.fullmatch(r"[a-f0-9]{64}", r[field]), f"{key} {field}")
        require(r["public_export"] is False, key)
        require(isinstance(r["preview_ok"], bool), key)
        require(key[4:] not in HOLDS or not r["preview_ok"], f"{key} hold")
        require(r["url"].startswith("https://commons.wikimedia.org/wiki/File:"), key)
        src = urlsplit(r["image_url"])
        require(src.scheme == "https" and src.netloc in {"thumb.wikimedia.org", "upload.wikimedia.org"}
                and src.path.startswith("/wikipedia/commons/") and (not src.query or not r["preview_ok"]), key)
    return rows


def verify_image(r, data):
    from PIL import Image

    require(len(data) <= LIMIT and hashlib.sha256(data).hexdigest() == r["sha256"],
            r["id"] + " changed image bytes, withhold and review again")
    with Image.open(io.BytesIO(data)) as im:
        require(im.size == (r["width"], r["height"]), r["id"] + " wrong dimensions")
        im.verify()


def audit(folder=None, fetch=False):
    rows = records()
    checked = 0
    if folder is not None:
        folder = Path(folder).resolve()
        require(not fetch or ROOT not in [folder, *folder.parents], "use an external private cache")
        if fetch:
            import requests

            folder.mkdir(parents=True, exist_ok=True)
        for r in rows:
            stem = str(int(r["id"][4:]))
            path = folder / (stem + ".jpg")
            # Some thumbnails use PNG encoding despite this local suffix.
            if fetch and not r["preview_ok"]:
                continue
            if fetch and not path.exists():
                time.sleep(1)
                with requests.get(r["image_url"], headers={"User-Agent": UA}, stream=True,
                                  timeout=25, allow_redirects=False) as response:
                    require(response.status_code == 200, f"{r['id']} HTTP {response.status_code}")
                    data = response.raw.read(LIMIT + 1, decode_content=True)
                verify_image(r, data)
                with path.open("xb") as out:
                    out.write(data)
            verify_image(r, path.read_bytes())
            checked += 1
            if not fetch:
                digest = hashlib.sha256((folder / (stem + ".meta")).read_bytes()).hexdigest()
                require(digest == r["record_sha256"], r["id"] + " changed catalog page")
    return {"inspected_records": len(rows), "private_preview": sum(r["preview_ok"] for r in rows),
            "boroughs": dict(Counter(r["borough"] for r in rows)),
            "verified_image_bytes": checked, "verified_catalog_pages": 0 if fetch else checked,
            "public_exports": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--original", type=Path, help="verify all images and metadata in the original cache")
    group.add_argument("--fetch", type=Path, help="replay private-preview subset only in an external folder")
    args = parser.parse_args()
    print(json.dumps(audit(args.original or args.fetch, args.fetch is not None), indent=2))

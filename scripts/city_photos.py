"""Check citywide print-page observations or replay the review rasters privately."""

import argparse
from collections import Counter
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "research/citywide/photos.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(rows):
    keys, pages, hashes, editions = set(), set(), set(), {}
    for row in rows:
        key = row["id"]
        book, page = row["archive_id"], row["pdf_page"]
        url = f"https://archive.org/download/{book}/{book}.pdf#page={page}"
        if not re.fullmatch(r"ph-[a-z]{2}[0-9]+", key):
            raise ValueError(key)
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", book) or page < 1 or row["url"] != url:
            raise ValueError(f"{key} invalid locator")
        if row["date_type"] != "edition" or row["capture_date"] is not None:
            raise ValueError(f"{key} conflated dates")
        if row["public_export"] is not False or row["preview_ok"] is not True:
            raise ValueError(f"{key} review scope changed")
        if not all(row[field].strip() for field in (
            "title", "author", "contributor", "rights", "observation", "limit"
        )):
            raise ValueError(f"{key} missing review")
        if not all(re.fullmatch("[0-9a-f]{64}", row[f]) for f in ("sha256", "pdf_sha256")):
            raise ValueError(f"{key} invalid digest")
        identity = (row["date"], row["author"], row["work"], row["pdf_sha256"])
        if identity != editions.setdefault(book, identity):
            raise ValueError(f"{key} inconsistent edition")
        if key in keys or (book, page) in pages or row["sha256"] in hashes:
            raise ValueError(f"{key} duplicate")
        keys.add(key)
        pages.add((book, page))
        hashes.add(row["sha256"])
    counts = Counter(row["borough"] for row in rows)
    if set(counts) != {"MN", "BK", "BX", "QN", "SI"}:
        raise ValueError("Incomplete geography")
    print(len(editions), "editions,", len(pages), "illustrated pages", dict(counts))


def verify_rasters(rows, directory):
    for row in rows:
        image = directory / Path(row["file"]).name
        if digest(image.read_bytes()) != row["sha256"]:
            raise ValueError(f"{image} failed SHA-256")
    print(len(rows), "page PNGs verified")


def render(rows, pdf_dir, output):
    import pymupdf
    from PIL import Image

    if output.resolve().is_relative_to(ROOT):
        raise ValueError('Keep private pages outside the checkout')
    output.mkdir(parents=True, exist_ok=True)
    for book in sorted({row["archive_id"] for row in rows}):
        entries = [row for row in rows if row["archive_id"] == book]
        pdf = pdf_dir / (book + ".pdf")
        if digest(pdf.read_bytes()) != entries[0]["pdf_sha256"]:
            raise ValueError(f"{pdf} changed. Inspect before use.")
        with pymupdf.open(pdf) as document:
            for row in entries:
                page = document[row["pdf_page"] - 1]
                scale = 1100 / max(page.rect.width, page.rect.height)
                png = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).tobytes("png")
                if row["rotation_ccw"]:
                    buffer = BytesIO()
                    Image.open(BytesIO(png)).rotate(row["rotation_ccw"], expand=True).save(buffer, "PNG")
                    png = buffer.getvalue()
                target = output / Path(row["file"]).name
                if digest(png) != row["sha256"]:
                    raise ValueError(f"{target} render drift. Check renderer versions.")
                if not target.exists():
                    with target.open("xb") as stream:
                        stream.write(png)
    verify_rasters(rows, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, help="private folder of PNGs to check")
    parser.add_argument("--pdfs", type=Path, help="also replay from the six local source PDFs")
    args = parser.parse_args()
    rows = json.loads(CATALOG.read_text(encoding="utf-8"))
    validate(rows)
    if args.pdfs:
        if not args.images:
            parser.error("--pdfs requires --images for the private output")
        render(rows, args.pdfs, args.images)
    elif args.images:
        verify_rasters(rows, args.images)


if __name__ == "__main__":
    main()

"""Verify private modern photo files. Restore missing copies only with --fetch."""
import argparse
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
import re
import time
from urllib.parse import urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'research/citywide/modern.json'


def verify(rows, directory=None, fetch=False):
    seen, images = set(), set()
    for row in rows:
        key = row['id']
        url = urlsplit(row['image_url'])
        if (url.scheme != "https" or url.netloc not in
                {"upload.wikimedia.org", "thumb.wikimedia.org"}
                or not url.path.startswith("/wikipedia/commons/") or url.query):
            raise ValueError(f"{key} unexpected media host or path")
        if key in seen or row['sha256'] in images:
            raise ValueError(f"{key} duplicate")
        seen.add(key)
        images.add(row['sha256'])
        if (row.get('public_export') is not False
                or row.get('export_allowed_public_tiles') is not False):
            raise ValueError(f"{key} both public export flags must be explicitly false")
        if not all(row.get(field, '').strip() for field in (
                'author', 'license', 'license_url', 'rights', 'observation', 'limit')):
            raise ValueError(f"{key} incomplete rights or evidence")
        # Compare the item identifier with both locators, never with free-text notes.
        naid = row.get('naid')
        if naid or '_-_NARA_-_' in row['url'] or 'NAID ' in row['source']:
            match = re.search(r'_-_NARA_-_([0-9]+)\.jpg$', row['url'])
            if (not match or match.group(1) != naid or not url.path.endswith(match.group())
                    or f'NAID {naid} ' not in row['source']):
                raise ValueError(f"{key} inconsistent National Archives identifier")
        original = Path(row['file'])
        path = original if directory is None else directory / original.name
        missing = not path.is_file()
        if missing and fetch:
            import requests
            time.sleep(1)
            response = requests.get(
                row['image_url'], timeout=30, allow_redirects=False,
                headers={'User-Agent': 'ChronoNYC4D-ResearchBot/1.0 '
                         '(https://github.com/andenick/chrononyc-4d)'})
            response.raise_for_status()
            body = response.content
        else:
            body = path.read_bytes()
        if hashlib.sha256(body).hexdigest() != row['sha256']:
            raise ValueError(f"{key} different bytes, review this manifestation manually")
        with Image.open(io.BytesIO(body)) as image:
            if image.size != (row['width'], row['height']):
                raise ValueError(f"{key} wrong dimensions")
            image.verify()
        if missing:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(body)
    print(len(images), 'unique files', dict(Counter(r['borough'] for r in rows)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, help='private unsynced cache outside the checkout')
    parser.add_argument('--fetch', action='store_true', help='retrieve missing files from Wikimedia')
    args = parser.parse_args()
    if args.fetch and (args.directory is None or args.directory.resolve().is_relative_to(ROOT)):
        parser.error('choose a private directory outside the checkout for --fetch')
    verify(json.loads(INDEX.read_text()), args.directory, args.fetch)

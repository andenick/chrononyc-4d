"""Locally substitute a valid but unrelated image once, then retry the authentic plate."""
import json
from hashlib import sha256
from pathlib import Path
import shutil
import sys
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright


def check(pack):
    pack = pack.resolve()
    replacements = []
    errors = []

    def serve(route):
        url = urlparse(route.request.url)
        path = (pack/(url.path.lstrip('/') or 'index.html')).resolve()
        if url.netloc != 'atlas.local' or not path.is_relative_to(pack):
            errors.append(url.netloc)
            return route.abort()
        if path.name == 'Wurts-XLI.jpg':
            if not replacements:
                path = path.with_name('Bromley-n119.jpg')
            replacements.append(sha256(path.read_bytes()).hexdigest())
        route.fulfill(path=path)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                     args=['--disable-webgl', '--disable-gpu'])
        p = browser.new_page(service_workers='block')
        p.on('console', lambda msg:errors.append(msg.text) if msg.type=='error' else None)
        p.on('pageerror', lambda exc:errors.append(str(exc)))
        p.route('**/*', serve)
        p.goto('https://atlas.local/?review=union_square')
        p.locator('#m-map[data-state=ready]').wait_for()
        assert not replacements
        p.locator('#m-plate summary').click()
        retry = p.locator('#m-plate button')
        retry.wait_for()
        assert not p.locator('#m-plate img').is_visible()
        assert 'unverified' in p.locator('#m-plate').inner_text()
        before = p.locator('#m-map').get_attribute('data-view')
        retry.click()
        p.locator('#m-plate img').wait_for()
        assert p.locator('#m-map').get_attribute('data-view') == before
        assert len(replacements) == 2 and replacements[0] != replacements[1]
        assert replacements[1] == '28f802e3da29515bd4a954cf203ebd09422cb4ab57f8088b1dda8e1fb15f32f6'
        assert not errors, errors
        browser.close()
    return {'app':sha256((pack/'index.html').read_bytes()).hexdigest(),
            'rejected':replacements[0], 'retried':replacements[1], 'view':json.loads(before),
            'errors':errors}


if __name__ == '__main__':
    assert __debug__
    print(json.dumps(check(Path(sys.argv[1])), indent=2))

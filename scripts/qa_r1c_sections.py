"""Exercise private landmark studies on desktop and mobile emulation."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def inspect(file, folder):
    folder.mkdir(parents=True, exist_ok=False)
    index = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                     args=['--enable-unsafe-swiftshader'])
        for w, h in [(390, 844), (1440, 900)]:
            p = browser.new_page(offline=True, viewport=dict(width=w, height=h),
                                 is_mobile=w == 390, has_touch=w == 390)
            errors = []
            p.on('pageerror', lambda e: errors.append(str(e)))
            p.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            url = 'https://private.invalid/Sections.html'

            def route(r):
                if r.request.url != url:
                    errors.append(r.request.url)
                    r.abort()
                else:
                    r.fulfill(path=file)
            p.route('**/*', route)
            p.goto(url)
            p.set_default_timeout(12000)
            try:
                p.wait_for_selector('canvas[data-model]')
            except Exception:
                print(errors)
                raise
            for model in ('arch', '1892', '1898', '1900', '1901', 'library', 'portal'):
                library = model in ('library', 'portal')
                if model == 'library':
                    p.click('#library')
                if model in ('arch', 'library'):
                    p.click('#before')
                elif library:
                    p.click('#after')
                else:
                    p.click(f'button[value="{model}"]')
                assert p.locator('canvas').get_attribute('data-model') == model
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                for view in (['front', 'side'] if library else ['front', 'side', 'back']):
                    p.click('#'+view)
                    assert p.get_attribute('#'+view, 'aria-pressed') == 'true'
                    name = f'{w}-{model}-{view}.png'
                    raw = p.screenshot(path=folder/name, full_page=True)
                    index[name] = hashlib.sha256(raw).hexdigest()
                p.click('#front')
                p.click('#zoom')
                name = f'{w}-{model}-detail.png'
                index[name] = hashlib.sha256(p.screenshot(path=folder/name,full_page=True)).hexdigest()
                p.click('#zoom')
            p.click('#arch')
            assert p.get_attribute('canvas','data-model') == '1892'
            assert not errors, errors
            print(w, "0 browser errors", flush=True)
            p.close()
        browser.close()
    assert len(index) == 52
    (folder/'frames.json').write_text(json.dumps(index,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    parser.add_argument('folder',type=Path)
    args = parser.parse_args()
    inspect(args.file,args.folder)

"""Serve only the two embedded documents to an offline browser, with no network access."""
import argparse
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

AREAS = ['union_square', 'astoria_33_31', 'charlotte_st', 'eastern_pkwy']


def inspect_gallery(page, width):
    page.select_option('#width', str(width))
    for area in AREAS:
        page.select_option('#area', area)
        for year in ['1924', '1947', '1951', '1996', '2024', 'swipe', 'mass']:
            page.select_option('#year', year)
            page.evaluate("Promise.all([...document.querySelectorAll('figure img')].map(x=>x.decode()))")
            assert page.locator('details').count() == 16
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('#shot option').count() == 12
        for i in range(12):
            page.select_option('#shot', index=i)
            assert page.locator('#requirements p').count() == 5
            assert page.locator('#requirements li').count() > 0
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.select_option('#source', index=1)
        page.fill('#defect', 'synthetic test')
        page.select_option('#year', 'swipe')
        assert not page.input_value('#defect')
        page.select_option('#year', 'mass')
        assert page.input_value('#defect') == 'synthetic test'
        with page.expect_download() as dl:
            page.click('#save')
        note = json.loads(dl.value.path().read_bytes())
        assert note['shot'].endswith('-12') and note['area'] == area and note['width'] == width
        assert note['assignment'].endswith('01') and note['publication'] == 'HELD'
        assert note['historical_approval'] is False and note['status'] == 'open'
        assert [r['frame'] for r in note['context_frames']] == [
            f'{width}-{area}-{label}.png' for label in ('mass', 'selected')]
        page.locator('figure img').first.click()
        page.locator('dialog button').click()
        page.fill('#filter', 'nonexistent_entity_94')
        assert page.locator('details').count() == 0
        page.fill('#filter', '')


def run(folder):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                     args=['--enable-unsafe-swiftshader'])
        for width, height in [(390, 844), (1440, 900)]:
            page = browser.new_page(offline=True, viewport=dict(width=width, height=height),
                                    is_mobile=width == 390, has_touch=width == 390)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            pages = {'https://test.invalid/'+name:folder/name for name in ('Review.html','ChronoNYC-R1.html')}

            def route(request):
                url = request.request.url.split('#')[0]
                if url in pages and request.request.resource_type == 'document':
                    request.fulfill(path=pages[url])
                else:
                    errors.append(url)
                    request.abort()

            page.route('**/*', route)
            page.set_default_timeout(60000)
            page.goto('https://test.invalid/Review.html')
            inspect_gallery(page, width)
            assert not errors, errors
            page.goto('https://test.invalid/ChronoNYC-R1.html')
            for area in AREAS:
                if area != AREAS[0]:
                    page.click('nav a[href="#'+area+'"]')
                page.wait_for_selector('canvas[data-area="'+area+'"]')
                page.click('[data-year="1947"]')
                page.click('#orbit')
                assert '1947' in page.locator('#vintage').inner_text()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                print(area, width, errors, flush=True)
            assert not errors, errors
            page.close()
        browser.close()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    run(cli.parse_args().folder.resolve())

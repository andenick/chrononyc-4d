"""Open the real private Phases HTML from disk with Chromium offline, without a web server."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import shutil

from PIL import Image
from playwright.sync_api import sync_playwright
from city_frames import REG, digest, private_root, read

# Expected dated volumes in this edition, independent of the embedded model.
CASES = {
    'union_square': {2012: 136, 2024: 137},
    'astoria_33_31': {2012: 503, 2024: 506},
    'charlotte_st': {2012: 121, 2024: 123},
    'eastern_pkwy': {2012: 70, 2024: 70},
    'BX0491': {2012: 11, 2024: 11},
    'QN0707': {2012: 231, 2024: 232},
    'BK1061': {1996: 53},
    'MN0902': {2012: 84},
}
DECKS = {('BX0491', 2012), ('BX0491', 2024), ('QN0707', 2012)}
EXTRA = {('BK1061', 1996): 9, ('MN0902', 2012): 3}


def exercise(page, report, out):
    def record(code, year, raw=False):
        scope = 'raw' if raw else 'dated'
        selector = f'#stage[data-area="{code}"][data-year="{year}"][data-mode=orbit][data-ready=yes]'
        page.wait_for_selector(selector)
        page.wait_for_selector(f'#replay[href="#{code}/{year}/orbit/{scope}"]', state='attached')
        stage = page.locator('#stage')
        state = stage.evaluate('el => ({...el.dataset})')
        expected = CASES[code][year] + (EXTRA.get((code, year), 0) if raw else 0)
        deck = 'aerial' if (code, year) in DECKS and not raw else 'off'
        if (int(state['volumes']) != expected or state['deck'] != deck or state['calls'] != '2'
                or page.input_value('#scope') != scope or not page.is_visible('#webgl')):
            raise ValueError((code, year, scope, state))
        stage.evaluate("el => el.scrollIntoView({block:'center'})")
        x, y, w, h = stage.evaluate('el=>{let b=el.getBoundingClientRect();return [b.x,b.y,b.width,b.height]}')
        if (x < 0 or y < 0 or x+w > 391 or y+h > 845 or w < 300
                or page.evaluate('document.documentElement.scrollWidth > innerWidth+1')):
            raise ValueError('Viewport overflow '+code)
        name = f'{code}-{year}-{scope}.png'
        png = page.screenshot(path=out/name, animations='disabled')
        with Image.open(BytesIO(png)) as screen:
            # Exclude year, badge and warning so only scene pixels establish a change.
            patch = screen.crop(tuple(round(v) for v in (x+6,y+60,x+w-6,y+h-60)))
            if patch.getcolors(maxcolors=99) is not None:
                raise ValueError('Empty render '+name)
            pixels = digest(patch.tobytes())
        report['screens'][name] = dict(sha256=digest(png), scene=pixels, deck=deck,
                                       volumes=expected, outlines=int(state['count']))
        return pixels

    page.wait_for_selector('#stage[data-ready=yes][data-area="union_square"]')
    if (page.evaluate('navigator.onLine || !navigator.maxTouchPoints')
            or page.evaluate('location.protocol') != report['protocol']):
        raise ValueError('Expected offline touch and chosen protocol')
    page.locator('#orbit').tap()
    page.wait_for_selector('#stage[data-mode=orbit]')
    for code, years in CASES.items():
        page.select_option('#changes', code)
        page.wait_for_selector(f'#stage[data-ready=yes][data-area="{code}"]')
        if page.input_value('#place') != code or page.locator('#years button:visible').count() != 14:
            raise ValueError('Study menu '+code)
        previous = None
        for year in years:
            page.locator(f'#y{year}').tap()
            dated = record(code, year)
            if previous == dated:
                raise ValueError('Unchanged scene across dates '+code)
            previous = dated
            if (code, year) in DECKS or (code, year) in EXTRA:
                page.locator('#before').tap()
                if record(code, year, True) == dated:
                    raise ValueError('No visible review change '+code)
                page.locator('#before').tap()
                page.wait_for_selector(f'#replay[href="#{code}/{year}/orbit/dated"]', state='attached')
        print(code, 'offline 3D', list(years), flush=True)


def run(html, out, candidate=None, memory=False):
    expected = candidate if candidate is not None else read(REG/'phase-views.json')['html']
    actual = digest(html.read_bytes())
    if actual != expected:
        raise ValueError('Reader digest mismatch')
    out = private_root(out)
    out.mkdir(parents=True, exist_ok=True)
    report = dict(html=actual, candidate=candidate is not None, passed=False, errors=[],
                  width=390, height=844, touch=True, offline=True, protocol='about:' if memory else 'file:',
                  direct_file=not memory, screens={})
    errors = report['errors']
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'), timeout=60000,
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking'])
            report['chromium'] = browser.version
            page = browser.new_page(viewport=dict(width=390, height=844), device_scale_factor=1,
                                    is_mobile=True, has_touch=True, offline=True, service_workers='block')
            page.set_default_timeout(60000)
            page.on('pageerror', lambda e: errors.append(str(e)[:240]))
            page.on('console', lambda e: errors.append(e.text[:240]) if e.type=='error' else None)
            url = html.resolve().as_uri()
            page.on('request', lambda r: errors.append('Unexpected request '+r.url[:130]) if memory or r.url!=url else None)
            if memory:
                page.set_content(html.read_bytes().decode('utf-8'), timeout=90000)
            else:
                page.goto(url, timeout=90000)
            exercise(page, report, out)
            browser.close()
        if errors or len(report['screens']) != 19 or digest(html.read_bytes()) != actual:
            raise ValueError(('Offline check failed', errors))
        report['passed'] = True
    except Exception as exc:
        report['failure'] = str(exc)[:400]
        raise
    finally:
        (out/'report.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--candidate', help='Explicit SHA-256 for testing a candidate before its receipt is recorded')
    parser.add_argument('--memory', action='store_true', help='Separate about:blank test, no file navigation')
    run(**vars(parser.parse_args()))

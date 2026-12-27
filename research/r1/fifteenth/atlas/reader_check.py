"""Reproduce fallback checks. All browser requests are intercepted locally."""
from hashlib import sha256
from io import BytesIO
import json
import mimetypes
from pathlib import Path
import shutil
import sys
from urllib.parse import urlparse

from PIL import Image
from playwright.sync_api import sync_playwright

PLAN = json.loads(Path(__file__).with_name('design.json').read_bytes())


def trial(p, width, test, i, sheet, output, photo):
    p.goto('https://atlas.local/?review='+test['slug'])
    canvas = p.locator('#m-map[data-state=ready]')
    canvas.wait_for()
    assert p.evaluate("document.createElement('canvas').getContext('webgl2')===null")

    def state():
        return json.loads(canvas.get_attribute('data-view'))

    def tap(x, y):
        view = state()
        pos = dict(x=view['w']/2+(x-view['x'])*view['s'],
                   y=view['h']/2-(y-view['y'])*view['s'])
        (canvas.tap if width == 390 else canvas.click)(position=pos)
        return state()['selected']

    if i < 2:
        p.locator('#m-station').click()
    else:
        p.fill('#m-search', test['bin'])
        p.select_option('#m-index', test['id'])
    assert state()['selected'] == test['id']
    if i == 0 and photo:
        assert "completed in 1907" in p.locator('#m-record').inner_text()
        plate = p.locator('#m-plate')
        summary = plate.locator('summary')
        summary.click()
        img = plate.locator('img')
        img.wait_for()
        assert img.evaluate('n=>[n.naturalWidth,n.naturalHeight]') == [2820, 3808]
        assert 'Exposure date unknown' in plate.inner_text()
        assert not state()['visible']
        assert p.evaluate('document.body.scrollWidth <= window.innerWidth')
        plate.screenshot(path=output/('plate'+str(width)+'.jpg'), quality=90)
        p.screenshot(path=output/('layout'+str(width)+'.jpg'), quality=85)
        summary.click()
        summary.click()
        img.wait_for()
        assert state()['selected'] == test['id']
        summary.click()
    if i:
        assert not p.locator('#m-plate').count()
    photos = '1940' if test['slug'] == 'union_square' else '1941'
    cases = []
    for j, year in enumerate(PLAN['layers']):
        p.locator('#m-years button[value="'+year+'"]').click()
        canvas.wait_for()
        st = state()
        assert str(st['year']) == year
        assert st['date'] == (photos if year == '1947' else year)+'-07-01'
        allowed = int(st['date'][:4]) >= test['first_proxy']
        assert st['selected'] == test['id'] and st['visible'] == allowed
        shot = Image.open(BytesIO(canvas.screenshot(type='jpeg', quality=87)))
        shot.thumbnail((328, 318))
        sheet.paste(shot, (330*j, 320*i))
        contact = tap(*test['point'])
        assert contact == (test['id'] if allowed else ''), (contact, st)
        for q in test.get('negative', []):
            assert tap(*q) == ''
        p.select_option('#m-date', '2026-12-26')
        assert tap(*test['point']) == test['id'] and state()['visible']
        p.select_option('#m-date', 'follow')
        cases.append({k:st[k] for k in ['selected', 'year', 'date', 'visible', 'count']}
                     | {'width':width, 'tap':contact})
    if i < 2:
        for y in [test['first_proxy']-1, test['first_proxy']]:
            p.select_option('#m-date', str(y)+'-07-01')
            assert state()['visible'] == (y == test['first_proxy'])
    return cases


def run(base, output):
    base = base.resolve()
    report = {'app':sha256((base/'index.html').read_bytes()).hexdigest(),
              'errors':[], 'cases':[]}

    photo = base/'review'/'union_square'/'Wurts-XLI.jpg'
    if photo.exists():
        report['photo'] = sha256(photo.read_bytes()).hexdigest()
        assert report['photo'] == '28f802e3da29515bd4a954cf203ebd09422cb4ab57f8088b1dda8e1fb15f32f6'

    def serve(route):
        u = urlparse(route.request.url)
        f = (base / (u.path.lstrip('/') or 'index.html')).resolve()
        if u.netloc != 'atlas.local' or not f.is_relative_to(base):
            report['errors'].append(u.netloc)
            return route.abort()
        if not f.is_file():
            return route.fulfill(status=404, body=b'Not found')
        route.fulfill(body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0]
                      or 'application/octet-stream')

    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=shutil.which('chromium'),
                               args=['--disable-webgl', '--disable-gpu'])
        for width, height in [(1440, 960), (390, 844)]:
            sheet = Image.new('RGB', (1650, 960))
            p = b.new_page(viewport=dict(width=width, height=height), is_mobile=width==390,
                           has_touch=width==390, device_scale_factor=2 if width==390 else 1,
                           service_workers='block')
            p.route('**/*', serve)
            p.on('pageerror', lambda e:report['errors'].append(str(e)))
            p.on('console', lambda m:report['errors'].append(m.text) if m.type=='error' else None)
            for i, t in enumerate(PLAN['tests']):
                report['cases'] += trial(p, width, t, i, sheet, output, photo.exists())
            p.close()
            sheet.save(output/('map'+str(width)+'.jpg'), quality=93)
        b.close()
    assert not report['errors'], report['errors']
    (output/'review.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    assert __debug__
    run(*map(Path, sys.argv[1:]))

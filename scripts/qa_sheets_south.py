"""Replay sparse Explorer selections before and after orbiting the private atlas."""
import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from city_frames import digest, private_root, read
from qa_city_compare import serve
from qa_city_sheets import FLAGS, open_reader

# Points were read from 680 px Fit and 359 px rotated mobile screenshots.
# Keep the expected picks independent of the atlas payload. None tests flat ground.
CASES = (
    ('BX01', 'BX1071', 1951, 3, 3, ['now-1', 'now-2', 'now-3'],
     [(321, 533), (333, 540), (354, 543)], [(233, 318), (242, 319), (255, 318)]),
    ('BX01', 'BX1071', 2024, 3, 3, ['now-1', 'now-2', 'now-3'],
     [(321, 533), (333, 540), (354, 543)], [(233, 318), (242, 319), (255, 318)]),
    ('BX06', 'BX1091', 1951, 3, 3, ['past-2', 'now-1', 'past-1'],
     [(365, 166), (405, 348), (451, 463)], [(133, 51), (219, 169), (283, 239)]),
    ('BX06', 'BX1091', 2024, 3, 2, ['now-1', 'now-3'],
     [(405, 348), (550, 442)], [(220, 170), (338, 207)]),
    ('SI05', 'SI0291', 1951, 0, 0, [None], [(170, 277)], [(55, 183)]),
    ('SI05', 'SI0291', 2024, 8, 8, ['now-4', 'now-3'],
     [(172, 343), (197, 269)], [(78, 215), (74, 156)]),
)


def gesture(cdp, start, end):
    for step in range(6):
        points = [dict(id=i+1, x=round(x+(u-x)*step/5), y=round(y+(v-y)*step/5))
                  for i, ((x, y), (u, v)) in enumerate(zip(start, end, strict=True))]
        cdp.send('Input.dispatchTouchEvent',
                 dict(type='touchMove' if step else 'touchStart', touchPoints=points))
    cdp.send('Input.dispatchTouchEvent', dict(type='touchEnd', touchPoints=[]))


def exercise(page, out, width, post):
    touch = width == 390
    canvas = page.locator('#webgl')
    stage = page.locator('#stage')
    cdp = page.context.new_cdp_session(page) if touch else None
    point = page.touchscreen.tap if touch else page.mouse.click
    rows = []

    def press(name):
        element = page.locator('#' + name)
        element.tap() if touch else element.click()

    def ready(year, mode):
        page.wait_for_function("""([code,date,mode])=>{
            const s=document.getElementById("stage").dataset
            return s.ready==="yes" && s.area===code && +s.year===date && s.mode===mode
        }""", arg=[code, year, mode])

    def capture(name):
        canvas.screenshot(path=out / f'{width}-{key}-{year}-{name}.png', scale='css')

    for key, code, year, outlines, volumes, expected, fit, rotated in CASES:
        if year == 1951:
            if rows:
                page.evaluate('k=>location.hash="#pair/"+k+"/1951/photo"', key)
            ready(year, 'photo')
            press('browseBuilding')
            press('orbit')
        else:
            press('y2024')
        ready(year, 'orbit')
        press('fit')
        canvas.evaluate('el=>el.scrollIntoView({block:"center"})')
        if not post:
            capture('default')
        box = canvas.bounding_box()
        w = box['width']
        x, y = box['x'] + w/2, box['y'] + box['height']/2
        before = stage.evaluate('el=>({...el.dataset})')
        totals = [int(before['count']), int(before['volumes'])]
        message = page.inner_text('#message')
        if (totals != [outlines, volumes] or before['test'] != 'all'
                or page.input_value('#scope') != 'dated'
                or ('Flat aerial' in message) != (volumes == 0)):
            raise ValueError((key, year, before, message))
        if page.evaluate('document.documentElement.scrollWidth > innerWidth+1'):
            raise ValueError(f'Horizontal overflow at {width} on {key}/{year}')

        hits = []
        if not post:
            for u, v in fit:
                point(box['x'] + w*u/680, box['y'] + w*v/680)
                hits.append(stage.get_attribute('data-picked'))
            capture('last-tap')
        point(x, y)
        dest = (x + w*.063, y + w*.036)
        if touch:
            gesture(cdp, [(x, y)], [dest])
            gesture(cdp, [(x-50, y), (x+50, y)], [(x-61, y), (x+61, y)])
        else:
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(*dest, steps=5)
            page.mouse.up()
            page.mouse.move(x, y)
            page.mouse.wheel(0, -380)
        page.wait_for_function("""()=>+document.getElementById('stage').dataset.zoom > .85""")
        after = stage.evaluate('el=>({...el.dataset})')
        if abs(float(after['azimuth']) - float(before['azimuth'])) < .3:
            raise ValueError(f'No rotation at {key}/{year}')
        if post:
            for u, v in rotated:
                point(box['x'] + u, box['y'] + v)
                hits.append(stage.get_attribute('data-picked'))
        capture('orbited-tap' if post else 'orbited')
        if hits != expected:
            raise ValueError((key, year, width, post, hits, expected))
        rows.append(dict(key=key, code=code, date=year, counts=totals, hits=hits,
                         canvas_css=w, notice=message, zoom=float(after['zoom']),
                         azimuth=float(after['azimuth'])))
        print(key, year, width, 'post' if post else 'fit', totals, hits, flush=True)
    return rows


def run(html, out):
    out = private_root(out)
    out.mkdir(parents=True, exist_ok=True)
    raw = html.read_bytes()
    pin = digest(raw)
    if pin != read(html.with_suffix('.json'))['html']:
        raise ValueError('Atlas build receipt mismatch')
    errors, runs = [], []
    with TemporaryDirectory(dir=out) as folder:
        work = Path(folder)
        http = serve(raw)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=shutil.which('chromium'), args=FLAGS)
                version = browser.version
                for width, height, post in ((390, 844, False), (390, 844, True), (1360, 985, False)):
                    page = open_reader(browser, http, width, height, errors, '#pair/BX01/1951/photo')
                    rows = exercise(page, work, width, post)
                    page.context.close()
                    file = '390-post-result.json' if post else f'{width}-result.json'
                    detail = dict(html=pin, width=width, height=height, post=post, cases=rows)
                    (work / file).write_text(json.dumps(detail, indent=1)+'\n')
                    runs.append(dict(width=width, height=height, post=post, log=file))
                browser.close()
        finally:
            http.shutdown()
            http.server_close()
        if errors or len(list(work.glob('*.png'))) != 42:
            raise ValueError(f'Incomplete sparse review {errors[:5]}')
        checks = ''.join(f'{digest(p.read_bytes())}  {p.name}\n' for p in sorted(work.iterdir()))
        (work / 'SHA256SUMS.txt').write_text(checks)
        fields = ('key', 'code', 'date', 'counts', 'hits', 'notice')
        report = dict(html=pin, chromium=version, public_export=False, historical_approval=False,
                      errors=errors, runs=runs, counts=['outlines', 'volumes'],
                      views=[{k: r[k] for k in fields} for r in rows],
                      screenshots=42, checksum_list_sha256=digest(checks.encode()))
        (work / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1)+'\n')
        for file in work.iterdir():
            file.replace(out / file.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    run(args.html, args.out)

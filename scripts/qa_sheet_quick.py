"""Offline portrait and landscape touch QA for the private five-borough start page."""
import argparse
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

from city_frames import digest, private_root, read
from qa_city_compare import serve
from qa_city_sheets import FLAGS, model
from qa_sheets_south import gesture

# Candidate roof taps measured on the 320 px orbit panels of the 1951 captures.
TAPS = {
    'union_square': [(95, 58), (238, 104), (87, 208)],
    'astoria_33_31': [(113, 87), (86, 130), (206, 190)],
    'charlotte_st': [(68, 214), (146, 182), (207, 133)],
    'eastern_pkwy': [(145, 205), (139, 231), (188, 125)],
    'SI0191': [(101, 72), (69, 206), (99, 215), (111, 173), (106, 113), (83, 144)],
}
# Rotate only after the last screenshot so the four dates share a camera.
YEARS = (1924, 1996, 2024, 1951)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def open_touch(browser, url, width, height, errors, fragment=''):
    # Both orientations must remain touch-enabled, including the wider viewport.
    page = browser.new_page(viewport=dict(width=width, height=height), device_scale_factor=1,
                            is_mobile=True, has_touch=True, service_workers='block')
    page.set_default_timeout(20000)
    page.on('pageerror', lambda e: errors.append(str(e)[:300]))
    page.on('console', lambda m: errors.append(m.text[:300]) if m.type == 'error' else None)
    page.on('request', lambda r: errors.append(r.url[:150])
            if not r.url.startswith((url, 'data:', 'blob:')) else None)
    page.on('response', lambda r: errors.append(str(r.status)) if r.status >= 400 else None)
    page.goto(url + fragment, wait_until='load', timeout=90000)
    page.context.set_offline(True)
    return page


def ready(page, code, year=None):
    page.wait_for_function("""([code,year])=>{
        const s=document.getElementById('stage').dataset
        return s.ready==='yes' && s.area===code && (!year || +s.year===year)
    }""", arg=[code, year])
    state = page.locator('#stage').evaluate('s=>({...s.dataset})')
    check(state['mode'] == 'orbit' and page.is_visible('#webgl'), f'Expected 3D {code}/{year}')
    check(page.input_value('#place') == code and page.input_value('#scope') == 'dated',
          'Wrong area or scope')
    check(page.get_attribute('#y' + state['year'], 'aria-pressed') == 'true', 'Timeline selection')
    return state


def fit(page, width):
    size = page.evaluate('()=>[innerWidth,document.documentElement.scrollWidth,navigator.maxTouchPoints]')
    check(size[0] == width and size[1] <= width + 1 and size[2] > 0, f'Viewport {width} vs {size}')


def inspect_map(page, code, width, source, out):
    page.locator('#openSources').tap()
    dialog = page.locator('#blockSources')
    dialog.wait_for(state='visible')
    image = dialog.locator('img')
    image.evaluate('el=>el.decode()')
    check(dialog.locator('h2').inner_text() == source['title']
          and dialog.locator('a').get_attribute('href') == source['url']
          and image.get_attribute('src') == 'data:image/webp;base64,' + source['src']
          and image.get_attribute('alt') == source['reading']
          and source['limit'] in dialog.inner_text(), f'Map mismatch at {code}')
    check(dialog.evaluate('el=>el.scrollWidth<=el.clientWidth+1'), f'Dialog overflow at {code}')
    fit(page, width)
    name = f'{width}-{code}-census.jpg'
    shot = page.screenshot(type='jpeg', quality=92, scale='css', animations='disabled')
    (out / name).write_bytes(shot)
    dialog.get_by_role('button', name='Compare 1951 aerial').tap()
    page.wait_for_function("""code=>{
        const s=document.getElementById('stage').dataset
        return s.ready==='yes' && s.area===code && +s.year===1951 && s.mode==='photo'
    }""", arg=code)
    check(not dialog.is_visible() and page.is_visible('#map'), 'Aerial jump failed')
    page.locator('#orbit').tap()
    ready(page, code, 1951)
    return dict(code=code, width=width, url=source['url'], file=name, sha256=digest(shot))


def exercise(browser, url, width, height, data, out, report):
    cases = data['phase']['cases']
    page = open_touch(browser, url, width, height, report['errors'])
    initial = ready(page, 'union_square', 1951)
    fit(page, width)
    check(page.locator('#place option').evaluate_all('opts=>opts.map(o=>o.value)') == list(TAPS),
          'Window list or order changed')
    canvas = page.locator('#webgl')
    cdp = page.context.new_cdp_session(page)
    for code, spots in TAPS.items():
        page.select_option('#place', code)
        ready(page, code)
        for year in YEARS:
            page.locator(f'#y{year}').tap()
            current = ready(page, code, year)
            check(abs(float(current['azimuth']) - float(initial['azimuth'])) < 1e-4
                  and current['zoom'] == initial['zoom'], f'Camera moved before {code}/{year}')
            case = cases[code][str(year)]
            count, volumes = int(current['count']), int(current['volumes'])
            check([count, volumes] == [case['outlines'], case['volumes']] and int(current['calls']) <= 2,
                  f'{code}/{year} expected {case} got {current}')
            canvas.evaluate('el=>el.scrollIntoView({block:"center"})')
            fit(page, width)
            name = f'{width}-{code}-{year}.jpg'
            shot = page.screenshot(type='jpeg', quality=92, scale='css', animations='disabled')
            (out / name).write_bytes(shot)
            record = dict(width=width, height=height, code=code, date=year, outlines=count,
                          volumes=volumes, calls=int(current['calls']), file=name, sha256=digest(shot))
            if year == 1951:
                bb = canvas.bounding_box()
                x, y, side = bb['x'], bb['y'], bb['width']
                check(x >= 0 and y >= 0 and y + bb['height'] <= height + 1, f'Clipped canvas {bb}')
                if width < height:
                    check(volumes > 0 and not current.get('picked'), 'Expected unselected masses')
                    for u, v in spots:
                        page.touchscreen.tap(x + side*u/320, y + side*v/320)
                        picked = page.get_attribute('#stage', 'data-picked')
                        if picked:
                            record.update(picked=picked, tap320=[u, v])
                            break
                    check(record.get('picked') and page.inner_text('#pick').strip(), f'No roof pick {code}')
                    fit(page, width)
                cx, cy = x + side/2, y + side/2
                gesture(cdp, [(cx, cy)], [(cx + side*.13, cy + side*.035)])
                delta = abs(float(page.get_attribute('#stage', 'data-azimuth')) - float(current['azimuth']))
                check(delta > .1, f'Touch rotation failed at {code}')
                record['drag_radians'] = round(delta, 4)
                # Let Chromium leave its post-drag tap suppression interval.
                page.wait_for_timeout(450)
                page.locator('#fit').tap()
                page.wait_for_function('a=>Math.abs(+document.getElementById("stage").dataset.azimuth-a)<1e-4',
                                       arg=float(initial['azimuth']), timeout=3000)
            report['shots'].append(record)
            print(width, code, year, volumes, record.get('picked', ''), flush=True)
        report['maps'].append(inspect_map(page, code, width, data['block']['census'][code], out))
    page.context.close()
    # Exercise a fresh load with a nondefault location and year, not a warm state.
    fragment = '#charlotte_st/1996/orbit/dated'
    page = open_touch(browser, url, width, height, report['errors'], fragment)
    state = ready(page, 'charlotte_st', 1996)
    fit(page, width)
    check(int(state['volumes']) == cases['charlotte_st']['1996']['volumes'], 'Direct hash counts')
    report['direct'].append(dict(width=width, fragment=fragment, volumes=int(state['volumes'])))
    page.context.close()


def run(html, out):
    out = private_root(out)
    out.mkdir(exist_ok=True, parents=True)
    raw = html.read_bytes()
    data = model(raw, read(html.with_suffix('.json')))
    check([a['code'] for a in data['index']] == list(TAPS) and data['block']['compact']
          and not data['block'].get('draft'), 'Unexpected five-borough edition')
    report = dict(html=digest(raw), draft=False, passed=False, errors=[], shots=[], maps=[], direct=[],
                  public_export=False, historical_approval=False)
    http = serve(raw)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'), args=FLAGS)
            report['chromium'] = browser.version
            for w, h in ((390, 844), (844, 390)):
                exercise(browser, f'http://127.0.0.1:{http.server_port}/', w, h,
                         data, out, report)
            browser.close()
        check(not report['errors'] and len(report['shots']) == 40 and len(report['direct']) == 2
              and len(report['maps']) == 10,
              f"Browser errors or incomplete coverage {report['errors'][:3]}")
        report['passed'] = True
    except Exception as exc:
        report['errors'].append(str(exc)[:500])
        raise
    finally:
        http.shutdown()
        http.server_close()
        (out / 'report.json').write_text(json.dumps(report, indent=1, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    run(args.html, args.out)

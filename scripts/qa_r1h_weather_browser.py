"""Exercise packaged station, skyline clock and recovery on the 3D pilot without network."""
import argparse
from datetime import date
from hashlib import sha256
import json
import mimetypes
from pathlib import Path
import shutil
from urllib.parse import unquote, urlsplit

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://clock.invalid'
STATION = 'data/usw00094728_daily_1869_2026.json.gz'
FRAMES = "async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}"
STATE = """()=>{
 const by=id=>document.getElementById(id),text=id=>by(id).innerText;
 const buttons=Array.from(by('moment-presets').children);
 return {date:text('doy-readout'),year:text('year-readout'),day:+by('doy-slider').value,
   max:+by('doy-slider').max, time:text('hour-readout'),sliderHour:+by('hour-slider').value,minutes:Math.round(60*by('hour-slider').value),
   sun:text('sun-reading'),badge:text('hud-weather'),details:text('weather-details'),
   pilot:text('hud-pilot-label'),controls:buttons.map(b=>b.innerText),library:buttons.find(b=>b.textContent.startsWith("1941-02-01"))?.title,
   tiles:text('hud-tiles-stats'),overflow:buttons.some(b=>b.scrollWidth>b.clientWidth+1),
   weatherVisible:by('hud-weather').checkVisibility(),secure:isSecureContext};
}"""


def verify_captures(out: Path):
    """Check the copied frames and the foreground Bronx building away from all overlays."""
    data = json.loads((out / 'clock.json').read_text())
    assert len(data['rows']) == 20 and not data['errors']
    for row in data['rows']:
        assert row['sha256'] == sha256((out / (row['name'] + '.png')).read_bytes()).hexdigest()
    region = (570, 365, 800, 635)
    results = {}

    def crop(name):
        with Image.open(out / (name + '.png')) as frame:
            return np.array(frame.crop(region).convert('RGB'), dtype=np.int16)

    onset = crop('onset')
    for name in ('1977-07-13', 'before', 'onset', 'last-minute', 'civil-midnight'):
        patch = crop(name)
        difference = np.abs(patch - onset).max(axis=2)
        warm = (patch[:, :, 0] > 120) & (patch[:, :, 0] > patch[:, :, 2] * 1.2)
        results[name] = dict(any_delta=int((difference > 0).sum()),
                             delta_over_4=int((difference > 4).sum()), warm=int(warm.sum()))
    for name in ('1977-07-13', 'last-minute'):
        assert results[name]['delta_over_4'] == 0, results
    for name in ('before', 'civil-midnight'):
        assert results[name]['delta_over_4'] > 1000 and results[name]['warm'] > results['onset']['warm'], results
    return dict(region=region, frames=results, clock_sha256=sha256((out / 'clock.json').read_bytes()).hexdigest())


def run(full: Path, out: Path):
    full, out = full.resolve(), out.resolve()
    assert not out.is_relative_to(ROOT) and not out.is_relative_to(full)
    out.mkdir(exist_ok=True, parents=True)
    assert (full / STATION).is_file()
    hashes = {p.name: sha256(p.read_bytes()).hexdigest() for p in
              [full / 'index.html', full / STATION, *(full / 'assets').glob('index-*.js')]}
    rows, errors, reads = [], [], []
    corrupt = False

    def route_local(route):
        url = urlsplit(route.request.url)
        relative = unquote(url.path).lstrip('/') or 'index.html'
        path = (full / relative).resolve()
        if not route.request.url.startswith(HOST + '/') or not path.is_relative_to(full) or not path.is_file():
            errors.append(route.request.url)
            return route.abort()
        if relative == STATION:
            reads.append('damaged' if corrupt else 'intact')
            if corrupt:
                return route.fulfill(status=200, body=b'{}', content_type='application/json')
        return route.fulfill(path=path, content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                     args=['--enable-unsafe-swiftshader', '--use-angle=swiftshader'])
        page = browser.new_page(viewport={'width': 1280, 'height': 850}, service_workers='block')
        page.set_default_timeout(90000)
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.route('**/*', route_local)

        def open_pilot():
            page.goto(HOST + '/?pilot=charlotte_st')
            page.wait_for_function("""()=>/Tiles: [1-9].*Calls: [1-9]/.test(document.getElementById('hud-tiles-stats').textContent)""")

        def capture(name, iso, text, time=None):
            page.evaluate(FRAMES)
            row = page.evaluate(STATE)
            img = page.screenshot(path=out / f'{name}.png')
            row.update(name=name, sha256=sha256(img).hexdigest())
            rows.append(row)
            (out / 'clock.json').write_text(json.dumps(dict(rows=rows, errors=errors, reads=reads,
                                          build=hashes, chromium=browser.version), indent=2) + '\n')
            print(name, row['time'], row['badge'], row['sun'], flush=True)
            assert not errors, errors
            assert row['weatherVisible'] and row['secure'] and not row['overflow'], row
            assert row['year'] + '-' + row['date'] == iso == row['badge'][:10], row
            assert row['day'] == date.fromisoformat(iso).timetuple().tm_yday
            assert text in row['badge'] and 'Azimuth' in row['sun'], row
            assert not time or row['time'] == time, row
            h, m = map(int, row['time'].split(':'))
            assert row['minutes'] == h * 60 + m, row
            return row

        def change(*values):
            page.evaluate("""values=>{for (const [name,value] of values) {
              const el=document.getElementById(name+'-slider'); el.value=value;
              el.dispatchEvent(new Event('input', {bubbles:true}));
            }}""", values)

        def preset(iso, text, time):
            page.locator('#moment-presets button').filter(has_text=iso).click()
            page.wait_for_function("iso=>document.getElementById('hud-weather').textContent.startsWith(iso)", arg=iso)
            return capture(iso, iso, text, time)

        open_pilot()
        normal = preset('1977-10-05', '11.7 / 20 °C', '10:46')
        assert 'above horizon' in normal['sun'] and len(normal['controls']) == 6
        assert '1869-01-01 to 2026-12-16' in normal['details']
        outage = preset('1977-07-13', 'Blackout · 21:36 EDT', '20:35')
        assert 'direct light off' in outage['sun'] and outage['sun'] != normal['sun']
        hour = page.locator('#hour-slider')
        hour.press('ArrowLeft')
        before = capture('before', '1977-07-13', '22.8 / 33.9 °C', '20:34')
        assert 'Blackout' not in before['badge'] and before['sun'] != outage['sun']
        hour.press('ArrowRight')
        restored = capture('onset', '1977-07-13', 'Blackout', '20:35')
        assert restored['sun'] == outage['sun'] and restored['badge'] == outage['badge']
        change(('hour', 1378 / 60))
        capture('last-minute', '1977-07-13', 'Blackout', '22:58')
        hour.press('ArrowRight')
        assert 'Blackout' not in capture('civil-midnight', '1977-07-13', '33.9 °C', '22:59')['badge']
        library = preset('1941-02-01', 'Snow depth 51 mm', '11:50')
        assert '1941-02-01 Library inspection' in library['controls']
        assert 'public inspection' in library['library'] and 'Central Park snow depth' in library['library']
        preset('1888-03-13', 'Estimated depth 330 mm', '08:55')
        preset('1924-06-15', '13.3 / 28.3 °C', '13:04')
        wet = preset('1996-10-20', 'Precip 3.8 mm', '14:49')
        assert '1996-10-20 Precipitation' in wet['controls'] and '1924-06-15 Summer' in wet['controls']
        change(('era', 2024), ('doy', 60))
        capture('leap', '2024-02-29', '°C')
        change(('doy', 366))
        assert capture('leap-end', '2024-12-31', '°C')['max'] == 366
        change(('era', 2025))
        assert capture('nonleap-end', '2025-12-31', '°C')['max'] == 365
        change(('era', 2026), ('doy', 350))
        capture('last-row', '2026-12-16', 'Precip 2.8 mm')
        change(('doy', 351))
        late = capture('after-end', '2026-12-17', 'Weather unavailable')
        assert '°C' not in late['badge'] and 'Precip' not in late['badge']
        change(('era', 1856), ('doy', 1))
        capture('before-start', '1856-01-01', 'Weather unavailable')
        change(('era', 1869), ('doy', 122))
        gap = capture('partial', '1869-05-02', 'Temperature unavailable')
        assert 'Precip 17.8 mm' in gap['badge']
        corrupt = True
        open_pilot()
        broken = capture('damaged', '1977-10-05', 'Weather unavailable')
        assert not broken['controls'] and 'Reload' in broken['details']
        change(('hour', 0))
        assert 'direct light off' in capture('no-station-night', '1977-10-05', 'Weather unavailable')['sun']
        corrupt = False
        open_pilot()
        again = capture('recovered', '1977-10-05', '11.7 / 20 °C')
        assert again['controls'] == normal['controls'] and again['sun'] == normal['sun']
        assert reads == ['intact', 'damaged', 'intact']
        browser.close()
        assert not errors, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('full', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--verify-only', action='store_true', help='Check an existing receipt and PNGs')
    args = parser.parse_args()
    if not args.verify_only:
        run(args.full, args.out)
    print(json.dumps(verify_captures(args.out), indent=2))

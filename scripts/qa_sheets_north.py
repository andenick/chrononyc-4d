"""Replay year tests for three northern windows in the private City atlas."""
import argparse
from base64 import b64decode
import gzip
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

from city_frames import digest, private_root, read
from qa_city_compare import serve
from qa_city_sheets import FLAGS, model, open_reader


TESTS = {'QN07': (1950,), 'QN10': (1950,), 'MN03': (1950, 1952)}
CAPTURE = """({code, date, focus, replay, all, only, omit}) => {
 const $ = id => document.getElementById(id), s = $('stage').dataset
 const need = (ok, what) => { if (!ok) throw Error(replay+' '+what+' '+JSON.stringify(s)) }
 const canvas = document.createElement('canvas')
 canvas.width = 1600
 canvas.height = 320
 const ctx = canvas.getContext('2d')
 ctx.fillStyle = '#203835'
 ctx.fillRect(0,0,1600,320)
 ctx.imageSmoothingQuality = 'high'
 const panel = (id, i) => ctx.drawImage($(id),320*i,0,320,320)
 function check(test, counts) {
   need(s.area===code && +s.year===date && s.mode==='orbit' && s.test===test, test)
   need(+s.count===counts[0] && +s.volumes===counts[1] && +s.calls<=2, 'counts')
   need(+s.start===focus && !$('blockControls').hidden, 'filter')
 }
 check('omit',omit)
 need($('replay').hash===replay, 'replay')
 $('allStarts').click()
 check('all',all)
 $('photo').click()
 need(s.mode==='photo' && +s.magnification===1,'photo')
 panel('map',0)
 $('plan').click()
 need(s.mode==='plan' && +s.count===all[0],'plan')
 panel('map',1)
 $('orbit').click()
 $('startYear').value=String(focus)
 $('startYear').dispatchEvent(new Event('change'))
 check('all',all)
 panel('webgl',2)
 $('noStart').click()
 check('omit',omit)
 panel('webgl',3)
 need($('replay').hash===replay && $('noStart').getAttribute('aria-pressed')==='true','omit control')
 const notice=$('message').textContent
 $('oneStart').click()
 check('only',only)
 panel('webgl',4)
 $('allStarts').click()
 check('all',all)
 return {jpg:canvas.toDataURL('image/jpeg',.95).split(',')[1], notice}
}"""


def scenarios(data):
    """Independently count current and retired records, including missing heights."""
    windows = {r['code']: r for r in data['index']}
    cards = {r['key']: r for r in data['atlas']['cards']}
    for key, years in TESTS.items():
        code = cards[key]['code']
        vectors = json.loads(gzip.decompress(b64decode(windows[code]['vectors'], validate=True)))
        for date in (1951, 1996):
            phase = data['phase']['cases'][code][str(date)]
            if phase['hide'] or phase['flat'] or phase['deck']:
                raise ValueError('Revisit special-case filtering for '+code)
            base = [r for r in vectors if r[5] and r[5] < date and
                    ((r[7] and r[6] and r[6] > date) or (not r[7] and not r[6]))]
            totals = [len(base), sum(bool(r[2]) for r in base)]
            if totals != [phase['outlines'], phase['volumes']]:
                raise ValueError('Unexpected baseline for '+code)
            for focus in years:
                selected = [r for r in base if r[5] == focus]
                only = [len(selected), sum(bool(r[2]) for r in selected)]
                yield dict(key=key, code=code, date=date, focus=focus,
                           replay=f'#{code}/{date}/orbit/dated/omit/{focus}',
                           all=totals, only=only, omit=[a-b for a, b in zip(totals, only)])


def run(html, out):
    out = private_root(out)
    out.mkdir(exist_ok=True, parents=True)
    raw = html.read_bytes()
    data = model(raw, read(html.with_suffix('.json')))
    scenarios_to_test = list(scenarios(data))
    errors, views = [], []
    http = serve(raw)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'), args=FLAGS)
            version = browser.version
            page = open_reader(browser, http, 1360, 975, errors, scenarios_to_test[0]['replay'])
            for case in scenarios_to_test:
                page.evaluate('h=>{location.hash=h}', case['replay'])
                page.wait_for_function("""c=>{
                  const s=document.getElementById('stage').dataset
                  return s.ready==='yes' && s.area===c.code && +s.year===c.date &&
                      s.mode==='orbit' && s.test==='omit' && +s.start===c.focus
                }""", arg=case)
                result = page.evaluate(CAPTURE, case)
                image = b64decode(result.pop('jpg'), validate=True)
                file = '{key}-{date}-{focus}.jpg'.format(**case)
                (out/file).write_bytes(image)
                views.append(dict(**case, **result, file=file, sha256=digest(image)))
                print(file, case['all'], case['omit'], flush=True)
            browser.close()
    finally:
        http.shutdown()
        http.server_close()
    if errors or len(views) != 8:
        raise ValueError(f'Failed north tests {errors[:3]}')
    receipt = dict(html=digest(raw), chromium=version, public_export=False,
                   historical_approval=False, errors=errors, counts=['outlines','volumes'],
                   panels=['photo', 'plan', 'orbit', 'omit', 'only'], views=views)
    (out/'report.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=1)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    run(args.html, args.out)

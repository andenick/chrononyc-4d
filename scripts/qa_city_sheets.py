"""Re-render each private map at its comparison date using the built reader."""
import argparse
from base64 import b64decode
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

from city_block_sources import SITES, detail, url
from city_field import MARKER
from city_frames import REG, private_root, read, digest
from city_sheets import studies
from qa_city_compare import serve

FLAGS = ['--disable-accelerated-2d-canvas','--use-angle=swiftshader','--enable-unsafe-swiftshader']
CAPTURE = """async r=>{
 const $=id=>document.getElementById(id), s=$('stage').dataset
 const need=(v,w)=>{if(!v)throw Error(r.key+' '+w+' '+JSON.stringify(s))}
 $('mapPick').value=r.key
 $('mapPick').dispatchEvent(new Event('change'))
 await Promise.all([$('atlasCrop').decode(),$('wholePrint').decode()])
 for(let n=0;n<300 && (s.ready!=='yes'||s.area!==r.code||s.year!==String(r.default));n++)
   await new Promise(done=>setTimeout(done,10))
 need(s.ready==='yes'&&s.mode==='photo'&&s.area===r.code&&+s.year===r.default,'aerial')
 need($('sheets').dataset.card===r.key&&$('caseTitle').textContent===r.title,'wrong pair')
 need($('printReading').textContent===r.reading&&$('mapHint').textContent.includes(r.limit),'notes')
 need($('printCredit').querySelector('a').getAttribute('href')===r.url,'source')
 const refs=Array.from($('links').querySelectorAll('a'),a=>a.getAttribute('href'))
 need(refs.includes(r.retired)&&refs.includes(r.tile),'citation '+r.tile)
 const canvas=document.createElement('canvas')
 canvas.width=960;canvas.height=320
 const ctx=canvas.getContext('2d')
 ctx.fillStyle='#203835';ctx.fillRect(0,0,960,320)
 ctx.imageSmoothingQuality='high'
 ctx.drawImage($('atlasCrop'),0,0,320,320)
 ctx.drawImage($('map'),320,0,320,320)
 $('scenePlan').click()
 need(s.mode==='plan'&&+s.count===r.outlines,'plan '+r.outlines)
 $('sceneOrbit').click()
 need(s.mode==='orbit'&&+s.volumes===r.volumes&&+s.calls<=2,'3D '+r.volumes)
 ctx.drawImage($('webgl'),640,0,320,320)
 return {calls:+s.calls,jpg:canvas.toDataURL('image/jpeg',.92).split(',')[1],flags:$('message').textContent}
}"""


def open_reader(browser, http, width, height, errors, fragment=''):
    mobile = width < 500
    p = browser.new_page(viewport=dict(width=width,height=height), is_mobile=mobile,
                         has_touch=mobile, service_workers='block')
    p.on('pageerror',lambda e: errors.append(str(e)[:300]))
    p.on('console',lambda msg: errors.append(msg.text[:300]) if msg.type=='error' else None)
    root = f'http://127.0.0.1:{http.server_port}/'
    p.on('request',lambda r: errors.append(r.url[:100]) if not r.url.startswith((root,'data:','blob:')) else None)
    p.goto(root+fragment,timeout=90000)
    p.context.set_offline(True)
    return p


def model(raw, receipt):
    if digest(raw) != receipt['html']:
        raise ValueError('Build hash mismatch')
    return json.loads(raw.decode().split(MARKER,1)[1].split('</script>',1)[0])


def capture(html, out):
    out = private_root(out)
    out.mkdir(exist_ok=True)
    raw = html.read_bytes()
    data = model(raw,read(html.with_suffix('.json')))
    cases = data['phase']['cases']
    places = {r['code']:r for r in read(REG/'frame-sources.json')['windows']}
    rows = studies(places)
    errors, cards = [], []
    report = dict(html=digest(raw),draft=False,passed=False,errors=errors,cards=cards)
    http = serve(raw)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=shutil.which('chromium'),args=FLAGS)
            p = open_reader(b,http,1360,975,errors)
            for r in rows:
                key, code, date = r['key'], r['code'], r['default']
                place = places[code]
                grid = detail(place,date) if code in SITES else place
                x,y = ((grid[k]+grid['size']//2)//256 for k in ('left','top'))
                c = cases[code][str(date)]
                card = dict(r,date=date,tile=url(date,grid['z'],x,y),volumes=c['volumes'],outlines=c['outlines'])
                result = p.evaluate(CAPTURE,dict(card,retired=place['retired_url']))
                raw_image = b64decode(result.pop('jpg'),validate=True)
                (out/(key+'.jpg')).write_bytes(raw_image)
                cards.append(dict(card,**result,capture=digest(raw_image)))
                print(key,code,c['volumes'],result['flags'],flush=True)
            b.close()
        report['passed'] = not errors and len(cards)==55
    finally:
        http.shutdown()
        http.server_close()
        (out/'report.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
    if not report['passed']:
        raise ValueError(errors[:4])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('html',type=Path)
    cli.add_argument('out',type=Path)
    args = cli.parse_args()
    capture(args.html,args.out)

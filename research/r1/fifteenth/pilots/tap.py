"""Real WebGL-disabled Chromium. Test interior points, displayed sources and disputed records."""
import base64
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from threading import Thread

from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


HERE=Path(__file__).resolve().parent
controls=json.loads((HERE/'controls.json').read_bytes())
design=json.loads((HERE/'reservation.json').read_bytes())
pack=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
assert not out.is_relative_to(HERE.parents[3])
out.mkdir(exist_ok=True,parents=True)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sweep(page,url,slug):
    page.goto(url+'?review='+slug)
    page.wait_for_selector('#m-map[data-state="ready"]',timeout=10000)
    assert page.evaluate("!document.createElement('canvas').getContext('webgl2')")
    c=page.locator('#m-map')
    def view():
        return json.loads(c.get_attribute('data-view'))
    def year(y):
        page.locator(f'#m-years button[value="{y}"]').click()
        page.wait_for_selector('#m-map[data-state="ready"]')
        assert str(view()['year'])==str(y)
    def select(uid):
        page.locator('#m-index').select_option(uid)
        assert view()['selected']==uid
    def detail():
        return page.inner_text('#m-record')
    scene=json.loads((pack/'review'/slug/'scene.json').read_bytes())
    q=controls[slug]
    anchor=design[slug]['anchor']
    target=q['locators'][anchor]
    result={}
    for y,row in q['layers'].items():
        year(y)
        page.locator('#m-fit').click()
        if view()['overlay']:
            page.locator('#m-lines').click()
        st=view()
        assert not st['overlay']
        src=pack/scene['images'][y]['path']
        assert digest(src)==row['image_sha256']
        raw=base64.b64decode(c.evaluate("e=>e.toDataURL().split(',')[1]"))
        with Image.open(BytesIO(raw)) as canvas:
            W,H=canvas.size
            x,y0,r,t=scene['box']
            scale=min(W/(r-x),H/(t-y0))
            w=(r-x)*scale
            h=(t-y0)*scale
            left=(W-w)/2
            top=(H-h)/2
            crop=canvas.convert('RGB').crop(tuple(round(v) for v in (left,top,left+w,top+h)))
            with Image.open(src) as image:
                def vector(im):
                    return np.asarray(im.convert('L').resize((80,80)),dtype=float).ravel()
                corr=np.corrcoef(vector(image),vector(crop))[0,1]
        assert corr>.94,(slug,y,corr)
        page.locator('#m-lines').click()
        page.locator('#m-search').fill('x')
        page.locator('#m-search').fill('')
        assert not view()['selected']
        px,py=target['point']
        c.click(position={'x':left+(px-x)*scale,'y':top+(t-py)*scale})
        assert view()['selected']==target['id'],(slug,y,view())
        assert view()['visible']
        page.locator('#m-station').click()
        assert view()['selected']==target['id']
        assert view()['date'].startswith(str(row.get('sheet',{}).get('photo',y)))
        shot=out/f'{slug}-{y}.jpg'
        page.screenshot(path=str(shot),type='jpeg',quality=84)
        result[y]=dict(gray_corr=round(float(corr),5),date=view()['date'],count=view()['count'],target=target['id'])
    year(1924)
    seam=q['locators']['2124572' if slug=='charlotte_st' else '3029667']
    select(seam['id'])
    assert 'Intersects scan damage' in detail()
    page.locator('#m-date').select_option('2024-07-01')
    assert view()['visible'] and 'Intersects scan damage' in detail()
    page.screenshot(path=str(out/f'{slug}-damage.jpg'),type='jpeg',quality=84)
    year(1951)
    assert view()['visible'] and 'Intersects scan damage' not in detail()
    dt=page.locator('#m-date')
    if slug=='charlotte_st':
        for n in ('2124572','2124436'):
            select('bldg_bx_b2977_'+n)
            for d in (2003,2013,2014):
                dt.select_option(str(d)+'-07-01')
                assert view()['visible']==(d==2014)
        for phase,d in [('tenement_1924','1924'),('ruin_1977','1977'),('ranch_1985','1996')]:
            dt.select_option(d+'-07-01')
            select('bldg_bx_charlotte_1565_'+phase)
            assert not view()['visible']
    else:
        dt.select_option('follow')
        select(q['locators']['3029665']['id'])
        assert view()['visible']
        year(1947)
        assert not view()['visible']
        page.screenshot(path=str(out/'bk-library.jpg'),type='jpeg',quality=84)
        dt.select_option('1941-07-01')
        assert view()['visible']
    return result


if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=pack))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    report={'app':digest(pack/'index.html'),'accepted':False,'errors':[]}
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl','--disable-gpu'])
            page=browser.new_page(viewport={'width':1366,'height':900})
            page.on('console',lambda msg:report['errors'].append(msg.text) if msg.type=='error' else None)
            page.on('pageerror',lambda ex:report['errors'].append(str(ex)))
            page.route('**/*',lambda rt:rt.continue_() if rt.request.url.startswith((url,'data:','blob:')) else rt.abort())
            for slug in controls:
                report[slug]=sweep(page,url,slug)
            browser.close()
    finally:
        server.shutdown()
    print(json.dumps(report,indent=2))
    assert not report['errors']

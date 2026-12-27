"""Offline checks against unmodified private comparison assets, served on loopback only."""
from contextlib import contextmanager
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
from shutil import which
from threading import Thread
from urllib.parse import urlsplit

import numpy as np
from playwright.sync_api import sync_playwright
from shapely import union_all
from shapely.geometry import Point, Polygon

HERE=Path(__file__).resolve().parent
BX,BK,MN,QN='charlotte_st','eastern_pkwy','union_square','astoria_33_31'
SUBJECTS={BX:['2010282'],BK:['3347227'],MN:['1676'],QN:['4008898','4009053','4430932','4008438']}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def footprint(r):
    return Point(r['point']).buffer(3,quad_segs=6) if 'point' in r else union_all([Polygon(p[0],p[1:]) for p in r['parts']])


def uid(scene,key):
    row,=[r for r in scene['records'] if r['id']==key or r.get('bin')==key or
          (key=='1676' and r['id']=='6rrm-vxj9-1676-0')]
    return row


def scene_data(root,slug):
    f=root/'review'/slug/'scene.json'
    d=json.loads(f.read_bytes())
    assert d['slug']==slug and not d['public'] and not d['registration_accepted']
    checks={}
    for y,m in d.get('masks',{}).items():
        mask=union_all([Polygon(g) for g in m['rings']])
        affected={r['id'] for r in d['records'] if mask.intersects(
          Point(r['point']) if 'point' in r else footprint(r))}
        assert affected==set(m['affected'])
        checks[y]=dict(count=len(affected),subject_clear=all(
          not footprint(uid(d,k)).intersects(mask) for k in SUBJECTS[slug]))
    return d,dict(scene=digest(f),damaged=checks)


@contextmanager
def browser(root,out,mobile=False):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    out.mkdir(exist_ok=True,parents=True)
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self,*args):
            pass
    host=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root.resolve())))
    thread=Thread(target=host.serve_forever,daemon=True)
    thread.start()
    addr='127.0.0.1:'+str(host.server_port)
    errors=[]
    def route(r):
        if urlsplit(r.request.url).netloc!=addr:
            errors.append('Non-loopback request')
            r.abort()
        else:
            r.continue_()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=which('chromium'),args=['--enable-unsafe-swiftshader'])
            w,h=(390,844) if mobile else (1440,900)
            p=b.new_page(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile,
                         device_scale_factor=2 if mobile else 1,service_workers='block')
            p.route('**/*',route)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            p.set_default_timeout(30000)
            yield p, 'http://'+addr+'/index.html?review=', dict(
                app=digest(root/'index.html'),browser=b.version,viewport=[w,h],errors=errors,areas={})
            p.close()
            b.close()
    finally:
        host.shutdown()
        host.server_close()
    assert not errors,errors


def ready(p):
    p.wait_for_selector('#review-scene[data-state="ready"]')
    p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))')


def state(p):
    ready(p)
    return p.evaluate("""()=>{const el=id=>document.getElementById(id), c=el('review-scene');
      return {id:el('choices').value,year:c.dataset.displayedYear,layer:el('layer').value,
        date:el('study-date').value,selection:c.dataset.selection,held:el('held').checked,
        caption:el('view-label').innerText,record:el('record').innerText,
        visible:!!el('record').getClientRects().length,notice:el('notice').innerText}}""")


def save(p,out,slug,key):
    f=out/(slug+'-'+key+'.jpg')
    p.screenshot(path=f,quality=83)
    return dict(file=f.name,sha256=digest(f))


def click(p,selector,frac,mobile=False):
    el=p.locator(selector)
    el.scroll_into_view_if_needed()
    box=el.bounding_box()
    x=box['x']+frac[0]*box['width']
    y=box['y']+frac[1]*box['height']
    assert 0<frac[0]<1 and 0<frac[1]<1
    assert p.evaluate('([x,y])=>document.elementFromPoint(x,y)?.id',[x,y])==selector[1:],(x,y,selector)
    (p.touchscreen.tap if mobile else p.mouse.click)(x,y)
    return [round(x,3),round(y,3)]


def change(p,day):
    p.locator('#study-date').evaluate("(el,d)=>{el.value=d;el.dispatchEvent(new Event('change',{bubbles:true}))}",day)
    ready(p)
    assert p.input_value('#study-date')==day


def choose(p,r):
    p.select_option('#choices',value=r['id'])
    ready(p)

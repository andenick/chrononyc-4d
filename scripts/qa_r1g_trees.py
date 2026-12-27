"""Offline pixel and record audit for the private tree reader."""
import argparse
from collections import Counter
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import io
import json
from pathlib import Path
from threading import Thread
import shutil
import base64

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from pyproj import Transformer

from r1g_sources import AREAS,DATA,PHOTOS,FROZEN,ROOT,digest,check

CASES={'charlotte_st':('194624','194647'),'eastern_pkwy':('189700','16542'),
       'union_square':('81403','27817'),'astoria_33_31':('440415','258068')}


def raster(cache,prior,slug,year,area):
    x,y,r,b=AREAS[slug]['xyz18_inclusive']
    mosaic=Image.new('RGB',((r-x+1)*256,(b-y+1)*256))
    for ref in area['photos'][str(year)]['tiles']:
        i,j=ref['x'],ref['y']
        name=f'{year}_{i}_{j}.tile'
        candidates=[cache/slug/name,prior/'epochs'/slug/name,prior/'tiles'/str(year)/f'{i}_{j}.tile']
        raw=next(p for p in candidates if p.exists()).read_bytes()
        check(digest(raw)==ref['sha256'],'Tile drift')
        with Image.open(io.BytesIO(raw)) as tile:
            mosaic.paste(tile.convert('RGB'),((i-x)*256,(j-y)*256))
    return mosaic


def readback(p,id):
    body=p.eval_on_selector(id,'c=>c.toDataURL().split(",")[1]')
    return Image.open(io.BytesIO(base64.b64decode(body))).convert('RGB')


def all_records(p,cache,slug,year,meta,out):
    source=(cache/slug/f'{year}.json').read_bytes()
    check(digest(source)==meta['surveys'][str(year)]['sha256'],'Source identity')
    rows=json.loads(source)
    id_col=DATA[year][1].split(',')[0]
    points=Counter((r['longitude'],r['latitude']) for r in rows)
    counts=Counter()
    merc=Transformer.from_crs(4326,3857,always_xy=True)
    x0,y0=meta['origin']
    meters=2*np.pi*6378137/2**26
    check(p.locator('#record option').count()==len(rows),'List count')
    p.click('#near')
    report=[]
    for start in range(0,len(rows),50):
        states=p.evaluate("""([start,end])=>{
          const q=id=>document.getElementById(id),select=q('record'),pins=q('pins'),ctx=pins.getContext('2d');
          let rows=[];
          for(let i=start;i<end;i++){
            select.selectedIndex=i;
            select.dispatchEvent(new Event("change"));
            const pixel=Array.from(ctx.getImageData(256,256,1,1).data);
            const ring=Array.from(ctx.getImageData(269,256,1,1).data);
            rows.push({id:select.value,selected:pins.dataset.selected,origin:pins.dataset.origin,pixel,ring,
              name:q('name').textContent,status:q('identity').textContent,conflict:q('conflict').textContent,
              legacy:q('legacy').textContent,shared:q('shared').textContent});
          }
          return rows;
        }""",[start,min(start+50,len(rows))])
        for j,s in enumerate(states,start):
            row=rows[j]
            id=row[id_col]
            status=row.get('condition',row.get('status'))
            lon,lat=row['longitude'],row['latitude']
            a,b=merc.transform(float(lon),float(lat))
            u,v=(2**25+a/meters-x0*256,2**25-b/meters-y0*256)
            check(s['origin']==f'{int(u)-256},{int(v)-256}','Displaced '+id)
            check(id==s['selected']==s['id'] and status in s['status'] and
                  s['name']==(row.get('spc_common') or 'Species unrecorded'),'Mismatched observation '+id)
            if year==2015:
                check(row['created_at'][:10] in s['status'],'Incorrect observation day')
            n=points[lon,lat]
            check(s['shared'].startswith(str(n)+' rows') if n>1 else not s['shared'],'Grouping '+id)
            check(s['pixel'][3]==255 and min(s['ring'])>235,'Missing marker or selection '+id)
            expected=(255,205,102) if n>1 else (255,139,134) if status in ('Stump','Dead','Planting Space') else (
                (209,189,255) if status=='Unknown' else (101,243,202))
            counts['conflicts']+=bool(s['conflict'])
            counts['pilot']+=bool(s['legacy'])
            counts['overpaint']+=tuple(s['pixel'][:3])!=expected
            report.append(dict(area=slug,census=year,id=id,shared=n,selected=True,
                               center_color=tuple(s['pixel'][:3])==expected,conflict=bool(s['conflict']),
                               pilot=bool(s['legacy']),historical_approval=False))
    check(len(report)==len(rows),'Coverage')
    p.click('#fit')
    print(slug,year,len(rows),dict(counts),flush=True)
    with (out/f'{slug}-{year}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(report[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(report)
    return counts


def ready(page,slug,year,photo):
    page.wait_for_selector(f'#photo[data-ready="{slug}/{year}/{photo}"]')


def compare(page,cache,prior,out):
    receipts=json.loads((FROZEN/'receipts.json').read_bytes())
    comparisons=[]
    totals=Counter()
    for slug,area in receipts['areas'].items():
        page.select_option('#place',slug)
        for year,year_photo in zip(DATA,(1996,2006,2016)):
            page.click(f'[data-year="{year}"]')
            ready(page,slug,year,year_photo)
            page.screenshot(path=out/f'overview-{slug}-{year}.png')
            totals.update(all_records(page,cache,slug,year,area,out))
        for year in PHOTOS:
            page.select_option('#epoch',str(year))
            ready(page,slug,2015,year)
            actual=readback(page,'#photo')
            expected=raster(cache,prior,slug,year,area)
            check(actual.size==expected.size and actual.tobytes()==expected.tobytes(),'Pixel mismatch')
            actual.save(out/f'aerial-{slug}-{year}.jpg',quality=90)
            comparisons.append(dict(area=slug,year=year,rgb=digest(actual.tobytes()),pixels=actual.width*actual.height))
        print(slug,'all five aerials identical',flush=True)
    check(not totals['overpaint'],'Selected marker color obscured')
    check(totals['pilot']==440 and totals['conflicts']==42,'Record coverage')
    (out/'results.json').write_text(json.dumps(dict(counts=dict(totals),photos=comparisons),indent=2)+'\n')


def controls(p,url,out):
    for width,height in ((1280,800),(390,844),(320,568),(844,390)):
        p.set_viewport_size(dict(width=width,height=height))
        for slug,ids in CASES.items():
            p.goto(url+'/Trees.html?paired=1#'+slug+'/2015/'+ids[0])
            ready(p,slug,2015,2016)
            check(p.input_value('#record')==ids[0],'Deep link')
            check(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Width')
            p.click('#near')
            p.click('#layer')
            check(p.eval_on_selector('#pins','c=>!c.getContext("2d").getImageData(0,0,512,512).data.some(Boolean)'),'Hidden pins')
            p.click('#layer')
            p.fill('#search',ids[1])
            p.locator('#pins').click(position={'x':p.locator('#pins').bounding_box()['width']/2,
                                                'y':p.locator('#pins').bounding_box()['height']/2})
            check(p.input_value('#record')==ids[1] and p.inner_text('#conflict'),'Point lookup')
            p.locator('#place-history summary').click()
            p.evaluate('window.scrollTo(0,0)')
            p.screenshot(path=out/f'close-{width}-{slug}.png',full_page=True)
            p.click('[data-year="2005"]')
            ready(p,slug,2005,2006)
            start=p.input_value('#record')
            p.click('#cycle')
            check(start!=p.input_value('#record'),'Shared row cycling')
            p.fill('#search','No such species 9999999')
            check(p.locator('#card').is_hidden() and p.is_disabled('#next'),'Empty selection')
            p.select_option('#kind','shared')
            p.fill('#search','')
            check(p.locator('#card').is_visible(),'Filter reset')
            p.evaluate('''()=>{for(const y of [1995,2015,2005,1995])document.querySelector('[data-year="'+y+'"]').click()}''')
            ready(p,slug,1995,1996)
        print(width,'navigation, selection, overlap and filters passed',flush=True)
    p.set_viewport_size(dict(width=1280,height=800))
    for slug in CASES:
        p.select_option('#place',slug)
        ready(p,slug,1995,1996)
        p.click('#back')
        p.wait_for_selector(f'canvas[data-state="ready"][data-area="{slug}"]')
        p.click('#trees')
        ready(p,slug,2015,2016)
        if slug!=list(CASES)[-1]:
            p.click('[data-year="1995"]')
            ready(p,slug,1995,1996)
    print('Four scene round trips passed')


def panels(p,cache,prior,out):
    """Read 512px closeups from the app for every flagged position and two profile checks."""
    receipt=json.loads((FROZEN/'receipts.json').read_bytes())
    notes=json.loads((FROZEN/'notes.json').read_bytes())
    result=[]
    for slug in CASES:
        area=receipt['areas'][slug]
        p.select_option('#place',slug)
        ready(p,slug,2015,2016)
        p.click('#near')
        extra=[CASES[slug][0]] if slug in ('charlotte_st','eastern_pkwy') else []
        ids=sorted([*notes[slug]['conflicts'],*extra],key=int)
        observations={r['tree_id']:r for r in json.loads((cache/slug/'2015.json').read_bytes())}
        project=Transformer.from_crs(4326,3857,always_xy=True)
        scale=2**26/(6378137*np.pi*2)
        x0,y0=area['origin']
        for year in (2014,2016,2024):
            p.select_option('#epoch',str(year))
            ready(p,slug,2015,year)
            ref=raster(cache,prior,slug,year,area)
            for k in ids:
                p.select_option('#record',k)
                raw=observations[k]
                u,v=project.transform(float(raw['longitude']),float(raw['latitude']))
                x,y=int(u*scale+2**25)-x0*256,int(2**25-v*scale)-y0*256
                expected=Image.new('RGB',(512,512),'#13272b')
                expected.paste(ref,(256-x,256-y))
                frame=readback(p,'#photo')
                check(expected.tobytes()==frame.tobytes(),'Wrong close-up '+k)
                rings=readback(p,'#pins')
                check(min(rings.getpixel((269,256)))>235,'Lost selection')
                name=f'{slug}-{k}-{year}.png'
                frame.save(out/name)
                result.append(dict(name=name,area=slug,tree_id=k,year=year,u=x,v=y,sha=digest((out/name).read_bytes()),
                                   source_rgb=digest(expected.tobytes()),truth_accepted=False))
        print(slug,len(ids),'positions, 3 layers checked',flush=True)
    check(len(result)==132,'Incomplete counterexample review')
    with (out/'panels.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)


def run(web,cache,prior,out,mode):
    check(not out.resolve().is_relative_to(ROOT),'Use a private folder')
    out.mkdir(exist_ok=True,parents=True)
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self,*_):
            pass
        def do_GET(self):
            if self.path.split('?')[0] not in ('/index.html','/Trees.html'):
                self.send_response(204)
                self.end_headers()
            else:
                super().do_GET()
    host=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=web))
    Thread(target=host.serve_forever,daemon=True).start()
    url='http://127.0.0.1:'+str(host.server_port)
    errors=[]
    with sync_playwright() as pw:
        flags=['--disable-gpu'] if mode!='controls' else ['--enable-unsafe-swiftshader','--use-angle=swiftshader']
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=flags)
        p=b.new_page(viewport=dict(width=1280,height=800))
        p.set_default_timeout(60000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
        p.on('request',lambda r:errors.append(r.url) if not r.url.startswith((url+'/','blob:'+url+'/')) else None)
        p.goto(url+'/Trees.html')
        p.wait_for_selector('#photo[data-ready]')
        if mode=='pixels':
            compare(p,cache,prior,out)
        elif mode=='panels':
            panels(p,cache,prior,out)
        else:
            controls(p,url,out)
        b.close()
    host.shutdown()
    check(not errors,str(errors))
    print('Zero unexpected requests, page errors or console errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('web','cache','prior','out'):
        cli.add_argument(key,type=Path)
    cli.add_argument('mode',choices=('pixels','controls','panels'))
    run(**vars(cli.parse_args()))

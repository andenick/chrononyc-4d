"""Read-only Chromium test of local private Native.html with no external requests."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import math

from PIL import Image
from playwright.sync_api import sync_playwright
from threading import Thread
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE=Path(__file__).resolve().parent
arg=argparse.ArgumentParser()
arg.add_argument('html',type=Path)
arg.add_argument('tiles',type=Path)
arg.add_argument('output',type=Path)
args=arg.parse_args()
out=args.output
if out.resolve().is_relative_to(HERE.parents[3]):
    raise ValueError('Do not export private screenshots to checkout')
out.mkdir(exist_ok=False)
blob=args.html.read_bytes()
report={'html':sha256(blob).hexdigest(),'checks':[],'errors':[],'sequence':[]}
print(report['html'],flush=True)
coords={'BX':('charlotte_st',(77261,98439),(-112,-112)),'BK':('eastern_pkwy',(77205,98595),(-128,-256))}
dcp={r['point']:(float(r['lon']),float(r['lat'])) for r in csv.DictReader((HERE/'residuals.csv').open())}
station=json.loads((HERE/'results.json').read_text())['station']
dcp['BKwall']=station['wall_north_end']
dcp['BKpost']=station['variants']['B_wall_east']['lon_lat']
dcp['BXcorner']=(-73.89300247274113,40.83565567577301)
dcp['BXseabury']=(-73.89215783213379,40.8336449281208)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
    p=b.new_page(viewport={'width':1440,'height':900})
    p.on('pageerror',lambda e:report['errors'].append(str(e)))
    class Local(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/Native.html':
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type","text/html")
            self.send_header("Content-Length",str(len(blob)))
            self.end_headers()
            self.wfile.write(blob)
    with ThreadingHTTPServer(('127.0.0.1',0),Local) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        p.goto('http://127.0.0.1:'+str(server.server_port)+'/Native.html#charlotte_st/1924/B2')
        server.shutdown()
    screen=p.locator('#screen')
    p.wait_for_selector('#screen[data-ready]')
    def status():
        for _ in range(200):
            label=p.locator('#status').inner_text()
            if 'Checking' not in label:return label
            p.wait_for_timeout(30)
        raise RuntimeError('screen timeout')
    for y in ['1951','2024','1996','1951','']:
        p.select_option('#other',y)
        label=status()
        report['sequence'].append([y,label,screen.get_attribute('data-ready')])
        print(y,label,flush=True)
    p.click('#scale')
    for k,(name,origin,offset) in coords.items():
        p.select_option('#area',name)
        for yr in [1924,1951]:
            p.click('[data-year="'+str(yr)+'"]')
            assert status()=='Actual pixels'
            for tag,(lon,lat) in dcp.items():
                if not tag.startswith(k): continue
                x=math.floor((lon+180)/360*2**26)
                y=math.floor((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**26)
                u=x-256*origin[0];v=y-256*origin[1]
                i=round((u-offset[0]-320)/544)
                j=round((v-offset[1]-320)/544)
                code=chr(65+i)+str(j+1)
                p.select_option('#page',code)
                assert status()=='Actual pixels'
                ray=[u-offset[0]-i*544,v-offset[1]-j*544]
                rect=screen.bounding_box()
                assert rect['width']==rect['height']==640
                p.mouse.move(rect['x']+ray[0]+0.5,rect['y']+ray[1]+0.5)
                note=p.locator('#sample').inner_text()
                file=args.tiles/str(yr)/f'{x//256}_{y//256}.tile'
                digest=sha256(file.read_bytes()).hexdigest()
                required=f'{yr} · mosaic {u}, {v} · tile {x//256}, {y//256} · local {x%256}, {y%256} · {digest[:12]}'
                rgba=screen.evaluate('(c,q)=>Array.from(c.getContext("2d").getImageData(q[0],q[1],1,1).data)',ray)
                ref=Image.open(file).convert('RGB').getpixel((x%256,y%256))
                delta=max(abs(a-b) for a,b in zip(rgba,ref))
                report['checks'].append(dict(point=tag,year=yr,cell=code,pixel=ray,mosaic=[u,v],match=required in note,delta=delta,observed=note))
                if tag in ('BXcorner','BXseabury','BKpost','BKwall','BX37','BK57','BK67'):
                    p.screenshot(path=out/f'{tag}{yr}.png')
    b.close()
(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(len(report['checks']),sum(v['match']for v in report['checks']),max(v['delta'] for v in report['checks']))

assert not report["errors"] and len(report["checks"])==48
assert all(v["match"] and v["delta"]==0 for v in report["checks"])
assert all(v[2] for v in report["sequence"])

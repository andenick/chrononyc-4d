"""Private native-screen check against original OTI tiles, with no HTTP requests."""
import threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,base64,csv,json,math
from pathlib import Path
import numpy as np
import cv2
from playwright.sync_api import sync_playwright
from pyproj import Transformer
from sections import root,names,digest

def native(args):
    out=args.out
    out.mkdir(exist_ok=True,parents=True)
    data=json.loads((args.tiles/'receipts.json').read_text())
    assert digest(args.tiles/'receipts.json')==digest(root.parents[1]/'second/tiles/receipts.json')
    tiles={(r['year'],r['x'],r['y']):r for r in data['tiles']}
    origins=json.loads((root.parents[1]/'fifth/atlas/summary.json').read_text())
    ref=Transformer.from_crs(32618,3857,always_xy=True)
    views=[]
    checks=[]
    errors=[]
    payload=args.app.read_bytes()
    assert digest(args.app)=="be3ae8c1e242b23118ff02f3e06dbfbf01618bee60022c6dd8d4d950f1db5cee"
    print('Pinned',digest(args.app),flush=True)
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/Native.html':
                self.send_response(204)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-type','text/html; charset=utf-8')
            self.send_header('Content-length',str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as engine:
        browser=engine.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
        for width,height,dpr in [(1440,990,1),(390,844,2)]:
            pg=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=dpr,
                is_mobile=dpr==2,has_touch=dpr==2)
            pg.on('pageerror',lambda err:errors.append(str(err)))
            pg.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
            pg.set_default_timeout(30000)
            for area,slug in names.items():
                origin=origins[slug]['origin_utm_m']
                first,top,last,bottom=data['areas'][slug]['xyz18_inclusive']
                w,h=256*(last+1-first),256*(bottom+1-top)
                # Derive centered 15% overlap from dimensions, without the application manifest.
                def offsets(a):
                    count=1+math.ceil((a-640)/544)
                    return [i*544-(640+(count-1)*544-a)//2 for i in range(count)]
                points=[]
                with (root/'stations.csv').open() as f:
                    for r in csv.DictReader(f):
                        if r['code'].startswith(area):
                            points.append((r['code'],float(r['x']),float(r['y'])))
                if area=='MN':
                    points.append(('KU3594',180.38,-191.13))
                if area=='MN':
                    pg.goto(f'http://127.0.0.1:{server.server_port}/Native.html')
                    preset='1924/B3'
                else:
                    pg.evaluate("location.hash='astoria_33_31/1951/B2'")
                    preset='1951/B2'
                screen=pg.locator('#screen')
                pg.wait_for_selector('#screen[data-ready="'+slug+'/'+preset+'"]')
                preset_crop=screen.evaluate("c=>c.toDataURL().split(',')[1]")
                print('Preset',width,slug,preset,flush=True)
                pg.locator('#scale').click()
                for year in [1924,1951]:
                    pg.locator(f'[data-year="{year}"]').click()
                    pg.wait_for_selector('#screen[data-ready]')
                    mat=np.zeros((h,w),np.uint8)
                    for tx in range(first,last+1):
                        for ty in range(top,bottom+1):
                            r=tiles[year,tx,ty]
                            src=args.tiles/r['path']
                            assert digest(src)==r['sha256']
                            xx,yy=(tx-first)*256,(ty-top)*256
                            mat[yy:yy+256,xx:xx+256]=cv2.imread(str(src),0)
                    for i,x in enumerate(offsets(w)):
                        for j,y in enumerate(offsets(h)):
                            key=chr(65+i)+str(j+1)
                            pg.locator('#page').select_option(key)
                            pg.wait_for_selector(f'#screen[data-ready="{slug}/{year}/{key}"]')
                            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
                            px=screen.evaluate('c=>c.toDataURL().split(",")[1]')
                            if f'{year}/{key}'==preset:
                                assert px==preset_crop
                            shown=cv2.imdecode(np.frombuffer(base64.b64decode(px),np.uint8),0)
                            sx,sy=max(0,x),max(0,y)
                            ex,ey=min(w,x+640),min(h,y+640)
                            delta=cv2.absdiff(shown[sy-y:ey-y,sx-x:ex-x],mat[sy:ey,sx:ex])
                            rect=screen.bounding_box()
                            assert abs(rect['width']*dpr-640)<.1 and abs(rect['height']*dpr-640)<.1
                            fn=f'{area}-{year}-{key}'
                            if dpr==1:
                                cv2.imwrite(str(out/(fn+'.png')),shown)
                            views.append(dict(width=width,cell=fn,pixels=int(delta.size),
                                mae=round(float(delta.mean()),5),maximum=int(delta.max())))
                            # Exercise pointer logic at source centers, including overlapping windows.
                            for code,a,b in points:
                                east,north=ref.transform(origin[0]+a,origin[1]+b)
                                half=math.pi*6378137
                                u=math.floor((1+east/half)*2**25)-256*first
                                v=math.floor((1-north/half)*2**25)-256*top
                                if not (x<=u<x+640 and y<=v<y+640):
                                    continue
                                tx,ty=first+u//256,top+v//256
                                keyhash=tiles[year,tx,ty]['sha256'][:12]
                                expected=f'{year} · mosaic {u}, {v} · tile {tx}, {ty} · local {u%256}, {v%256} · {keyhash}'
                                label=screen.evaluate('''(c,p)=>{let b=c.getBoundingClientRect();
                                    c.dispatchEvent(new PointerEvent("pointerdown",{
                                    clientX:b.left+(p[0]+.5)*b.width/640,clientY:b.top+(p[1]+.5)*b.height/640}));
                                    return document.querySelector("#sample").textContent}''',[u-x,v-y])
                                assert label.endswith(expected),(label,expected)
                                checks.append(dict(width=width,cell=fn,station=code,u=u,v=v,tile_x=tx,tile_y=ty,
                                    tile_u=u%256,tile_v=v%256,digest_prefix=keyhash,
                                    flagged='EXCLUDE' in label))
                            if key=='B2':
                                pg.screenshot(path=str(out/f'{width}-{fn}.png'))
            pg.close()
        browser.close()
    server.shutdown()
    server.server_close()
    print('Errors',errors,'views',len(views),'pointers',len(checks))
    assert not errors and len(views)==84 and len(checks)==240
    assert all(r['maximum']==0 for r in views)
    for key,rs in [('windows',views),('pixels',checks)]:
        with (out/(key+'.csv')).open('w') as f:
            writer=csv.DictWriter(f,fieldnames=list(rs[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rs)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['tiles','app','out']:
        p.add_argument(arg,type=Path)
    native(p.parse_args())

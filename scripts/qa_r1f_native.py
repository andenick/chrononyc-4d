"""Read back the private viewer and compare every window with independent decodes."""
import argparse
import base64
import csv
import io
import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import shutil
from urllib.parse import urlsplit

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from r1f_native import LABELS, SHEETS, SIZE, STEP, digest, check, OUT


def serve(web):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path=urlsplit(self.path).path
            if path not in ('/Native.html','/index.html','/bad.html'):
                self.send_response(204)
                self.end_headers()
                return
            body=(web/('Native.html' if path=='/bad.html' else path[1:])).read_bytes()
            if path=='/bad.html':
                needle=json.loads((OUT/'receipts.json').read_bytes())['tiles'][0]['sha256'].encode()
                body=body.replace(needle,b'0'*64)
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self,*_):
            pass
    host=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    Thread(target=host.serve_forever,daemon=True).start()
    return host


def assemble(slug,area,year,tiles,archives,receipt):
    if year==1947:
        info=area['topo']
        x,y=info['origin']
        w,h=info['size']
        src=archives/info['sheet']
        check(digest(src.read_bytes())==SHEETS[src.name][1],'Changed USGS')
        with Image.open(src) as f:
            rgb=f.crop((x,y,x+w,y+h)).convert('RGB')
        check(digest(rgb.tobytes())==info['rgb'],'Sheet RGB')
        return rgb
    x,y,r,b=receipt['areas'][slug]['xyz18_inclusive']
    check(area['origin']==[x,y] and area['size']==[(r-x+1)*256,(b-y+1)*256],'Tile bounds')
    result=Image.new('RGB',tuple(area['size']))
    count=0
    for row in receipt['tiles']:
        u,v=row['x'],row['y']
        if row['year']==year and x<=u<=r and y<=v<=b:
            raw=(tiles/row['path']).read_bytes()
            check(digest(raw)==row['sha256'],'Changed OTI')
            with Image.open(io.BytesIO(raw)) as image:
                result.paste(image.convert('RGB'),((u-x)*256,(v-y)*256))
            count+=1
    check(count==(r-x+1)*(b-y+1),'Coverage')
    return result


def decoded(page):
    raw=base64.b64decode(page.eval_on_selector('#screen','e=>e.toDataURL().split(",")[1]'))
    image=Image.open(io.BytesIO(raw)).convert('RGB')
    return raw,np.asarray(image)


def windows(page,manifest,tiles,archives,out):
    receipt=json.loads((OUT/'receipts.json').read_bytes())
    log=[]
    for slug,area in manifest['areas'].items():
        page.select_option('#area',slug)
        for year in (1924,1951,1996,2024,1947):
            g=area['topo'] if year==1947 else area
            page.click(f'[data-year="{year}"]')
            page.wait_for_selector(f'#screen[data-ready^="{slug}/{year}/"]')
            check(page.is_disabled('#other')==(year==1947),'Sheet isolation')
            page.screenshot(path=out/f'ui-{slug}-{year}.png')
            original=assemble(slug,area,year,tiles,archives,receipt)
            pixels=np.asarray(original)
            covered=np.zeros(pixels.shape[:2],dtype='uint8')
            neighbors={}
            for j,y in enumerate(g['rows']):
                for i,x in enumerate(g['columns']):
                    cell=chr(65+i)+str(j+1)
                    page.select_option('#page',cell)
                    page.wait_for_selector(f'#screen[data-ready="{slug}/{year}/{cell}"]')
                    raw,actual=decoded(page)
                    name=f'{slug}-{year}-{cell}.png'
                    (out/name).write_bytes(raw)
                    expected=Image.new("RGB",(SIZE,SIZE),"#13272b")
                    expected.paste(original,(-x,-y))
                    delta=np.abs(actual.astype('int16')-np.asarray(expected))
                    covered[max(y,0):y+SIZE,max(x,0):x+SIZE]+=1
                    if i:
                        check(x-g['columns'][i-1]==STEP and np.array_equal(actual[:,:SIZE-STEP],neighbors[i-1,j][:,STEP:]),name+' x')
                    if j:
                        check(y-g['rows'][j-1]==STEP and np.array_equal(actual[:SIZE-STEP],neighbors[i,j-1][STEP:]),name+' y')
                    neighbors[i,j]=actual
                    log.append(dict(name=name,x=x,y=y,width=original.width,height=original.height,
                                    overlaps=int(i>0)+int(j>0),max_error=int(delta.max()),
                                    mean_error=round(float(delta.mean()),7),pixels_changed=int((delta>0).any(-1).sum()),
                                    source_rgb=digest(expected.tobytes()),render_rgb=digest(actual.tobytes()),png=digest(raw)))
            check(covered.min()==1 and covered.max()<=4,'Unseen pixels or duplicate windows')
            print(slug,year,len(neighbors),max(r['max_error'] for r in log),max(r['mean_error'] for r in log),flush=True)
            with (out/'windows.csv').open('w') as f:
                writer=csv.DictWriter(f,fieldnames=list(log[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(log)
    check(len(log)==257,'Views')
    check(all(r['max_error']==0 and r['source_rgb']==r['render_rgb'] for r in log),'Inspect decoder differences')


def controls(page,url,out):
    def ready():
        page.wait_for_selector('#screen[data-ready]')
        return page.get_attribute('#screen','data-ready')

    def setyear(year):
        page.click(f'[data-year="{year}"]')
        check('/'+str(year)+'/' in ready(),'Layer drift')

    def inspect(x,y):
        page.eval_on_selector('#screen','''(e,[i,j])=>{
            const r=e.getBoundingClientRect();
            e.dispatchEvent(new PointerEvent("pointerdown",{clientX:r.left+(i+.5)*r.width/640,clientY:r.top+(j+.5)*r.height/640}));
        }''',[x,y])
        return page.inner_text('#sample')

    check(ready()=='astoria_33_31/1924/B2','Initial hash')
    for width,height in ((390,844),(320,700),(844,390),(1280,720)):
        page.set_viewport_size(dict(width=width,height=height))
        for slug in LABELS:
            page.select_option('#area',slug)
            ready()
            page.evaluate('scrollTo(0,0)')
            check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Overflow')
            box=page.locator('#screen').bounding_box()
            check(box['width']>=min(width,height-190)-4 and abs(box['width']-box['height'])<1,'Collapsed window')
            page.screenshot(path=out/f'layout-{width}-{slug}.png',full_page=True)
        page.click('#scale')
        check(page.locator('#screen').bounding_box()['width']==SIZE,'1:1')
        page.click('#scale')
    print('20 layouts and actual size verified',flush=True)
    page.select_option('#area','union_square')
    page.select_option('#page','B1')
    check(ready()=='union_square/1924/B1','Jump')
    # Top margin at A1 to C1. The scan starts in the second row at y offset 304.
    check('Outside' in inspect(50,0),'Margin')
    page.select_option('#page','B2')
    ready()
    for y in (481,482,504,505):
        check(('EXCLUDE' in inspect(300,y-304))==(482<=y<505),'Band '+str(y))
    page.select_option('#page','B1')
    ready()
    page.click('#next')
    check(ready().endswith('C1'),'Forward')
    page.click('#prev')
    check(ready().endswith('B1'),'Back')
    page.locator('#overview').click(position={'x':5,'y':5})
    check(ready().endswith('A1'),'Overview')
    page.select_option('#page','B2')
    ready()
    left=decoded(page)[1]
    for year in (1951,1996,2024,1951):
        page.select_option('#other',str(year))
        ready()
        check('1924' in inspect(316,110) and str(year) in inspect(324,110),'Side attribution')
    page.locator('#split').fill('277')
    mixed=decoded(page)[1]
    page.screenshot(path=out/'swipe.png')
    setyear(1951)
    right=decoded(page)[1]
    check(np.array_equal(mixed[:,:277],left[:,:277]) and np.array_equal(mixed[:,277:],right[:,277:]),'Split pixels')
    setyear(1947)
    check(page.is_disabled('#other') and 'Sheet pixel' in inspect(310,310),'Sheet sample')
    setyear(1951)
    check(ready().endswith('B2'),'Lost grid')
    page.evaluate('''()=>{for(const y of [1924,1996,2024,1951])document.querySelector('[data-year="'+y+'"]').click()}''')
    ready()
    page.wait_for_timeout(300)
    check(np.array_equal(decoded(page)[1],right),'Stale layer')
    print('Crop, bands, paging, multiyear swipe, map isolation and race passed',flush=True)
    first=json.loads((OUT/'receipts.json').read_bytes())['tiles'][0]
    for slug,a in json.loads((OUT/'receipts.json').read_bytes())['areas'].items():
        x,y,r,b=a['xyz18_inclusive']
        if slug in LABELS and x<=first['x']<=r and y<=first['y']<=b:
            break
    page.goto(url+'/bad.html#'+slug+'/'+str(first['year']))
    page.wait_for_function('document.getElementById("status").textContent.includes("damaged")')
    check(not page.get_attribute('#screen','data-ready'),'Corrupt layer shown')
    page.screenshot(path=out/'bad.png')
    print('Corrupt tile rejected',flush=True)
    for slug,year in zip(LABELS,(1951,1947,1996,1924,2024)):
        page.goto(url+f'/Native.html?paired=1#{slug}/{year}')
        page.wait_for_selector(f'#screen[data-ready^="{slug}/{year}/"]')
        check(ready().startswith(f'{slug}/{year}/'),'Hash')
        page.click('#return')
        page.wait_for_selector('canvas[data-state="ready"]')
        check(page.get_attribute(f'[data-year="{year}"]','aria-pressed')=='true','Scene year')
        page.screenshot(path=out/f'paired-{slug}.png')
        page.click('#native')
        check(ready().startswith(f'{slug}/{year}/'),'Return')
        print('Paired',slug,year,flush=True)


def run(web,source,tiles,archives,out,mode):
    out.mkdir(parents=True,exist_ok=True)
    server=serve(web)
    url='http://127.0.0.1:'+str(server.server_port)
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which("chromium"),args=['--no-sandbox','--enable-unsafe-swiftshader'])
        page=browser.new_page()
        page.set_default_timeout(45000)
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
        page.on('request',lambda r:errors.append(r.url) if not r.url.startswith((url+'/','blob:'+url+'/')) else None)
        page.goto(url+'/Native.html#astoria_33_31/1924/B2')
        page.wait_for_selector('#screen[data-ready]')
        if mode=='pixels':
            windows(page,json.loads(source.read_bytes()),tiles,archives,out)
        else:
            controls(page,url,out)
        browser.close()
    server.shutdown()
    check(not errors,str(errors))
    print('No outside requests, console or page errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('web','source','tiles','archives','out'):
        cli.add_argument(arg,type=Path)
    cli.add_argument('mode',choices=('pixels','controls'))
    run(**vars(cli.parse_args()))

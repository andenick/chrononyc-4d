"""Check the private, offline reader, including the bytes shown by each control."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import argparse
import json
import shutil
from playwright.sync_api import sync_playwright
from r1h_light import DESIGN,ROOT,digest,require

READ="""async key=>{
 const img=document.getElementById(key);
 await img.decode();
 const bytes=Uint8Array.from(atob(img.src.split(',')[1]),x=>x.charCodeAt(0)).buffer;
 return [img.naturalWidth,img.naturalHeight,Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('')];
}"""


def test(reader,frames,out):
    require(not out.resolve().is_relative_to(ROOT),'Private output only')
    out.mkdir(exist_ok=True,parents=True)
    errors=[]
    seen=0
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        p=b.new_page()
        class Host(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path!='/Compare.html':
                    return self.send_error(404)
                self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(reader.stat().st_size))
                self.end_headers()
                with reader.open('rb') as f:
                    shutil.copyfileobj(f,self.wfile)
        server=ThreadingHTTPServer(('127.0.0.1',0),Host)
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/Compare.html'
        p.set_default_timeout(90000)
        p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:100]) if r.url!=url else None)
        p.goto(url)
        for width,height in [(320,568),(390,844),(1280,800)]:
            p.set_viewport_size(dict(width=width,height=height))
            for slug in json.loads((DESIGN/'design.json').read_bytes())['areas']:
                p.click('button[value="'+slug+'"]')
                rows=json.loads((frames/slug/'frames.json').read_bytes())
                by={(r['role'],str(r['photo'])):r['sha256'] for r in rows}
                detail,=[r['sha256'] for r in rows if r['role']=='detail' and r['hour']==17 and r['iso']=='2026-07-15']
                require(p.evaluate(READ,'detail')==[900,560,detail],'Stale detail')
                for year in ('1924','1951','1996','2024'):
                    p.click('button[value="'+year+'"]')
                    for key,role in [('base','photo'),('top','overlay')]:
                        require(p.evaluate(READ,key)==[900,560,by[role,year]],'Image mismatch')
                        seen+=1
                    if ('baseline',year) in by:
                        p.click('#old')
                        require(p.evaluate(READ,'top')==[900,560,by['baseline',year]],'Baseline')
                        p.click('#old')
                        seen+=1
                    require(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),'Overflow')
                for k,x in [('only',100),('model',0),('split',50)]:
                    p.click('#'+k)
                    require(int(p.input_value('#wipe'))==x,'Wrong wipe')
                p.locator('#wipe').press('ArrowLeft')
                require('49%' in p.locator('#top').get_attribute('style'),'Keyboard')
                p.screenshot(path=out/f'{slug}-{width}.jpg',quality=92,full_page=True)
        b.close()
        server.shutdown()
    require(not errors,str(errors))
    print('Matched',seen,'index layers, 12 details and 12 keyboard wipes, zero errors or remote requests.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('reader','frames','out'):
        cli.add_argument(key,type=Path)
    test(**vars(cli.parse_args()))

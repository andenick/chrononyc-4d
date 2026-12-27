"""Exercise every private camera pair and verify both sides of the wipe."""
import argparse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import shutil
from threading import Thread

from playwright.sync_api import sync_playwright


def run(app,out):
    class Local(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/':
                self.send_response(204)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.end_headers()
            self.wfile.write(app.read_bytes())

    host=ThreadingHTTPServer(('127.0.0.1',0),Local)
    url='http://127.0.0.1:'+str(host.server_port)+'/'
    Thread(target=host.serve_forever,daemon=True).start()
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        for width,height in ((1440,900),(390,844)):
            p=browser.new_page(viewport=dict(width=width,height=height))
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
            p.on('request',lambda r:errors.append(r.url) if not r.url.startswith(url) else None)
            p.goto(url)
            assert p.locator('option').count()==36
            for i in range(36):
                p.select_option('#shot',str(i))
                assert p.inner_text('#counter')==f'{i+1} of 36'
                assert p.evaluate('''async()=>{
                    const imgs=[...document.images];
                    await Promise.all(imgs.map(img=>img.decode()));
                    return imgs.every(img=>img.naturalWidth>700 && img.naturalHeight>700)
                    && imgs[0].naturalWidth===imgs[1].naturalWidth
                    && document.documentElement.scrollWidth<=innerWidth
                    && imgs[0].getBoundingClientRect().width>300;
                }''')
                if width==1440:
                    p.locator('figure').screenshot(path=out/f'pair-{i:02}.png')
                if i in (0,8,20,28):
                    for index in [1,2,3,0]:
                        p.locator('nav button').nth(index).click()
                        assert p.is_visible('.bar')==(index==0)
                        p.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
                        if index in (0,3):
                            p.screenshot(path=out/f'{width}-{i}-{index}.png',full_page=True)
                    p.fill('#percent','23')
                    assert p.eval_on_selector('#line','e=>e.style.left')=='23%'
                    p.fill('#percent','50')
            p.click('#next')
            assert p.input_value('#shot')=='0'
            p.click('#prev')
            assert p.input_value('#shot')=='35'
            print(width,'36/36 pairs, modes, wrap and divider passed',flush=True)
            p.close()
        browser.close()
    host.shutdown()
    assert not errors,errors
    print('No external requests, browser or console errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('app',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))

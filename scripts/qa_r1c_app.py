"""Serve just the self-contained app locally, block external resources and test date gates."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
from threading import Thread

from playwright.sync_api import sync_playwright
from qa_r1b_portable import app


def bank(page, width, out):
    page.select_option('#layer','outline')
    page.fill('#find','1017788')
    page.select_option('#choices',index=1)
    assert '1955 extension' in page.inner_text('#record')
    for year in [1924,1951,1955,1956,1996]:
        page.fill('#study-date',str(year)+'-07-01')
        page.dispatch_event('#study-date','change')
        assert ('Outside current' in page.inner_text('#record')) == (year<=1955)
        assert ('Savings Bank omitted' in page.inner_text('#notice')) == (year<=1955)
        if year in (1951,1996):
            page.click(f'[data-year="{year}"]')
            if page.locator('canvas').first.get_attribute('data-state'):
                page.wait_for_selector('canvas[data-state="ready"]')
            page.locator('#record').evaluate("e=>e.scrollIntoView({block:'end'})")
            page.screenshot(path=out/f'bank-{width}-{year}.png')
            if width==390:
                assert page.evaluate("""()=>[...document.querySelectorAll('#dates button')].every(b=>{
                  const r=b.getBoundingClientRect();return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===b
                })""")
    page.click('[data-year="1951"]')
    if page.locator('canvas').first.get_attribute('data-state'):
        page.wait_for_selector('canvas[data-state="ready"]')
    page.click('#match-year')
    page.locator('#record').evaluate("e=>e.scrollIntoView({block:'end'})")
    page.focus('#find')
    visited=set()
    for _ in range(11):
        page.keyboard.press('Shift+Tab')
        page.evaluate('async()=>{for(let i=0;i<3;i++) await new Promise(requestAnimationFrame)}')
        key, visible=page.evaluate("""()=>{
           const control=document.activeElement, r=control.getBoundingClientRect();
           return [control.id,document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===control];
        }""")
        if key=='study-date':
            assert visible, 'Sticky date strip covers date input'
            visited.add(key)
            page.screenshot(path=out/f'keyboard-{width}.png')
    assert 'study-date' in visited
    page.select_option('#layer','photo')
    page.click('[data-year="1947"]')
    if page.locator('canvas').first.get_attribute('data-state'):
        page.wait_for_selector('canvas[data-state="ready"]')
    assert page.inner_text('#layer option:checked')=='Map only'
    page.click('[data-year="1924"]')
    if page.locator('canvas').first.get_attribute('data-state'):
        page.wait_for_selector('canvas[data-state="ready"]')
    assert page.inner_text('#layer option:checked')=='Aerial only'
    page.select_option('#layer','outline')
    page.click('#latest')
    page.fill('#find','')


def run(file, out):
    buf=file.read_bytes()
    out.mkdir(parents=True, exist_ok=True)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/':
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-type','text/html;charset=utf-8')
            self.send_header('Content-Length',str(len(buf)))
            self.send_header('Content-Security-Policy',"default-src 'none';script-src 'unsafe-inline';style-src 'unsafe-inline';connect-src data: blob:;img-src data: blob:")
            self.end_headers()
            self.wfile.write(buf)

    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
            for w,h in [(390,844),(1440,900)]:
                p=browser.new_page(viewport=dict(width=w,height=h),is_mobile=w==390,has_touch=w==390)
                p.set_default_timeout(45000)
                errors=[]
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda c:errors.append(c.text) if c.type=='error' else None)
                p.route('**/*',lambda r:r.continue_() if r.request.url.split('#')[0]==url else r.abort())
                p.goto(url)
                p.wait_for_selector('canvas[data-area]')
                bank(p,w,out)
                print(w,'5 bank date checks',flush=True)
                app(p,w)
                assert not errors,errors
                print(w,'all areas, 0 browser errors',flush=True)
                p.close()
            browser.close()
        server.shutdown()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    run(args.file,args.out)

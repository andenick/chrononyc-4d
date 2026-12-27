"""Verify the private 1904/1912 Union Square source pair and fail closed on bad plate."""
from qa_r1j_link import Host,ThreadingHTTPServer,Thread,partial,digest,sync_playwright,shutil,Path,json
import base64,sys

def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    single=root.is_file()
    report={'errors':errors,'html':digest((root if single else root/'index.html').read_bytes())}
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root.parent if single else root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport=dict(width=1200,height=960))
        p.set_default_timeout(60000)
        p.on('console',lambda e:errors.append(e.text[:300]) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith((url,'data:','blob:')) else None)
        def snap(name):
            p.screenshot(path=out/(name+'.jpg'),quality=95)
        def extract(i):
            return base64.b64decode(p.locator('#frontage canvas').nth(i).evaluate("c=>c.toDataURL().split(',')[1]"))
        def opened():
            p.click('#u-frontage')
            p.wait_for_selector('#frontage[data-state=ready]')
            assert p.evaluate("document.querySelector('#frontage').contains(document.activeElement)")
            assert p.eval_on_selector('#frontage','e=>e.scrollWidth<=e.clientWidth')
        try:
            p.goto(url+(root.name+'#union_square' if single else '?review=union_square&reader=1'))
            p.wait_for_selector('#review-scene[data-state=ready]' if single else '#m-map[data-state=ready]')
            p.click('#open-unresolved')
            p.wait_for_selector('#unresolved[data-state=ready]')
            p.select_option('#u-site',index=2)
            assert '1016077' in p.inner_text('#u-label')
            p.click('[data-trace="held"]')
            snap('context')
            if not single:
                mask='**/Bromley-n119.jpg'
                p.route(mask,lambda r:r.fulfill(body=b'bad',content_type='image/jpeg'))
                p.click('#u-frontage')
                p.wait_for_selector('#frontage[data-state=error]')
                assert p.locator('#frontage canvas:visible').count()==0
                snap('withheld')
                p.keyboard.press('Escape')
                p.unroute(mask)
            opened()
            snap('pair')
            for i,name in enumerate(['home','atlas']):
                (out/(name+'.png')).write_bytes(extract(i))
            p.keyboard.press('Escape')
            assert p.evaluate("document.activeElement.id==='u-frontage'")
            assert p.get_attribute('#unresolved','data-trace')=='held'
            p.click('#u-next')
            assert not p.is_visible('#u-frontage')
            p.click('#u-prev')
            for width in (320,390):
                p.set_viewport_size(dict(width=width,height=760))
                opened()
                snap(str(width)+'-photo')
                p.eval_on_selector('#frontage footer','e=>e.scrollIntoView({block:"end"})')
                snap(str(width)+'-atlas')
                assert p.eval_on_selector('#frontage footer','e=>e.getBoundingClientRect().bottom<=innerHeight')
                for i,name in enumerate(['home','atlas']):assert extract(i)==(out/(name+'.png')).read_bytes()
                p.click('#frontage button')
            assert not errors,errors
            report['passed']=True
        finally:
            report.update(browser=b.version,files={f.name:digest(f.read_bytes()) for f in out.glob('*') if f.suffix in ('.png','.jpg')})
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            server.shutdown()

if __name__=='__main__':run(*map(Path,sys.argv[1:]))

"""Exercise both entry points and the return from the local 3D study."""
from qa_r1aa import (Host, ThreadingHTTPServer, partial, sync_playwright, Thread,
                      shutil, STABLE, Path, json, digest)
import sys

root,out = map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
errors=[]
report=dict(errors=errors,index=digest((root/'index.html').read_bytes()),study=digest((root/'roof.html').read_bytes()))
with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                         args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    p=b.new_page(viewport=dict(width=1160,height=760))
    p.set_default_timeout(90000)
    p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    p.on('pageerror',lambda r:errors.append(str(r)))
    p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((base,'data:','blob:')) else None)
    try:
        p.goto(base+'?pilot=charlotte_st&audit=1')
        p.wait_for_function(STABLE)
        p.mouse.click(565,469)
        p.wait_for_selector('#inspector-body a[href="./roof.html"]')
        report['record']=p.inner_text('#inspector-body')
        assert '2010278' in report['record'] and 'historical roof remains unresolved' in report['record']
        link=p.locator('#inspector-body a[href="./roof.html"]')
        link.focus()
        p.screenshot(path=out/'inspector.jpg',quality=94)
        p.keyboard.press('Enter')
        p.wait_for_selector('body[data-ready="3d"]')
        assert p.url==base+'roof.html'
        p.screenshot(path=out/'opened.jpg',quality=94)
        p.click('#home')
        p.wait_for_selector('#aerial-status[data-state="ready"]')
        assert p.url==base+'?pilot=charlotte_st'
        p.click('#mesh-panel summary')
        p.wait_for_function("()=>/· [1-9][0-9]* drawn/.test(document.querySelector('#mesh-counts').textContent)")
        other=p.locator('#mesh-panel a[href="./roof.html"]')
        other.focus()
        p.screenshot(path=out/'coverage.jpg',quality=94)
        p.keyboard.press('Enter')
        p.wait_for_selector('body[data-ready="3d"]')
        assert not errors
        report['passed']=True
    finally:
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        b.close()

"""Exercise the standalone bytes on loopback without sibling assets or external requests."""
from pathlib import Path
import json, sys, shutil
from qa_r1j_link import Thread, Host, ThreadingHTTPServer, ready, digest, sync_playwright

STUDIES={
    "charlotte_st":[("1985-11-21",False),("1996-07-01",True)],
    "eastern_pkwy":[("1892-10-20",False),("1892-10-21",True),("1898-01-01",False),("1901-12-31",True)],
    "union_square":[("1931-07-01",False),("1936-07-01",False),("2026-01-01",False)],
    "astoria_33_31":[("1924-07-01",False),("1925-01-01",True)]
}


def run(file,out,extra=None):
    out.mkdir(parents=True,exist_ok=True)
    source=file.read_bytes()
    errors=[]
    shots={}
    class Page(Host):
        def do_GET(self):
            if self.path!='/Explore.html':
                errors.append(self.path[:90])
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(source)))
            self.end_headers()
            self.wfile.write(source)
    with ThreadingHTTPServer(('127.0.0.1',0),Page) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/Explore.html'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        for slug,steps in STUDIES.items():
            p=b.new_page(viewport=dict(width=1380,height=1060))
            p.set_default_timeout(90000)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
            p.route('**/*',lambda route: route.continue_() if route.request.url.split('#')[0]==url else route.abort())
            p.on('request',lambda r:errors.append(r.url[:90]) if r.url.split('#')[0]!=url and not r.url.startswith(('data:','blob:')) else None)
            p.goto(url+'#'+slug)
            ready(p)
            p.click('#open-pair')
            ready(p)
            p.click('[data-year="1924"]')
            ready(p)
            for day,expected in steps+[("2026-12-26",True)]:
                p.select_option('#moment',day)
                ready(p)
                frame=json.loads(p.get_attribute('#locator','data-frame'))
                assert frame['included']==expected and frame['year']==1924 and frame['date']==day,frame
                assert frame['photo'] and not frame['missing'] and frame['selected']==p.input_value('#choices')
                assert (p.get_attribute('#review-scene','data-selection')=='visible')==expected
                assert 0<int(p.get_attribute('#review-scene','data-draws'))<250
                p.evaluate('document.querySelector(".review aside").scrollTop=0')
                file=out/(slug+'-'+day+'.jpg')
                p.screenshot(path=file,quality=92)
                shots[file.name]=dict(sha256=digest(file.read_bytes()),frame=frame)
                assert not errors,errors
            if extra:extra(p,slug,out,shots)
            p.close()
            print(slug,len(steps)+1,flush=True)
        (out/'report.json').write_text(json.dumps(dict(browser=b.version,errors=errors,html=digest(source),frames=shots),indent=2)+'\n')
        b.close()
        server.shutdown()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

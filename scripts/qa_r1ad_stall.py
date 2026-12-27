"""Hold the first real HTTP transfer through retry. No browser clock manipulation."""
from qa_r1aa import (Path, ThreadingHTTPServer, partial, Host, sync_playwright,
                      Thread, shutil, digest, json, STABLE)
from threading import Event
import sys
import time


def run(root, out, mode):
    out.mkdir(parents=True, exist_ok=True)
    uid = 'bldg_bx_b2966_2010278'
    gate = Event()
    events = {}
    log = dict(mode=mode, index=digest((root/'index.html').read_bytes()), events=events,
               attempts=[], page=[], errors=[], outside=[])

    class Slow(Host):
        def do_GET(self):
            if self.path.endswith('/'+uid+'.glb'):
                log['attempts'].append(time.monotonic())
                if len(log['attempts']) == 1:
                    if mode != 'headers':
                        data = Path(self.translate_path(self.path)).read_bytes()
                        self.send_response(200)
                        self.send_header('Content-Length', str(len(data)))
                        self.end_headers()
                        self.wfile.write(data[:18])
                        self.wfile.flush()
                    gate.wait(160)
                    return
            super().do_GET()

    with ThreadingHTTPServer(('127.0.0.1',0),partial(Slow,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport=dict(width=1160,height=760))
        p.set_default_timeout(90000)
        p.on('console',lambda r:log['errors'].append(r.text) if r.type=='error' else None)
        p.on('pageerror',lambda r:log['page'].append(str(r)))
        p.on('request',lambda r:log['outside'].append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)

        def shot(name):
            entry=p.eval_on_selector('#viewport-canvas','e=>({...e.dataset})')
            c=json.loads(entry['coverage'])
            file=out/(name+'.jpg')
            p.screenshot(path=file,quality=94)
            events[name]=dict(idle=entry['idle'],failed=c['failed'],drawn=c['drawn'],sha256=digest(file.read_bytes()),
                              retry=p.is_visible('#retry-mesh'),alert=p.inner_text('#mesh-message'),
                              seconds=time.monotonic()-log['attempts'][0])
            print(mode,name,events[name]['seconds'],entry['idle'],c['failed'],flush=True)
            return events[name]
        try:
            p.goto(url+'?pilot=charlotte_st&audit=1')
            p.wait_for_selector('#aerial-status[data-state="ready"]')
            for _ in range(300):
                if log['attempts']:break
                p.wait_for_timeout(100)
            assert log['attempts']
            if mode=='before':
                p.wait_for_timeout(22000)
                d=shot('pending')
                assert d['idle']=='no' and not d['retry'] and not d['failed']
            else:
                p.wait_for_selector('#retry-mesh')
                d=shot('timeout')
                assert d['idle']=='no' and d['failed']==[uid] and d['retry'] and d['alert']
                assert len(log['attempts'])==1 and 18<d['seconds']<65
                p.focus('#retry-mesh')
                p.keyboard.press('Enter')
                p.wait_for_function(STABLE)
                d=shot('restored')
                assert d['idle']=='yes' and not d['retry'] and not d['alert'] and uid in d['drawn']
                assert len(log['attempts'])==2
            assert not log['page'] and not log['outside']
        finally:
            gate.set()
            b.close()
            (out/'report.json').write_text(json.dumps(log,indent=2)+'\n')


if __name__=='__main__':
    for mode in sys.argv[3:]:
        run(Path(sys.argv[1]),Path(sys.argv[2])/mode,mode)

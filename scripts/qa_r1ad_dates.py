"""Exercise both record filters over one image, keyboard only, with stable cameras."""
from qa_r1ac_areas import (Path, json, Host, ThreadingHTTPServer, Thread, partial, CASES,
                           ready, change, sync_playwright, shutil, hashlib, sys)


def run(root, dest, widths):
    standalone=root.is_file()
    dest.mkdir(parents=True, exist_ok=True)
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    report=dict(index=digest(root if standalone else root/'index.html'),errors=[],items={})
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root.parent if standalone else root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                             args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            for width in widths:
                for slug,(uid,_) in CASES.items():
                    p=b.new_page(viewport=dict(width=width,height=640 if width==320 else 844),reduced_motion='reduce')
                    p.set_default_timeout(60000)
                    errors=report['errors']
                    p.on('console',lambda r:errors.append(r.text) if r.type=='error' else None)
                    p.on('pageerror',lambda r:errors.append(str(r)))
                    p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
                    p.goto(url+(root.name+'#' if standalone else '?review=')+slug)
                    ready(p)
                    p.focus('#then')
                    camera=None
                    for key,year in [('then',1924),('now',2026),('then',1924)]:
                        if camera:
                            p.keyboard.press('Tab' if key=='now' else 'Shift+Tab')
                        assert p.evaluate("document.activeElement.id")==key
                        p.keyboard.press('Enter')
                        ready(p)
                        d=p.eval_on_selector('#review-scene','e=>({...e.dataset})')
                        geometry=p.evaluate("""()=>{
                          const rect=id=>document.querySelector(id).getBoundingClientRect();
                          const box=rect('#'+document.activeElement.id);
                          return {width:document.documentElement.scrollWidth,caption:rect('.caption'),canvas:rect('#review-scene'),
                          button:box,reachable:document.elementFromPoint(box.x+box.width/2,box.y+box.height/2)===document.activeElement};
                        }""")
                        note=p.inner_text('#clock-note')
                        cap=p.inner_text('.caption')
                        file=dest/f'{slug}-{width}-{year}.jpg'
                        e=dict(state=d,geometry=geometry,note=note,caption=cap)
                        if key=='now' or camera is None:
                            p.screenshot(path=file,quality=94)
                            report['items'][file.name]=dict(**e,sha256=digest(file))
                        print(slug,width,key,note,geometry['reachable'],flush=True)
                        assert not errors and d['selectedId']==uid and d['displayedYear']=='1924'
                        assert d['selection']==('visible' if year==2026 and slug in ('charlotte_st','astoria_33_31') else 'withheld')
                        assert p.input_value('#study-date')==f'{year}-07-01'
                        assert p.get_attribute('#'+key,'aria-pressed')=='true'
                        assert ('102 yr later' in cap)==(key=='now')
                        assert ('Withheld' in note)==(d['selection']=='withheld')
                        assert geometry['width']==width and geometry['reachable']
                        assert camera is None or d['camera']==camera
                        camera=d['camera']
                    p.click('[data-year="1947"]')
                    ready(p)
                    assert not p.is_visible('#clock')
                    p.click('[data-year="2024"]')
                    ready(p)
                    change(p,'1924-07-01')
                    ready(p)
                    assert '100 yr earlier' in p.inner_text('.caption')
                    p.close()
        finally:
            (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),list(map(int,sys.argv[3:])))

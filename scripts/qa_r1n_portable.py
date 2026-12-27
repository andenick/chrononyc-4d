"""Cross-package mobile navigation and camera check on the private builds."""
from argparse import ArgumentParser
from pathlib import Path
import json
from qa_r1j_link import Host, partial, ThreadingHTTPServer, Thread, shutil, sync_playwright, digest, require, ready
from r1n_windows import DESIGN


def verify(browser,base,name,out):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=base))
    Thread(target=server.serve_forever,daemon=True).start()
    p=browser.new_page(viewport={'width':390,'height':844},has_touch=True)
    p.set_default_timeout(40000)
    errors=[]
    p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:errors.append(r.url[:45]) if not r.url.startswith(('http://127.0.0.1:','data:','blob:')) else None)
    url=f'http://127.0.0.1:{server.server_port}/'
    frames={}
    def screen(tag):
        p.evaluate('()=>new Promise(d=>requestAnimationFrame(()=>requestAnimationFrame(()=>d(1))))')
        raw=p.screenshot(type='jpeg',quality=85,path=out/f'{name}-{tag}.jpg')
        frames[tag]=digest(raw)
    try:
        for i,(area,subjects) in enumerate(DESIGN['targets'].items()):
            if i==0:
                p.goto(url+('Explore.html?changes=1#' if name=='standalone' else '?changes=1&review=')+area)
            else:
                link=p.locator('#n-area option').evaluate_all('(xs,k)=>xs.find(o=>o.value.includes(k)).value',area)
                p.select_option('#n-area',link)
                p.wait_for_url(link)
            p.wait_for_selector('#changes[data-state=ready]')
            for width,bn in zip((320,390),subjects):
                p.set_viewport_size(dict(width=width,height=844))
                p.select_option('#n-case',bn)
                p.wait_for_selector('#changes[data-state=ready]')
                p.locator('#n-strip button').last.tap()
                assert p.input_value('#n-date')=='2024' and p.input_value('#n-case')==bn
                assert p.locator('#changes').evaluate('d=>d.clientWidth>=d.scrollWidth-1&&d.scrollTop===0')
                assert p.locator('#n-go').is_enabled()
                screen(bn)
            if area=='eastern_pkwy':
                p.tap('#n-go')
                ready(p)
                require('3349056' in p.inner_text('#record'),'Selection drift')
                screen('union')
                p.tap('#open-changes')
                p.wait_for_selector('#changes[data-state=ready]')
        require(not errors,str(errors))
        print(name,len(frames),flush=True)
        return dict(frames=frames,errors=errors)
    except Exception:
        screen('failed')
        print(errors)
        raise
    finally:
        p.close()
        server.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ('compact','standalone','site','out'):cli.add_argument(k,type=Path)
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        report={name:verify(b,getattr(args,name),name,args.out) for name in ('compact','standalone','site')}
        (args.out/'portable.json').write_text(json.dumps(report,indent=2)+'\n')
        b.close()

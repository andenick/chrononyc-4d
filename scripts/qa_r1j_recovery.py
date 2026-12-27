"""Exercise linked-mode failure boundaries, portable route and full Vite client."""
from argparse import ArgumentParser
import json
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
import shutil
from playwright.sync_api import sync_playwright

from qa_r1j_link import ROOT,SPEC,Host,ready,digest,require


def state(p):
    return p.evaluate("""()=>{
        const c=document.querySelector('#review-scene'),m=document.querySelector('#locator'), f=JSON.parse(m.dataset.frame);
        return {year:f.year,area:c.dataset.area,date:f.date,record:f.selected,present:f.included,
                missing:f.missing,photo:f.photo,hash:c.dataset.displayedYear,phase:f.phase,
                status:c.dataset.state,pick:document.querySelector('#pair-pick').textContent,
                error:document.querySelector('#load-error').textContent,draws:Number(c.dataset.draws)};
    }""")


def failures(p,url,path):
    events=[]
    def save(key,expected='error'):
        ready(p,expected)
        events.append(dict(case=key,**state(p)))
        p.screenshot(path=path/(key+'.jpg'),quality=92)
        return events[-1]
    def poison(route):
        route.fulfill(status=200,body=b'incorrect study bytes')
    def retry(pattern,what):
        p.unroute(pattern)
        p.click('#retry')
        d=save(what+'-retry','ready')
        require(d['photo'] and d['present'] and not d['error'] and not d['missing'],'Incomplete retry')
    arch='**/*arch_1892-1901.glb'
    p.route(arch,poison)
    p.goto(url+'?pair=1&review=eastern_pkwy')
    a=save('mesh')
    require(a['missing']==1 and not a['present'] and a['photo'] and 'unavailable' in a['pick'],'Mesh substitution')
    retry(arch,'mesh')
    photo='**/eastern_pkwy/1951.webp'
    p.route(photo,poison)
    p.click('[data-year="1951"]')
    a=save('source')
    require(not a['hash'] and not a['photo'] and a['present'] and a['year']==1951,'Stale photo')
    retry(photo,'source')
    # Rapid changes include a late-response opportunity on an uncached source.
    p.evaluate("""()=>{for(const year of [1947,1924,1996,2024])document.querySelector('[data-year="'+year+'"]').click()}""")
    a=save('rapid','ready')
    require(a['year']==2024 and a['hash']=='2024' and a['photo'],'Obsolete layer')
    p.click('nav a[href*="union_square"]')
    ready(p)
    require(state(p)['area']=='union_square','Lost area intent')
    art='**/1942.1471.jpg'
    p.route(art,poison)
    p.click('[data-print="1942.1471"]')
    p.wait_for_selector('#print-sheet p:has-text("unavailable")')
    require(p.locator('#print-sheet img').is_hidden(),'Illustration leak')
    p.screenshot(path=path/'blocked-print.jpg',quality=90)
    p.keyboard.press('Escape')
    p.unroute(art)
    p.click('[data-print="1942.1471"]')
    p.wait_for_selector('#print-sheet img')
    p.screenshot(path=path/'restored-print.jpg',quality=90)
    p.keyboard.press('Escape')
    first=state(p)
    p.click('#close-pair')
    p.click('#open-pair')
    ready(p)
    require(state(p)==first,'Reopen changed selection')
    return events


def run(web,out,mode):
    require(not out.resolve().is_relative_to(ROOT),'Private output only')
    out.mkdir(exist_ok=True,parents=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=web))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        errors=[]
        p=browser.new_page(viewport={'width':1360,'height':850})
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'blob:'+url,'data:')) else None)
        p.on('console',lambda m:errors.append(m.text[:180]) if m.type=='error' else None)
        records=[]
        if mode=='fail':
            records=failures(p,url,out)
        else:
            for slug in SPEC['sites']:
                suffix=('#'+slug) if mode=='single' else ('&review='+slug)
                p.goto(url+'?pair=1'+suffix)
                p.wait_for_selector(f'#review-scene[data-area="{slug}"]')
                ready(p)
                data=state(p)
                require(data['present'] and data['photo'] and data['date']=='2026-12-26','Missing paired state')
                records.append(data)
                p.screenshot(path=out/(slug+'.jpg'),quality=90)
        browser.close()
    server.shutdown()
    print(mode,records,errors,flush=True)
    (out/'audit.json').write_text(json.dumps(dict(public=False,accepted=False,index=digest((web/'index.html').read_bytes()),
        events=records,errors=errors,files={k.name:digest(k.read_bytes()) for k in sorted(out.glob('*.jpg'))}),indent=2)+'\n')
    require(not errors,'Unexpected messages')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('web',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('mode',choices=['fail','single','full'])
    run(**vars(cli.parse_args()))

"""Exercise all eight chronological comparisons, actual app model and ordinary area navigation."""
from argparse import ArgumentParser
from pathlib import Path
import json
import base64
from qa_r1j_link import Host, partial, ThreadingHTTPServer, Thread, shutil, sync_playwright, digest, require, ready
from r1n_windows import YEARS, DESIGN


def sweep(p,url,root,out,standalone):
    log={}
    files={}
    def control(k):return p.locator('#n-'+k)
    def done(state='ready'):p.wait_for_selector(f'#changes[data-state="{state}"]')
    def write(name,raw):
        (out/name).write_bytes(raw)
        files[name]=digest(raw)
    def shot(name):
        p.evaluate('()=>new Promise(d=>requestAnimationFrame(()=>requestAnimationFrame(()=>d(1))))')
        write(name+'.jpg',p.screenshot(type='jpeg',quality=85))
    def state():
        return p.evaluate('''()=>{const d=document.querySelector("#changes"),n=k=>document.querySelector("#n-"+k);
          return {year:+n("date").value,match:+n("right").value,pinned:+n("left").value,
                  uid:d.dataset.uid,phase:d.dataset.phase,bin:n("case").value,label:n("status").textContent}}''')
    def panels(meta):
        frames=p.evaluate('''()=>["first","second","plan"].map(k=>document.querySelector("#n-"+k).toDataURL().split(",")[1])''')
        meta['panels']=[]
        for raw in frames:
            data=base64.b64decode(raw)
            key=digest(data)[:28]+'.png'
            if key not in files:write(key,data)
            require(digest(data)==files[key],'Hash collision')
            meta['panels'].append(key)
    for i,(slug,bins) in enumerate(DESIGN['targets'].items()):
        if i==0:
            p.goto(url+('Explore.html?changes=1#' if standalone else '?changes=1&review=')+slug)
        else:
            ref=control('area').locator('option').evaluate_all('(xs,k)=>xs.find(o=>o.value.includes(k)).value',slug)
            control('area').select_option(ref)
            p.wait_for_url(ref)
        done()
        for bn in bins:
            control('case').select_option(bn)
            done()
            p.locator('#changes').evaluate('d=>d.scrollTop=0')
            shot(bn+'-default')
            case=log[bn]=dict(area=slug,dates={},images=[],models=[])
            for j,y in enumerate(YEARS):
                p.locator('#n-strip button').nth(j).click()
                t=state()
                require(t['match']==t['year']==y and t['bin']==bn,'Out of sync')
                panels(t)
                case['images'].append(t)
            for y in [1994,*range(1996,2027)]:
                control('date').select_option(str(y))
                t=state()
                require(t['year']==y and t['match']==2024,'Decoupling')
                case['dates'][str(y)]=t['uid']
            control('right').select_option('2001')
            control('date').select_option('2002')
            t=state()
            require(t['match']==2001 and t['year']==2002,'Composite')
            panels(t)
            case['composite']=t
            control('sync').check()
            control('right').select_option('2024')
            control('pin').click()
            control('right').select_option('2012')
            control('trace').check()
            t=state()
            require(t['pinned']==2024 and t['match']==2012,'Reference lock')
            panels(t)
            case['overlay']=t
            control('trace').uncheck()
            for y in ([2018,2024] if bn=='1084306' else [2024]):
                control('right').select_option(str(y))
                t=state()
                require(t['uid'] and t['year']==y,'3D target')
                control('go').click()
                ready(p)
                require(p.locator('#study-date').input_value()==str(y)+'-06-15','3D date')
                require(p.locator('#layer').input_value()=='mass','3D layer')
                t['record']=p.locator('#record').text_content()
                require(bn in t['record'],'3D record')
                case['models'].append(t)
                shot(bn+'-3d-'+str(y))
                p.locator('#open-changes').click()
                done()
                require(state()['uid']==t['uid'],'Selection lost')
            print(slug,bn,'complete',flush=True)
    return dict(accepted=False,public=False,cases=log,files=files,app=digest((root/('Explore.html' if standalone else 'index.html')).read_bytes()))


def run(root,out,standalone):
    out.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root))
    Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                         args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=browser.new_page(viewport=dict(width=1440,height=1024))
            p.set_default_timeout(12000)
            p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:45]) if not r.url.startswith(('http://127.0.0.1:','data:','blob:')) else None)
            try:
                data=sweep(p,f'http://127.0.0.1:{server.server_port}/',root,out,standalone)
            except Exception:
                p.screenshot(path=out/'failure.jpg')
                print(errors)
                raise
            data.update(chromium=browser.version,errors=errors)
            browser.close()
    finally:
        server.shutdown()
    (out/'audit.json').write_text(json.dumps(data,indent=2)+'\n')
    require(not errors,str(errors))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--standalone',action='store_true')
    run(**vars(cli.parse_args()))

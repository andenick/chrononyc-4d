"""Exercise the integrated map and 3D inspection mode on local private builds."""
from argparse import ArgumentParser
import json
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import shutil
from playwright.sync_api import sync_playwright
from r1h_light import ROOT,digest,require

SPEC=json.loads((ROOT/'research/r1/tenth/link/design.json').read_bytes())


class Host(SimpleHTTPRequestHandler):
    def log_message(self,*_):
        pass


def ready(p,state='ready'):
    p.wait_for_selector(f'#review-scene[data-state={state}]')
    p.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))')


def change(p,value):
    p.locator('#study-date').evaluate("(el,value)=>{el.value=value;el.dispatchEvent(new Event('change'))}",value)
    ready(p)


def baseline(p,slug,path,web):
    for k,sha in SPEC['source'].items():
        require(digest((web/k).read_bytes())==sha,'Baseline drift')
    spec=SPEC['sites'][slug]
    r=next(r for r in json.loads((web/'review'/slug/'scene.json').read_bytes())['records']
           if r.get('bin')==spec['ids'][0] or r['id']=='6rrm-vxj9-1676-0')
    p.select_option('#layer','mass')
    ready(p)
    p.select_option('#choices',r['id'])
    ready(p)
    change(p,dict(union_square='2026-01-01',charlotte_st='1985-11-21',eastern_pkwy='1892-10-20',
                  astoria_33_31='2026-12-26')[slug])
    record=p.locator('#record').inner_text()
    p.screenshot(path=path/'before.jpg',quality=92)
    c=p.locator('#review-scene')
    visible=c.get_attribute('data-selection')
    require(visible=='visible' and not p.locator('#locator').count(),'Old failure not observed')
    return dict(record=record,old=visible,paired=False)


def capture(p,slug,path,web,mode):
    from base64 import b64decode
    spec=SPEC['sites'][slug]
    rows=json.loads((web/'review'/slug/'scene.json').read_bytes())['records']
    ids=[next(r['id'] for r in rows if (r['id']=='6rrm-vxj9-1676-0' if key=='1676' else r.get('bin')==key)) for key in spec['ids']]
    traces=[]
    def snap(name,save=True):
        ready(p)
        info=p.evaluate("""()=>{
          const c=document.querySelector('#review-scene'), m=document.querySelector('#locator');
          const d=c.dataset;
          return {state:d.state,view:JSON.parse(d.camera),selected:d.selectedId,choice:document.querySelector('#choices').value,
            calls:Number(d.draws),caption:document.querySelector('#pair-pick').textContent,frame:JSON.parse(m.dataset.frame),
            overflow:document.documentElement.scrollWidth>innerWidth,year:Number(d.displayedYear),selection:d.selection};
        }""")
        frame=info['frame']
        require(info['state']=='ready' and not info['overflow'] and 0<info['calls']<250,'Broken view')
        require(frame['selected']==info['choice']==info['selected'] and frame['photo'] and not frame['accepted'],'Selection drift')
        require(frame['year']==info['year'] and (info['selection']=='visible')==frame['included'],'Display drift')
        filename=f'{len(traces):03}-{name}.jpg'
        if save:
            p.screenshot(path=path/filename,quality=90)
        info['screen']=filename if save else None
        traces.append(info)
        return info
    def raw(name):
        value=p.locator('#locator').evaluate("c=>c.toDataURL().split(',')[1]")
        data=b64decode(value)
        (path/(name+'.png')).write_bytes(data)
        return digest(data)
    def photo(year):
        p.locator(f'[data-year="{year}"]').click()
        ready(p)
    def action(css):
        p.locator(css).evaluate("e=>e.click()")
        ready(p)
    now=snap('home')
    require(now['selected']==ids[0] and now['frame']['included'],'Default subject')
    if mode=='smoke':
        photo(1924)
        snap('1924')
        return dict(traces=traces)
    for key,uid in zip(spec['ids'],ids):
        action(f'[data-subject="{key}"]')
        info=snap('subject-'+key)
        require(info['selected']==uid and info['frame']['included'],'Preset mismatch')
    action(f'[data-subject="{spec["ids"][0]}"]')
    frozen=traces[0]['view']
    # Source-only canvases preserve browser resampling for external pixel verification.
    for year in SPEC['photo']:
        photo(year)
        a=snap('map-'+str(year))
        require(a['view']==frozen and a['selected']==ids[0] and a['year']==year,'Camera drift')
        ink=raw(f'map-{year}')
        action('#base-only')
        require(raw(f'source-{year}')!=ink,'Outlines missing')
        require(not snap('source-'+str(year),False)['frame']['ids'],'Hit paths exposed')
        action('#base-only')
    photo(1924)
    def clock(index):
        date=spec['dates'][index]
        p.select_option('#moment',date)
        ready(p)
        obs=snap('time-'+date)
        m=obs['frame']
        require(obs['view']==frozen and m['year']==1924 and m['date']==date,'Changed date or pose')
        expected=spec['visible'][index]
        require(''.join(str(i) for i,uid in enumerate(ids,1) if uid in m['ids'])==expected,'Date leakage '+date+str(m['ids']))
        require(len(set(m['ids']))==len(m['ids']) and m['included']==('1' in expected),'Duplicate or held selection')
        if slug=='eastern_pkwy':
            require((m['phase'] or 0)==spec['phase'][index],'Wrong Arch phase')
        return raw('date-'+str(len(traces)))
    prior=[clock(i) for i in range(len(spec['dates']))]
    for i in reversed(range(len(prior))):
        require(clock(i)==prior[i],'Reverse pick drift')
    change(p,'2026-12-26')
    photo(2024)
    if slug=='union_square':
        for id in ('1942.1233','1942.1471'):
            p.locator(f'[data-print="{id}"]').click()
            image=p.locator('#print-sheet img')
            image.wait_for(state='visible')
            require(image.evaluate('n=>n.naturalWidth')=={'1942.1233':1149,'1942.1471':1263}[id],'Missing illustration')
            snap('art-'+id)
            p.keyboard.press('Escape')
            image.wait_for(state='hidden')
    for w,h in SPEC['screens'][1:]:
        p.set_viewport_size(dict(width=w,height=h))
        p.evaluate("if(innerWidth<831) document.querySelector('#stage').scrollIntoView()")
        snap('css-'+str(w))
        if w==390:
            p.locator('#earlier').tap()
            require(snap('touch')['frame']['date']<'2026-12-26','Step failed')
            p.locator('#later').press('Space')
            require(snap('key')['frame']['date']=='2026-12-26','Keyboard failed')
    p.set_viewport_size(dict(width=1360,height=850))
    action('#pair-home')
    p.evaluate("document.querySelector('.review aside').scrollTop=0")
    current=snap('prior')
    old=raw('prior')
    p.evaluate("""()=>{window.ext=document.querySelector('#review-scene').getContext('webgl2')
                   .getExtension('WEBGL_lose_context');window.ext.loseContext()}""")
    p.wait_for_selector('#review-scene[data-state=lost]',state='attached')
    require(p.locator('#locator').get_attribute('data-frame') is None,'Stale plan on loss')
    p.screenshot(path=path/'lost.jpg',quality=90)
    p.evaluate("window.ext.restoreContext()")
    nxt=snap('recovered')
    require(nxt['view']==current['view'] and nxt['frame']==current['frame'] and old==raw('after'),'Restore drift')
    p.locator('#close-pair').click()
    require(p.locator('#locator').get_attribute('data-frame') is None,'Stale closed plan')
    p.locator('#open-pair').click()
    snap('reopened')
    return dict(traces=traces)


def run(web,out,slugs,mode='before'):
    require(not out.resolve().is_relative_to(ROOT),'Private QA only')
    out.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=web))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for slug in slugs or SPEC['sites']:
            p=b.new_page(viewport=dict(width=1360,height=850),has_touch=True)
            path=out/slug
            path.mkdir(exist_ok=True)
            errors=[]
            p.on('console',lambda m:errors.append(m.text[:200]) if m.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'blob:'+url,'data:')) else None)
            p.goto(url+'?review='+slug+('' if mode=='before' else '&pair=1'))
            ready(p)
            data=baseline(p,slug,path,web) if mode=="before" else capture(p,slug,path,web,mode)
            p.close()
            require(not errors,str(errors))
            data.update(accepted=False,public=False,errors=errors,browser=b.version,slug=slug,
                        index=digest((web/'index.html').read_bytes()))
            data['maps']={f.name:digest(f.read_bytes()) for f in sorted(path.glob('*.png'))}
            data['images']={f.name:digest(f.read_bytes()) for f in sorted(path.glob('*.jpg'))}
            (path/'result.json').write_text(json.dumps(data,indent=2)+'\n')
            print(slug,len(data['images']),flush=True)
        b.close()
    server.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('web',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('slugs',nargs='*')
    cli.add_argument('--mode',default='before')
    run(**vars(cli.parse_args()))

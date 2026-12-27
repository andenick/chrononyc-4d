"""Capture private street comparisons and verify transitions in Chromium."""
import base64
import json
from argparse import ArgumentParser
from pathlib import Path
from qa_r1j_link import Host, partial, ThreadingHTTPServer, Thread, shutil, sync_playwright, digest, require


def sweep(p,web,url,out):
    records=[]
    files={}
    def save(path,raw):
        path.write_bytes(raw)
        files[str(path.relative_to(out))]=digest(raw)
    def ready(model='ready',source='ready'):
        p.wait_for_selector(f'#street[data-state="{model}"][data-image="{source}"]',timeout=18000)
    def choose(id,value):
        selector=p.locator('#s-'+id)
        if selector.input_value()!=value:
            selector.select_option(value)
            ready()
    def capture(view,revised=False):
        choose('view',view)
        if revised:
            p.locator('#s-revision').check()
            ready()
        pose=json.loads(p.locator('#street-model').get_attribute('data-pose'))
        require((pose['view'],pose['bin'],pose['date'],pose['revised'])==(view,b,date,revised),'Stale model')
        require(not pose['solo'] and not pose['mask'],'Unexpected mask')
        name=f"{b}-{date}-{view}"+('-revision' if revised else '')
        ref=Path(p.locator('#s-plate').input_value()).name
        ref='ref-'+ref+('-full' if p.locator('#s-whole').inner_text()=='Detail' else '')
        for key,stem in [('street-model',name),('s-ref',ref)]:
            data=p.locator('#'+key).evaluate('e=>e.toDataURL()')
            raw=base64.b64decode(data.split(',')[1])
            path=folder/(stem+'.png')
            if key=='s-ref' and not ref.startswith('ref-street'):
                path=folder/(ref+'-'+b+'.png')
            if not path.exists():
                save(path,raw)
            else:
                require(digest(raw)==digest(path.read_bytes()),'Changed reference')
        save(folder/(name+'.jpg'),p.screenshot(type='jpeg',quality=90))
        records.append(dict(area=area,id=name,pose=pose,ref=path.name,source=p.locator('#s-source-title').inner_text()))
        if revised:
            p.locator('#s-revision').uncheck()
            ready()

    for area in ['eastern_pkwy','union_square','charlotte_st','astoria_33_31']:
        folder=out/area
        folder.mkdir(parents=True,exist_ok=True)
        p.goto(url+'?street=1&review='+area)
        ready()
        doc=json.loads((web/'review'/area/'scene.json').read_bytes())
        for s in sorted(doc['street']['cases'],key=lambda s:not s['plates']):
            b=s['bin']
            choose('subject',b)
            if s['plates']:
                for i,plate in enumerate(s['plates']):
                    choose('plate',plate['path'])
                    view='reverse' if i else 'archive'
                    date=s['witness']['year']
                    capture(view)
                    if 'variant' in s:
                        capture(view,True)
                    for mode in ['full','detail']:
                        p.locator('#s-whole').click()
                        ready()
                        if mode=='full':
                            save(folder/(b+'-'+view+'-page.jpg'),p.screenshot(type='jpeg',quality=93))
                if 'split' in s:
                    date='2026-12-26'
                    choose('date',date)
                    capture('archive')
                    capture('archive',True)
            for date in s['dates']:
                choose('date',date)
                allowed=('variant' in s and date>='1905') or ('split' in s and date=='2026-12-26')
                require(p.locator('#s-revision').is_visible()==allowed,'Date leak')
                y=int(date[:4])
                if date==s.get('witness',{}).get('year'):
                    choose('plate',s['plates'][0]['path'])
                else:
                    choose('plate',str(min((1924,1951,1996,2024),key=lambda n:abs(n-y))))
                for view in ['eye','study']:
                    capture(view)
                if date=='2026-12-26':
                    capture('recipe')
                    capture('recipeTilt')
            p.locator('#s-data summary').click()
            save(folder/(b+'-filings.jpg'),p.screenshot(type='jpeg',quality=90))
            p.locator('#s-data summary').click()
            print(area,b,len(records),flush=True)
        p.keyboard.press('Escape')
        p.wait_for_selector('#street',state='hidden')
        p.locator('#open-street').click()
        ready()
    folder=out/'eastern_pkwy'
    p.goto(url+'?street=1&review=eastern_pkwy')
    ready()
    def corrupt(route):
        route.fulfill(status=200,body=b'bad')
    for pattern,key,button,canvas in [('**/raised.glb','revision','retry','street-model'),
                                      ('**/street-*.jpg','plate','recover','s-ref')]:
        p.route(pattern,corrupt)
        if key=='revision':
            p.locator('#s-revision').check()
            ready('error')
        else:
            p.locator('#s-plate').select_option(index=1)
            ready('ready','error')
        require(not p.locator('#'+canvas).is_visible(),'Stale pixels')
        save(folder/(key+'-error.jpg'),p.screenshot(type='jpeg',quality=92))
        p.unroute(pattern)
        p.locator('#s-'+button).click()
        ready()
    p.locator('#s-date').select_option('1892-10-21')
    ready()
    require(not p.locator('#s-revision').is_checked(),'Revision leak')
    p.evaluate("""()=>{window.loss=document.getElementById('street-model').getContext('webgl2')
        .getExtension('WEBGL_lose_context');loss.loseContext()}""")
    ready('lost')
    p.evaluate('()=>loss.restoreContext()')
    ready()
    p.locator('#s-area').select_option(index=0)
    p.wait_for_url('**/*charlotte_st*')
    ready()
    return dict(records=records,files=files,sha256=digest((web/'index.html').read_bytes()),public=False,accepted=False)


def main(web,out):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=web))
    Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                                 args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=b.new_page(viewport=dict(width=1400,height=1180))
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
            data=sweep(p,web,f'http://127.0.0.1:{server.server_port}/',out)
            data.update(chromium=b.version,errors=errors)
            b.close()
    finally:
        server.shutdown()
    (out/'audit.json').write_text(json.dumps(data,indent=2)+'\n')
    require(not errors,str(errors))
    print(len(data['records']),'comparisons',len(data['files']),'captures')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('web',type=Path)
    parser.add_argument('out',type=Path)
    main(**vars(parser.parse_args()))

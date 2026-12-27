"""Capture all four private sites on loopback with sources independent of model dates."""
import base64
import json
from pathlib import Path
from argparse import ArgumentParser
from qa_r1j_link import Host, partial, ThreadingHTTPServer, Thread, shutil, sync_playwright, digest, require

SLUGS=['charlotte_st','union_square','astoria_33_31','eastern_pkwy']


def sweep(p,url,pack,out,short):
    cases=[]
    files={}
    def write(path,raw):
        if not path.exists() or path.suffix!='.png':
            path.write_bytes(raw)
        files[str(path.relative_to(out))]=digest(raw)
    def ready(state='ready'):
        p.wait_for_selector(f'#sections[data-state={state}]',timeout=15000)
    def field(k):
        return p.locator('#m-'+k)
    def choose(k,value):
        if field(k).input_value()!=str(value):
            field(k).select_option(str(value))
            ready()
    def save(suffix):
        ready()
        key=bn+'-'+suffix
        info=p.evaluate("""()=>Object.fromEntries(['epoch','case','base','axis','flight','message','values','identity','observation'].map(k=>{
            const el=document.getElementById('m-'+k);return [k,el.value??el.textContent]
        }))""")
        require(bn in info['identity'] and info['case']==bn,'Stale identity')
        info.update(area=slug,id=key,panels={})
        for k in ['photo','plan','profile']:
            raw=base64.b64decode(field(k).evaluate('el=>el.toDataURL()').split(',')[1])
            require(len(raw)>4500,'Empty '+k)
            name=k+'-'+digest(raw)[:24]+'.png'
            write(folder/name,raw)
            info['panels'][k]=name
        write(folder/(key+'.jpg'),p.screenshot(type='jpeg',quality=89))
        cases.append(info)
        return info['panels']
    def toggle(k):
        field(k).click()
        ready()
    for slug in SLUGS:
        folder=out/slug
        folder.mkdir(parents=True,exist_ok=True)
        doc=json.loads((pack/'review'/slug/'scene.json').read_bytes())
        p.goto(url+'?review='+slug+'&section=1')
        ready()
        for i,t in enumerate(doc['sections']['cases']):
            if short and i>0:
                continue
            bn=t['bin']
            choose('case',bn)
            require(field('flight').is_disabled()==('flights' not in t),'Flight eligibility')
            if t.get('box'):
                choose('epoch',1912)
                save('1912')
                if bn in ('2010282','2010521','1078701'):
                    toggle('full')
                    save('page')
                    toggle('full')
            for year,flight in [(1924,4920),(1951,9306),(1996,4920),(2024,9306)]:
                choose('epoch',year)
                if 'flights' in t:
                    choose('flight',flight)
                center=save(str(year))
                if year==1924 and slug=='charlotte_st':
                    toggle('edge')
                    test=save('gap')
                    require(all((test[k]==center[k])==(k!='photo') for k in center),'Gap changed inventory')
                    toggle('edge')
            if 'flights' in t:
                axes=field('axis').locator('option').evaluate_all('els=>els.map(el=>el.value)')
                for j,axis in enumerate(axes[1:],1):
                    choose('axis',axis)
                    changed=save(f'side{j}')
                    require(changed['photo']==center['photo'] and changed['plan']==center['plan'],'Camera altered plan')
                choose('axis',axes[0])
            if t.get('pitch'):
                for layer in [4920,9306]:
                    choose('flight',layer)
                    for axis in ['gable','ridge']:
                        choose('axis',axis)
                        before=save(f'{axis}-{layer}-box')
                        toggle('pitch')
                        after=save(f'{axis}-{layer}-test')
                        require(all((after[k]==before[k])==(k!='profile') for k in before),'Gable leakage')
                        toggle('pitch')
                        require(field('profile').evaluate('e=>e.toDataURL()').split(',')[1]==
                                base64.b64encode((folder/before['profile']).read_bytes()).decode('ascii'),'Revert')
                choose('axis',axes[0])
            if bn=='3347227':
                for base in ['released','ends','study']:
                    choose('base',base)
                    for layer in [4920,9306]:
                        choose('flight',layer)
                        save(f'{base}-{layer}')
            if i==0:
                toggle('outline')
                toggle('cloud')
                save('overlay')
                toggle('outline')
                toggle('cloud')
            print(slug,bn,len(cases),flush=True)
        p.keyboard.press('Escape')
        p.wait_for_selector('#sections',state='hidden')
        p.locator('#open-sections').click()
        ready()
    return dict(accepted=False,public=False,files=files,records=cases,app=digest((pack/'index.html').read_bytes()))


def run(pack,out,short):
    errors=[]
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=pack))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                                 args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=b.new_page(viewport=dict(width=1460,height=1100))
            p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:65]) if not r.url.startswith(('http://127.0.0.1:','data:','blob:')) else None)
            data=sweep(p,f'http://127.0.0.1:{server.server_port}/',pack,out,short)
            data.update(chromium=b.version,errors=errors)
            b.close()
    finally:
        server.shutdown()
    (out/'audit.json').write_text(json.dumps(data,indent=2)+'\n')
    require(not errors,str(errors))
    print(len(data['records']),'panels',len(data['files']),'files')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ['pack','out']:
        cli.add_argument(key,type=Path)
    cli.add_argument('--short',action='store_true')
    run(**vars(cli.parse_args()))

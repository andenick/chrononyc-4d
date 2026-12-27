"""Exercise measured ground, retaining every visible ID including missing ground."""
from qa_r1q_context import (Host, ThreadingHTTPServer, Thread, partial, sync_playwright,
                            sha, shutil, ArgumentParser, Path, json, AREAS, capture, pixels, np)
from r1r_section import E, read,stations
from r1s_terrain import ROOT


def run(root,out,stage):
    out.mkdir(parents=True,exist_ok=True)
    profiles=read(E/'section/profile.json')
    grids=read(ROOT/('a.json' if stage=='a' else 'b.json'))
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':1320})
        errors=[]
        def error(e):
            print(e,flush=True)
            errors.append(str(e))
        p.on('console',lambda e:error(e.text) if e.type=='error' else None)
        p.on('pageerror',error)
        p.on('request',lambda r:error(r.url[:100]) if not r.url.startswith((base,'blob:','data:')) else None)
        report=dict(app=sha(root/'index.html'),browser=b.version,errors=errors,captures={},picked={})
        ready='#street-context[data-state=ready]'
        try:
            for tag,slug in AREAS.items():
                p.goto(base+'?sight=1&grade=1&review='+slug)
                p.wait_for_selector(ready)
                p.click('#g-ground')
                for mode in ['survey','survey-study']:
                    if mode=='survey-study':
                        p.click('#q-study')
                        p.wait_for_selector(ready)
                    dest=out/mode
                    dest.mkdir(exist_ok=True)
                    for v in stations():
                        if v['area']!=slug:
                            continue
                        key=v['key']
                        r=profiles[key]
                        p.select_option('#q-pose',key)
                        p.wait_for_selector(ready)
                        name,pin=capture(p,dest,tag,slug,'2024-07-01',key)
                        report['captures'][mode+'/'+name]=pin
                        e=read(dest/(name+'.json'))
                        assert e['eye']==v['eye'][:2]+[r['relative']]
                        assert e['target']==v['target'] and e['terrain']==len(grids[key]) and e['center']==e['focus']
                        assert e['calls']==2 and bool(e['alternative'])==(mode=='survey-study')
                        p.screenshot(path=dest/(key+'.jpg'),quality=92)
                        if stage!='a':
                            assert p.locator('#q-strip [data-code]').count()==len(grids[key])
                            assert p.locator('#q-strip polygon').count()==len(grids[key])*2
                            p.locator('#q-strip').screenshot(path=dest/(key+'-strip.png'))
                            p.locator('#q-strip polygon').first.dispatch_event('click')
                            assert p.input_value('#q-record')==p.locator('#q-strip [data-code]').first.get_attribute('data-code')
                            if stage=='c':
                                assert p.locator('#q-strip rect').count()==len(r['sections'])*3
                                assert p.locator('#q-strip [data-plan]').count()==len(grids[key])
                                cell=p.locator('#q-strip [data-plan]').last
                                target=cell.get_attribute('data-plan')
                                cell.dispatch_event('click')
                                assert p.input_value('#q-record')==target
                                assert p.locator('#q-strip [data-plan][fill="#ffbd57"]').count()==1
                        a=pixels((dest/(name+'-id.png')).read_bytes())
                        y,x=np.where(a>=10000)
                        if len(y):
                            i=len(y)//2
                            code=int(a[y[i],x[i]])
                            p.eval_on_selector('#q-model',"""(c,[x,y])=>{
                             const r=c.getBoundingClientRect();
                             c.onclick({clientX:r.x+(x+.5)*r.width/720,clientY:r.y+(y+.5)*r.height/480})
                            }""",[int(x[i]),int(y[i])])
                            assert int(p.input_value('#q-record'))==code
                            assert str(grids[key][code-10000][-1])+' returns' in p.inner_text('#q-info')
                            report['picked'][mode+'/'+key]=code
                        p.select_option('#q-record','10000')
                        assert 'NAVD88' in p.inner_text('#q-info')
                p.click('#g-flat')
                assert p.get_attribute('#g-ground','aria-pressed')=='false'
                assert p.input_value('#q-record')=='0'
                p.click('#g-ground')
                p.click('[data-sight-year="1924"]')
                p.wait_for_selector(ready)
                assert not p.is_visible('#g-ground')
                assert p.eval_on_selector('#q-model','c=>JSON.parse(c.dataset.frame).eye[2]')==1.65
            assert len(report['captures'])==18 and not errors
        finally:
            (out/'run.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('stage',choices=['a','b','c'])
    args=cli.parse_args()
    run(args.root,args.out,args.stage)

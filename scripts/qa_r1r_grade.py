"""Exercise the private grade inspector and read back all five passes per setting."""
from qa_r1q_context import (Host, ThreadingHTTPServer, Thread, partial, sync_playwright,
                            sha, shutil, ArgumentParser, Path, json, AREAS, capture)
from r1r_section import E, stations, read


def run(root,folder):
    folder.mkdir(parents=True,exist_ok=True)
    profiles=read(E/'section/profile.json')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':1230})
        errors=[]
        def error(e):
            print(e,flush=True)
            errors.append(str(e))
        p.on('console',lambda e:error(e.text) if e.type=='error' else None)
        p.on('pageerror',error)
        p.on('request',lambda r:error(r.url[:100]) if not r.url.startswith((base,'blob:','data:')) else None)
        report=dict(app=sha(root/'index.html'),browser=b.version,errors=errors,captures={},charts={},checks=0)
        ready='#street-context[data-state=ready]'
        try:
            for tag,slug in AREAS.items():
                p.goto(base+'?sight=1&grade=1&review='+slug)
                p.wait_for_selector(ready)
                p.wait_for_selector('#g-fit')
                for alt in (False,True):
                    if alt:
                        p.click('#q-study')
                        p.wait_for_selector(ready)
                    for v in stations():
                        if v['area']!=slug:
                            continue
                        key=v['key']
                        r=profiles[key]
                        p.select_option('#q-pose',key)
                        p.wait_for_selector(ready)
                        for correction in (False,True):
                            mode=('survey' if correction else 'level')+('-study' if alt else '')
                            dest=folder/mode
                            dest.mkdir(exist_ok=True)
                            p.click('#g-fit' if correction else '#g-flat')
                            name,pin=capture(p,dest,tag,slug,'2024-07-01',key)
                            report['captures'][mode+'/'+name]=pin
                            e=read(dest/(name+'.json'))
                            assert e['eye']==v['eye'][:2]+[r['relative'] if correction else 1.65]
                            assert e['target']==v['target'] and bool(e['alternative'])==alt and e['focus']
                            assert p.is_visible('#q-profile')
                            if correction and not alt:
                                path=folder/(key+'.png')
                                p.locator('#q-profile').screenshot(path=path)
                                report['charts'][key]=sha(path)
                                p.screenshot(path=folder/(key+'.jpg'),quality=91)
                        if not alt:
                            samples=p.eval_on_selector('#g-at',"""s=>Array.from({length:+s.max+1},(_,i)=>{
                               s.value=i;s.dispatchEvent(new Event("input"));
                               return document.querySelector("#g-sample").textContent
                            })""")
                            for text,w in zip(samples,r['sections'],strict=True):
                                assert text.startswith(str(w['s'])+' m ahead')
                                assert ('Excluded' if not w['before'] else 'Insufficient' if not w['valid'] else 'p10') in text
                                report['checks']+=1
                p.click('[data-sight-year="1951"]')
                p.wait_for_selector(ready)
                assert not p.is_visible('#q-profile') and not p.is_visible('#q-section')
                assert not p.locator('#q-pose [value=bxWalk]').count()
                assert p.eval_on_selector('#q-model','c=>JSON.parse(c.dataset.frame).eye[2]')==1.65
            assert len(report['captures'])==36 and report['checks']==152 and not errors
        finally:
            (folder/'run.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    run(args.root,args.folder)

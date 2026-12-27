"""Inspect the ground selector, projections and survey height in the three served viewers."""
from qa_r1q_controls import (Host,Thread,ThreadingHTTPServer,partial,shutil,sync_playwright,Path,
                              ArgumentParser,json,AREAS,base64,sha256)
from r1r_section import E,read


def inspect(b,root,kind,out,results):
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root/kind)) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{http.server_port}/'
        p=b.new_page(has_touch=True,viewport=dict(width=390,height=844))
        errors=results['errors']
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text[:100]) if e.type=='error' else None)
        p.on('request',lambda r:errors.append(r.url[:60]) if not r.url.startswith((url,'blob:','data:')) else None)
        def ready():
            p.wait_for_selector('#street-context[data-state=ready]')
        try:
            path='Explore.html?sight=1&grade=1#' if kind=='standalone' else '?sight=1&grade=1&review='
            for tag,slug in AREAS.items():
                p.goto(url+path+slug)
                ready()
                p.tap('#g-shared')
                key=p.input_value('#q-pose')
                entry=read(root/f'terrain/survey/{tag}-2024-07-01-{key}.json')
                assert p.eval_on_selector('#q-model','c=>JSON.parse(c.dataset.frame).eye')==entry['eye']
                for id,k in [('model','color'),('map','trace')]:
                    image=base64.b64decode(p.eval_on_selector('#q-'+id,'c=>c.toDataURL().split(",")[1]'))
                    assert sha256(image).hexdigest()==entry['sha256'][k]
                if tag=='bx':
                    p.select_option('#q-pose','bxWalk')
                for w in [320,390,768,1440]:
                    p.set_viewport_size(dict(width=w,height=890))
                    details=p.eval_on_selector('#street-context',"""d=>{
                       const s=d.querySelector('#g-at'),r=s.getBoundingClientRect();
                       const line=d.querySelector('#g-plot path[stroke="#ffb555"]').getBoundingClientRect();
                       const diff=line.x-(r.x+8+(r.width-16)*s.value/s.max);
                       return [d.scrollWidth-d.clientWidth,Math.round(diff*10)/10]
                    }""")
                    results['sizes'][f'{kind}-{tag}-{w}']=details
                    if w==390 and kind=='pack':
                        p.locator('#q-strip').screenshot(path=out/(tag+'.png'))
                    assert p.is_visible('#q-strip')
                    assert p.locator('#q-strip [data-code]').count()==p.eval_on_selector('#q-model','c=>JSON.parse(c.dataset.frame).terrain')
                    assert details[0]==0 and abs(details[1])<2
                p.press('#g-at','Home')
                assert p.inner_text('#g-sample').startswith('1 m ahead')
                p.press('#g-at','ArrowRight')
                assert p.inner_text('#g-sample').startswith('3 m ahead')
                p.select_option('#q-record','10000')
                assert 'NAVD88' in p.inner_text('#q-strip')
                p.tap('#g-shared')
                assert not p.is_visible('#q-strip')
                assert p.input_value('#q-record')=='0'
                p.tap('#g-ground')
                assert p.get_attribute('#g-shared','aria-pressed')=='false'
                assert p.is_visible('#q-strip polygon')
                p.tap('#g-shared')
                assert not p.is_visible('#q-strip polygon')
                assert p.get_attribute('#g-ground','aria-pressed')=='false'
                p.tap('#q-section')
                assert not p.is_visible('#q-profile') and p.input_value('#q-pose')!='bxWalk'
                assert p.eval_on_selector('#q-model','c=>JSON.parse(c.dataset.frame).eye[2]')==1.65
                print(kind,tag,flush=True)
        finally:
            p.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    report=dict(sizes={},errors=[])
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        try:
            for kind in ('pack','full','standalone'):
                inspect(b,args.root,kind,args.out,report)
            assert not report['errors'] and len(report['sizes'])==48
        finally:
            (args.out/'controls.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()

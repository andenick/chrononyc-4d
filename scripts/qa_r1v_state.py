"""Inspect opt-in and reset behavior using the real pilot controls."""
from qa_r1v_rails import (Host, ThreadingHTTPServer, Thread, partial, sync_playwright,
                          shutil, Path, json, ArgumentParser, sha256)


def run(site,out,strict):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(index=sha256((site/'index.html').read_bytes()).hexdigest(),errors=[],checks={})
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        p=b.new_page(viewport={'width':1200,'height':900})
        p.set_default_timeout(80000)
        err=report['errors']
        p.on('pageerror',lambda e:err.append(str(e)))
        p.on('console',lambda e:err.append(e.text[:140]) if e.type=='error' else None)
        p.on('request',lambda r:err.append(r.url[:110]) if not r.url.startswith((base,'blob:','data:')) else None)
        rail=p.locator('#toggle-rails')
        def check(label,on,enabled,shot=False):
            state=p.evaluate("""()=>{const r=document.querySelector('#toggle-rails'),badge=document.querySelector('#rail-status');
              return {checked:r.checked,enabled:!r.disabled,badge:badge&&!badge.hidden?badge.textContent:null,
                year:+document.querySelector('#era-slider').value,note:document.querySelector('#rail-note').textContent,
                layer:+document.querySelector('#ortho-buttons .active').dataset.ortho}}""")
            state['pass']=state['checked']==on and state['enabled']==enabled and bool(state['badge'])==on
            report['checks'][label]=state
            print(label,state,flush=True)
            if strict:
                assert state['pass']
                if on:
                    assert 'Class C' in state['badge'] and str(state['year']) in state['badge']
            if shot:
                rail.scroll_into_view_if_needed()
                p.screenshot(path=out/(label+'.jpg'),quality=89)
        def slide(key,value):
            p.locator('#'+key).evaluate('(s,v)=>{s.value=v;s.dispatchEvent(new Event("input"))}',value)
        def layer(y):
            p.click(f'[data-ortho="{y}"]')
        try:
            p.goto(base)
            p.locator('#moment-presets button').first.wait_for()
            p.wait_for_function("()=>document.querySelector('#rail-note').textContent.includes('Boston Road')")
            check('default',False,False)
            p.get_by_text("1924 Pre-War",exact=True).click()
            rail.check()
            check('bx',True,True,True)
            slide('era-slider',1951)
            check('outside',False,False)
            slide('era-slider',1924)
            check('back',False,True)
            rail.check()
            slide('era-slider',1948)
            check('within',False,True)
            rail.check()
            layer(2024)
            check('modern',False,False,True)
            layer(1924)
            check('returned',False,True)
            rail.check()
            with p.expect_response('**/eastern_pkwy_buildings.geojson'):
                p.click('[data-pilot="eastern_pkwy"]')
            check('switch',False,False,True)
            p.get_by_text("1924 Ridge & Park",exact=True).click()
            check('bk-start',False,True)
            rail.check()
            check('bk',True,True,True)
            if strict:
                slide('doy-slider',150)
                check('day',True,True)
                slide('swipe-slider',0)
                check('comparison',True,True)
                slide('swipe-slider',100)
                layer(0)
                check('hidden',False,False)
                layer(1924)
                rail.check()
                slide('streetscape-slider',0)
                check('detail',False,False)
                slide('streetscape-slider',38)
                check('restored',False,True)
                slide('era-slider',1940)
                rail.check()
                trees=p.locator('#toggle-illustrations')
                trees.check()
                check('tree',False,False,True)
                assert 'tree overlaps' in report['checks']['tree']['note']
                trees.uncheck()
                check('separated',False,True)
                rail.check()
                slide('ortho-opacity',1)
                check('low',False,False)
                slide('ortho-opacity',96)
                check('opacity',False,True)
                p.locator('#transit-notes summary').click()
                p.locator('#transit-notes').screenshot(path=out/'sources.jpg')
            assert not err,err
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--strict',action='store_true')
    a=parser.parse_args()
    run(a.site,a.out,a.strict)

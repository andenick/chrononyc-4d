"""Inspect shadow study using the real pilot controls."""
from qa_r1v_rails import (Host, ThreadingHTTPServer, Thread, partial, sync_playwright,
                          shutil, Path, json, ArgumentParser, sha256)


def run(site,out):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(index=sha256((site/'index.html').read_bytes()).hexdigest(),errors=[],checks={})
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        p=b.new_page(viewport={'width':1200,'height':900})
        p.set_default_timeout(120000)
        err=report['errors']
        p.on('pageerror',lambda e:err.append(str(e)))
        p.on('console',lambda e:err.append(e.text[:140]) if e.type=='error' else None)
        p.on('request',lambda r:err.append(r.url[:110]) if not r.url.startswith((base,'blob:','data:')) else None)
        study=p.locator('#shadow-study')
        rail=p.locator('#toggle-rails')
        def check(key,on,shot=True):
            if shot:
                study.scroll_into_view_if_needed()
                p.evaluate("async()=>{for(let j=0;j<4;j++)await new Promise(requestAnimationFrame)}")
            row=p.evaluate("""()=>{
              const el=s=>document.getElementById(s),badge=el('shadow-status');
              return {enabled:el('shadow-study').checked,
                badge:badge.hidden?null:badge.textContent,
                rail:el('toggle-rails').checked,railDisabled:el('toggle-rails').disabled,
                sliders:['ortho-opacity','swipe-slider','streetscape-slider','toggle-loupe'].map(id=>el(id).disabled),
                imagery:[...document.querySelectorAll('[data-ortho]')].map(r=>r.disabled),
                light:el('sun-reading').textContent,stats:el('hud-tiles-stats').textContent}
            }""")
            report['checks'][key]=row
            print(key,row,flush=True)
            assert row['enabled']==bool(row['badge'])==on
            assert len(row['imagery'])==5 and all(v==on for v in row['imagery']+row['sliders'])
            if on:
                assert row['railDisabled'] and not row['rail']
                assert row['light'] in row['badge']
            if shot:
                p.screenshot(path=out/(key+'.jpg'),quality=93)
        def time(hour):
            p.evaluate("""hour=>{
              for(let [name,value] of [['doy-slider',80],['hour-slider',hour]]){
                const s=document.getElementById(name);s.value=value;s.dispatchEvent(new Event('input'));
              }
            }""",hour)
        try:
            p.goto(base+'?pilot=eastern_pkwy')
            p.wait_for_selector('#shadow-study:enabled')
            p.get_by_text('1924 Ridge & Park',exact=True).click()
            time(12)
            p.wait_for_function("()=>!/ 0 visible/.test(document.querySelector('#hud-tiles-stats').textContent)")
            check('aerial',False)
            rail.check()
            study.check()
            check('noon',True)
            for h,k in ((9,'morning'),(15,'afternoon'),(0,'night')):
                time(h)
                check(k,True)
            assert 'direct light off' in report['checks']['night']['badge']
            time(12)
            study.focus()
            p.keyboard.press('Space')
            check('returned',False)
            assert not rail.is_checked() and rail.is_enabled()
            p.click('[data-ortho="0"]')
            study.check()
            check('from-off',True,False)
            with p.expect_response('**/charlotte_st_buildings.geojson'):
                p.click('[data-pilot="charlotte_st"]')
            check('changed',False,False)
            p.get_by_text('1924 Pre-War',exact=True).click()
            time(12)
            study.check()
            check('bronx',True)
            study.uncheck()
            check('bronx-aerial',False)
            assert not err,err
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('site','out'):
        parser.add_argument(name,type=Path)
    run(**vars(parser.parse_args()))

"""Test street comparison controls in all private builds with Chromium."""
from qa_r1q_context import (Thread,partial,ThreadingHTTPServer,Host,sync_playwright,shutil,Path,
                             ArgumentParser,json,AREAS,sha,base64)
from hashlib import sha256


def check(browser,root,kind,out,report):
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root/kind)) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{http.server_port}/'
        p=browser.new_page(has_touch=True,viewport=dict(width=390,height=844))
        p.set_default_timeout(30000)
        errors=report['errors']
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text[:140]) if e.type=='error' else None)
        p.on('request',lambda r:errors.append(r.url[:80]) if not r.url.startswith((url,'data:','blob:')) else None)
        def wait(status='ready'):
            p.wait_for_selector(f'#street-context[data-state={status}]')
        def state():
            return json.loads(p.get_attribute('#q-model','data-frame'))
        def year(n):
            p.tap(f'#q-years [data-sight-year="{n}"]')
            wait()
            assert state()['date']==str(n)+'-07-01'
        def pin(mode):
            raw=base64.b64decode(p.eval_on_selector('#q-'+mode,'c=>c.toDataURL().split(",")[1]'))
            digest=sha256(raw).hexdigest()
            if mode=='map' and digest not in ref['sha256'].values():
                (out/f'{kind}-{tag}-{k}-changed.png').write_bytes(raw)
                print('Map mismatch',digest,flush=True)
            return digest
        try:
            path='Explore.html?sight=1#' if kind=='standalone' else '?sight=1&review='
            p.goto(url+path+'charlotte_st')
            wait()
            for i,(tag,slug) in enumerate(AREAS.items()):
                if i:
                    p.select_option('#q-area',slug)
                    p.wait_for_function('s=>document.querySelector("#street-context[data-state=ready]")&&JSON.parse(document.querySelector("#q-model").dataset.frame).area===s',arg=slug,timeout=45000)
                f=state()
                assert f['area']==slug and f['focus']==f['center'] and not f['inside']
                for width in (320,390,768,1440):
                    p.set_viewport_size(dict(width=width,height=960 if width>390 else 844))
                    d=p.eval_on_selector('#street-context','d=>[d.scrollWidth-d.clientWidth,Array.from(d.querySelectorAll("button,select")).filter(b=>b.offsetWidth && (b.offsetHeight<44||b.offsetWidth<44)).map(b=>b.id)]')
                    report['widths'][f'{kind}-{tag}-{width}']=d
                    if kind=='pack':
                        p.eval_on_selector('#street-context','d=>d.scrollTop=0')
                        p.screenshot(path=out/f'{tag}-{width}.jpg',quality=91)
                name=f"{tag}-2024-07-01-{f['key']}.json"
                for k in ('frames','studies'):
                    ref=json.loads((root/k/name).read_bytes())
                    if k=='studies':
                        p.tap('#q-study')
                        wait()
                    assert state()['alternative']==ref['alternative']
                    for mode,part in [('model','color'),('map','trace')]:
                        assert pin(mode)==ref['sha256'][part],(kind,tag,mode,k)
                    if k=='studies' and kind=='pack':
                        p.screenshot(path=out/f'{tag}-study.jpg',quality=92)
                p.set_viewport_size(dict(width=390,height=844))
                p.tap('#q-model')
                assert int(p.input_value('#q-record'))==state()['center']!=0
                assert p.inner_text('#q-info')
                p.select_option('#q-record','0')
                assert pin('model')==ref['sha256']['color']
                p.tap('#q-lines')
                assert pin('map')==ref['sha256']['map']
                p.tap('#q-lines')
                p.tap('#q-fit')
                p.tap('#q-fit')
                assert pin('map')==ref['sha256']['trace']
                year(1924)
                assert not state()['alternative'] and p.is_hidden('#q-study')
                year(2024)
                assert not state()['alternative']
                p.keyboard.press('Escape')
                wait_closed='#street-context[data-state=closed]'
                p.wait_for_selector(wait_closed,state='attached')
                p.click('#open-context')
                wait()
                assert state()['center']==f['center']
                print(kind,tag,flush=True)
            if kind!='standalone':
                pattern='**/astoria_33_31/1951.webp'
                p.route(pattern,lambda route:route.fulfill(status=200,body=b'corrupt'))
                p.click('#q-years [data-sight-year="1951"]')
                wait('error')
                assert p.get_attribute('#q-model','data-frame') is None and p.is_hidden('#q-map')
                p.unroute(pattern)
                p.click('#q-retry')
                wait()
                assert state()['date']=='1951-07-01'
                report['retry'].append(kind)
            p.evaluate("""()=>{for(const year of ['1924','1951','1996','2024'])document.querySelector('[data-sight-year="'+year+'"]').click()}""")
            wait()
            assert state()['date']=='2024-07-01'
        finally:
            p.close()
            http.shutdown()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('builds',nargs='*',default=['pack','full','standalone'])
    a=parser.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    report={'widths':{},'errors':[],'retry':[]}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        try:
            for kind in a.builds:check(browser,a.root,kind,a.out,report)
            assert not report['errors'] and all(r==[0,[]] for r in report['widths'].values())
        finally:
            browser.close()
            (a.out/'controls.json').write_text(json.dumps(report,indent=2)+'\n')

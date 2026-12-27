"""Read selection state and photograph the same place in successive private builds."""
from qa_r1j_link import (Host, ThreadingHTTPServer, partial, Thread, sync_playwright,
                          shutil, Path, json, ready, change, digest, ROOT)
import sys
cases=json.loads((ROOT/'research/r1/twentyfourth/design.json').read_bytes())['challenge']
dates={'2127572':'1924-07-01','3029618':'1951-07-01','2010282':'1985-11-21',
       '3347227':'1892-10-21','1090084':'1924-07-01'}
hidden={'2127572','3029618','1090923','1084649','1090084','4538648','4625229','4538650'}


def run(root,out,stage):
    out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1380,'height':1060})
        errors=[]
        p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
        shots={}
        report=dict(browser=b.version,index=digest((root/'index.html').read_bytes()),shots=shots,errors=errors,areas={})
        def snap(label):
            p.screenshot(path=out/(label+'.jpg'),quality=92)
            shots[label]=digest((out/(label+'.jpg')).read_bytes())
        try:
            for slug,bins in cases.items():
                scene=json.loads((root/'review'/slug/'scene.json').read_bytes())
                p.goto(url+'?review='+slug)
                ready(p)
                p.select_option('#layer','inventory')
                ready(p)
                d=report['areas'][slug]=dict(extra=p.inner_text('#extra-count'),observations={})
                p.select_option('#layer','outline')
                ready(p)
                for bin_id in bins:
                    r=next(r for r in scene['records'] if r.get('bin')==bin_id and r['kind']!='historic')
                    day=dates.get(bin_id,'2026-01-01')
                    p.select_option('#choices',r['id'])
                    ready(p)
                    change(p,day)
                    source=1951 if day.startswith('1951') else 1924
                    p.click(f'[data-year="{source}"]')
                    ready(p)
                    el=p.locator('#review-scene')
                    shown=lambda: el.get_attribute('data-selection')
                    obs=d['observations'][bin_id]=dict(date=day,selection=shown(),detail=p.inner_text('#record'))
                    print(bin_id,day,shown(),flush=True)
                    p.eval_on_selector('#record','e=>e.scrollIntoView({block:"center"})')
                    snap(bin_id+'-early')
                    p.click('[data-year="2024"]')
                    ready(p)
                    change(p,'2026-12-26')
                    obs['snapshot']=shown()
                    p.eval_on_selector('#record','e=>e.scrollIntoView({block:"center"})')
                    snap(bin_id+'-late')
                    if stage!='before':
                        assert obs['selection']==('withheld' if bin_id in hidden|{'2010282'} else 'visible'),obs
                        assert obs['snapshot']=='visible'
                        change(p,'2026-12-27')
                        if bin_id in hidden:assert shown()=='withheld'
                change(p,'1951-07-01')
                change(p,'')
                d['cleared']=p.input_value('#study-date')
                if stage!='before':
                    assert d['cleared']=='1951-07-01' and p.inner_text('#date-error')
                    p.set_viewport_size({'width':390,'height':844})
                    p.eval_on_selector('#study-date','e=>e.scrollIntoView({block:"center"})')
                    snap(slug+'-narrow')
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    p.set_viewport_size({'width':1380,'height':1060})
                if stage=="final":
                    counts=json.loads((ROOT/'research/r1/twentyfourth/verification/revised.json').read_bytes())['counts']
                    assert d['extra'].startswith(str(scene['inventory']['total']-len(scene['records']))+' of ')
                    p.click('#counts summary')
                    d['filters']={}
                    for iso,expected in counts.items():
                        change(p,iso)
                        text=p.inner_text('#tally')
                        d['filters'][iso]=text
                        assert str(scene['inventory']['total'])+" records" in text
                        assert str(len(scene['records']))+" in comparison" in text
                        assert 'Date eligible · '+str(expected[slug].get('normal',0)) in text.splitlines() or 'normal' not in expected[slug]
                        assert p.inner_text('#notice').startswith(str(expected[slug].get('normal',0))+" candidate") or (
                            " image with " in p.inner_text('#notice') and
                            ('records. '+str(expected[slug].get('normal',0))+" candidate") in p.inner_text('#notice'))
                    p.eval_on_selector('#tally','e=>e.scrollIntoView({block:"center"})')
                    snap(slug+'-counts')
                    p.goto(url+'?reader=1&review='+slug)
                    p.wait_for_selector('#m-map[data-state=ready]')
                    bin_id={'charlotte_st':'2127572','eastern_pkwy':'3029618','union_square':'1090084','astoria_33_31':'4538648'}[slug]
                    p.fill('#m-search',bin_id)
                    p.select_option('#m-index',index=1)
                    d['map']=[]
                    for when,show in [('follow',False),('2026-12-26',True)]:
                        p.select_option('#m-date',when)
                        view=json.loads(p.get_attribute('#m-map','data-view'))
                        assert view['selected'] and view['visible']==show
                        assert view['count']==counts[view['date']][slug]['normal']
                        assert ('Different years' in p.inner_text('#m-status'))==show
                        d['map'].append(view)
                        snap(slug+'-map-'+when)
                assert not errors,errors
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            server.shutdown()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

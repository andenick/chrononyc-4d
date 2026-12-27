"""Private pilot controls. Read actual draw parameters and wait for a stable mesh inventory."""
from qa_r1z_pilots import Host,ThreadingHTTPServer,Thread,partial,digest,sync_playwright,shutil,Path,json,PROBE
import sys
from playwright.sync_api import TimeoutError as BrowserTimeout

STABLE="""() => {
 const c=document.querySelector('#viewport-canvas'), now=performance.now();
 const key=c.dataset.inventory;
 if(!key || c.dataset.idle!=='yes') {window.stable=null;return false;}
 if(window.stable?.key!==key)window.stable={key,since:now,count:0};
 return ++window.stable.count>=3 && now-window.stable.since>=300;
}"""

def run(root,out,stage):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    events={}
    report=dict(stage=stage,index=digest((root/'index.html').read_bytes()),errors=errors,events=events)
    manifest=json.loads((root/'data/pilots_manifest.json').read_bytes())
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        report['browser']=b.version
        def open_page():
            p=b.new_page(viewport=dict(width=1160,height=760))
            p.set_default_timeout(90000)
            p.add_init_script(PROBE.replace("uEraYear'","uEraYear uSnowCover uInspectAerial'"))
            p.on('console',lambda e:errors.append(e.text[:300]) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith((url,'data:','blob:')) else None)
            return p
        def start(slug):
            with p.expect_response('**/'+slug+'_buildings.geojson'):
                p.goto(url+'?pilot='+slug+'&audit=1')
            p.wait_for_selector('#aerial-status[data-state="ready"]')
        def slider(id,v):
            p.eval_on_selector('#'+id,"(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}",v)
        def save():
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        def capture(name,year,image,inspect=False,state='ready',stable=True):
            p.wait_for_selector('#aerial-status[data-state="'+state+'"]')
            if stable:
                p.evaluate('window.stable=null')
                p.wait_for_function(STABLE)
            p.evaluate("""async()=>{window.ground=null;window.observe=true;
                for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
                window.observe=false;
            }""")
            e=p.evaluate("""()=>{
                const a=document.querySelector('#aerial-status'),c=document.querySelector('#viewport-canvas'),
                 {left,top,width,height}=c.getBoundingClientRect(),i=document.querySelector('#inspect-aerial');
                return {label:a.textContent,state:a.dataset.state,meta:a.dataset,
                  year:+document.querySelector('#hud-year').textContent,
                  selected:+document.querySelector('[data-ortho].active').dataset.ortho,
                  inspect:i?.checked??false,disabled:i?.disabled??false,
                  inventory:c.dataset.inventory?JSON.parse(c.dataset.inventory):null,
                  idle:c.dataset.idle,frames:window.stable?.count,span:window.stable?performance.now()-window.stable.since:null,
                  left,top,width,height,ground:window.ground};
            }""")
            file=out/(name+'.jpg')
            p.screenshot(path=file,quality=95)
            events[name]=dict(**e,image=image,sha256=digest(file.read_bytes()))
            save()
            print(name,e['label'],len((e['inventory'] or {}).get('loaded',[])),flush=True)
            assert not errors,errors
            assert e['year']==year and e['inspect']==inspect
            if stable:
                assert e['idle']=='yes' and e['frames']>=3 and e['span']>=300
                assert p.evaluate("""()=>{let c=document.querySelector('#viewport-canvas');
                    return c.dataset.inventory===window.stable.key && c.dataset.idle==='yes'}""")
            assert bool(e['ground'])==(state=='ready')
            if state=='ready':
                assert int(e['meta']['image'])==image and bool(e['ground']['uInspectAerial'])==inspect
                if inspect:assert 'flight' in e['label'].lower()
            return e
        def mode(value):
            p.locator('#inspect-aerial').set_checked(value)
        try:
            if stage in ('old','delay'):
                p=open_page()
                held=[]
                p.route('**/meshes/*.glb',lambda r:held.append(r) if not held else r.continue_())
                start('charlotte_st')
                p.wait_for_timeout(500)
                assert held
                report['blocked']=held[0].request.url.split('/')[-1]
                if stage=='delay':
                    try:p.wait_for_function(STABLE,timeout=1800)
                    except BrowserTimeout:report['rejected']=True
                    else:raise AssertionError('premature mesh readiness')
                capture('delayed',1977,1951,stable=False)
                held[0].continue_()
                if stage=='old':p.wait_for_timeout(2200)
                capture('released',1977,1951,stable=stage=='delay')
                for w in [320,390]:
                    p.set_viewport_size(dict(width=w,height=760))
                    p.wait_for_timeout(500)
                    capture('width'+str(w),1977,1951,stable=stage=='delay')
                p.close()
                return
            # MATRIX
            if stage in ('matrix','reserve','winter'):
                for pilot in manifest['pilots']:
                    slug=pilot['pilot_slug']
                    tag='BX' if slug=='charlotte_st' else 'BK'
                    if stage!='matrix' and tag!='BK':continue
                    p=open_page()
                    start(slug)
                    cases=[(i['year'],i['ortho']) for i in pilot['era_presets']]+[(2026,1996)]
                    if stage=='winter':cases=cases[-2:]
                    if stage=='reserve':cases=cases[-1:]
                    for year,image in cases:
                        p.locator('#era-presets button').filter(has_text=str(year)).first.click()
                        p.click(f'[data-ortho="{image}"]')
                        if stage=='reserve':
                            p.mouse.move(381,366)
                            p.mouse.wheel(0,-100)
                            p.wait_for_timeout(800)
                        key=f'{tag}{year}-{image}'
                        original=capture(key,year,image)
                        mode(True)
                        isolated=capture(key+'-image',year,image,True)
                        mode(False)
                        restored=capture(key+'-return',year,image)
                        for data in [isolated,restored]:
                            assert data['inventory']==original['inventory']
                            for k in ('modelMatrix','viewMatrix','projectionMatrix'):
                                assert data['ground'][k]==original['ground'][k]
                        assert original['ground']==restored['ground']
                    p.close()
            elif stage in ('lens','both'):
                p=open_page()
                start('charlotte_st')
                p.locator('#era-presets button').filter(has_text='2026').first.click()
                p.click('[data-ortho="1951"]')
                slider('swipe-slider',50)
                inspect=stage=='both'
                if inspect:mode(True)
                a=capture('split',2026,1951,inspect)
                p.check('#toggle-loupe')
                c=capture('loupe',2026,1951,inspect)
                assert a['inventory']==c['inventory'] and a['ground']['viewMatrix']==c['ground']['viewMatrix']
                p.close()
            elif stage=='controls':
                p=open_page()
                p.route('**/ortho_1924_color.ktx2',lambda r:r.fulfill(body=b'bad',content_type='application/octet-stream'))
                p.route('**/ortho_1996_native.ktx2',lambda r:r.fulfill(body=b'bad',content_type='application/octet-stream'))
                p.route('**/charlotte_st_1996.png',lambda r:r.fulfill(body=b'bad',content_type='application/octet-stream'))
                start('charlotte_st')
                mode(True)
                p.click('[data-ortho="1924"]')
                e=capture('fallback',1977,1924,True)
                assert 'PNG' in e['label']
                p.click('[data-ortho="1996"]')
                capture('missing',1977,0,True,'error')
                p.unroute('**/ortho_1996_native.ktx2')
                p.unroute('**/charlotte_st_1996.png')
                p.click('[data-ortho="1996"]')
                capture('retry',1977,1996,True)
                p.click('[data-ortho="0"]')
                capture('off',1977,0,False,'hidden')
                p.click('[data-ortho="1951"]')
                mode(True)
                p.check('#shadow-study')
                capture('study',1977,0,False,'hidden')
                p.uncheck('#shadow-study')
                mode(True)
                with p.expect_response('**/eastern_pkwy_buildings.geojson'):p.click('#btn-pilot-b')
                capture('BK-switch',1941,1951)
                for w in [390,320]:
                    p.set_viewport_size(dict(width=w,height=760))
                    p.wait_for_timeout(450)
                    mode(True)
                    e=capture('BK-width'+str(w),1941,1951,True)
                    assert e['width']<=w
                    assert p.evaluate("""()=>{const r=document.querySelector('#aerial-status').getBoundingClientRect();
                        return r.left>=0 && r.right<=innerWidth && r.bottom<=document.querySelector('canvas#viewport-canvas').getBoundingClientRect().bottom}""")
                    mode(False)
                p.close()
            else:raise ValueError(stage)
        finally:
            save()
            b.close()
            server.shutdown()

if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

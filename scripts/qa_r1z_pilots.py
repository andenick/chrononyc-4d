"""Read WebGL ground draw state from the real private build without changing camera or shader."""
from qa_r1j_link import Host, ThreadingHTTPServer, Thread, partial, digest, sync_playwright, shutil, Path, json
import sys

PROBE="""(()=>{
  const proto=WebGL2RenderingContext.prototype, draw=proto.drawElements;
  proto.drawElements=function(mode,count,type,offset){
    if(window.observe && count===55296 && this.canvas.id==='viewport-canvas'){
      const program=this.getParameter(this.CURRENT_PROGRAM);
      const read=k=>{
        const loc=this.getUniformLocation(program,k);
        if(!loc)return null;
        const v=this.getUniform(program,loc);
        return ArrayBuffer.isView(v)?Array.from(v):v;
      }
      if(read('uPrimaryFlipY')!==null){
        const names='projectionMatrix modelMatrix viewMatrix uTerrainExag uDeltaMix uDeltaMin uDeltaMax uOpacity uPrimaryFlipY uColorizeMix uSwipePos uLoupeMode uCompareFlipY uStreetscapeMix uEraYear'.split(' ');
        window.ground=Object.fromEntries(names.map(k=>[k,read(k)]));
      }
    }
    return draw.apply(this,arguments);
  }
})()"""


# Instrumented diagnostics only. Restore the uniform even on a draw error.
SNOW_PROBE=PROBE.replace("uEraYear'", "uEraYear uSnowCover uRainWetness uAutumnLeaf uNightFactor uSunDir uSunColor'").replace(
    "window.observe && count", "count").replace(
    "window.ground=Object.fromEntries(names.map(k=>[k,read(k)]));","""
        const state=Object.fromEntries(names.map(k=>[k,read(k)]));
        const loc=this.getUniformLocation(program,'uSnowCover');
        try {
          if(window.disableGroundSnow)this.uniform1f(loc,0);
          if(window.observe)window.ground={...state,drawSnow:read('uSnowCover')};
          return draw.apply(this, arguments);
        } finally {
          if(window.disableGroundSnow)this.uniform1f(loc,state.uSnowCover);
        }""")


def run(root,out,stage):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    before=stage=='before'
    events={}
    manifest=json.loads((root/'data/pilots_manifest.json').read_bytes())
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        def open_page():
            p=b.new_page(viewport=dict(width=1160,height=760))
            p.set_default_timeout(90000)
            p.add_init_script(SNOW_PROBE if stage=='snow' else PROBE)
            p.on('console',lambda e:errors.append(e.text[:300]) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith((url,'data:','blob:')) else None)
            return p
        def start(slug):
            with p.expect_response('**/'+slug+'_buildings.geojson'):
                p.goto(url+'?pilot='+slug)
            p.wait_for_selector('#era-presets button')
        def slider(id,v):
            p.eval_on_selector('#'+id,"(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}",v)
        def capture(name,year,image,state='ready'):
            if not before:p.wait_for_selector('#aerial-status[data-state="'+state+'"]')
            p.evaluate("""async()=>{window.ground=null;window.observe=true;
                for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
                window.observe=false;
            }""")
            event=p.evaluate("""()=>{
                const a=document.querySelector('#aerial-status'),c=document.querySelector('#viewport-canvas'),
                 {left,top,width,height}=c.getBoundingClientRect();
                return {label:a?.textContent??'',state:a?.dataset.state,meta:a?.dataset,
                  year:+document.querySelector('#hud-year').textContent,
                  selected:+document.querySelector('[data-ortho].active').dataset.ortho,
                  left,top,width,height,ground:window.ground};
            }""")
            file=out/(name+'.jpg')
            p.screenshot(path=file,quality=95)
            events[name]=dict(**event,image=image,sha256=digest(file.read_bytes()))
            print(name,event['label'],event['year'],event['selected'],bool(event['ground']),flush=True)
            assert event['year']==year
            if not before:
                assert bool(event['ground'])==(state=='ready')
                if state=='ready':
                    assert str(image) in event['label'] and int(event['meta']['image'])==image
                    assert abs(event['ground']['uColorizeMix']-int(p.input_value('#colorize-slider'))/100)<.001
            assert not errors,errors
        try:
            if stage=='snow':
                p=open_page()
                start('eastern_pkwy')
                p.locator('#era-presets button').filter(has_text='2026').first.click()
                for image in [2024,1996]:
                    p.click(f'[data-ortho="{image}"]')
                    first=None
                    for mode in ['original','diagnostic','restore']:
                        off=mode=='diagnostic'
                        p.evaluate('(v)=>{window.disableGroundSnow=v}',off)
                        name=f'BK2026-{image}-{mode}'
                        capture(name,2026,image)
                        g=events[name]['ground'].copy()
                        assert g['uSnowCover']>0 and g.pop('drawSnow')==(0 if off else g['uSnowCover'])
                        if first is None:first=g
                        assert first==g
                p.close()
                return
            if stage=='lens':
                p=open_page()
                start('charlotte_st')
                p.get_by_text('2026 Modern',exact=True).click()
                p.click('[data-ortho="1951"]')
                slider('swipe-slider',50)
                capture('split',2026,1951)
                p.check('#toggle-loupe')
                capture('loupe',2026,1951)
                p.close()
                return
            if stage=='paired':
                p=open_page()
                start('eastern_pkwy')
                for year,image,summer in [(1924,1924,False),(1941,1951,False),(1961,1951,False),
                    (2026,2024,False),(2026,1996,False),(2026,2024,True),(2026,1996,True)]:
                    p.locator('#era-presets button').filter(has_text=str(year)).first.click()
                    if summer:slider('doy-slider',175)
                    p.click(f'[data-ortho="{image}"]')
                    name='BK'+str(year)+'-'+str(image)+('-summer' if summer else '')
                    capture(name,year,image)
                    p.click('[data-ortho="0"]')
                    capture(name+'-blank',year,0,'hidden')
                    p.click(f'[data-ortho="{image}"]')
                    capture(name+'-repeat',year,image)
                p.close()
                return
            for pilot in manifest['pilots']:
                slug=pilot['pilot_slug']
                bx=slug=='charlotte_st'
                tag='BX' if bx else 'BK'
                p=open_page()
                start(slug)
                for preset in pilot['era_presets']:
                    year=preset['year']
                    if before and year not in [1940,1977,1856]:continue
                    p.get_by_text(preset['label'],exact=True).click()
                    capture(tag+str(year),year,preset['ortho'])
                if not before:
                    if not bx:
                        p.click('[data-ortho="1996"]')
                        capture(tag+'1996',2026,1996)
                    else:
                        p.click('[data-ortho="1951"]')
                        slider('swipe-slider',50)
                        capture('split',2026,1951)
                        slider('swipe-slider',0)
                        capture('only',2026,2024)
                        p.check('#toggle-loupe')
                        capture('loupe',2026,1951)
                        p.uncheck('#toggle-loupe')
                        slider('swipe-slider',100)
                        p.click('[data-ortho="0"]')
                        capture('off',2026,0,'hidden')
                        p.click('[data-ortho="1951"]')
                        slider('ortho-opacity',1)
                        capture('low',2026,0,'hidden')
                        slider('ortho-opacity',96)
                        p.check('#shadow-study')
                        capture('study',2026,0,'hidden')
                p.close()
            p=open_page()
            slug='charlotte_st'
            def bad(r):r.fulfill(body=b'bad',content_type='application/octet-stream')
            if stage=='b':
                blocked=[]
                pattern='**/ortho_1924_bw.ktx2'
                p.route(pattern,lambda r:blocked.append(r))
                start(slug)
                with p.expect_request(pattern):
                    p.click('[data-ortho="1924"]')
                p.wait_for_selector('#aerial-status[data-state=loading]')
                capture('held',1977,0,'loading')
                p.click('[data-ortho="1996"]')
                p.wait_for_selector('#aerial-status[data-image="1996"]')
                with p.expect_response('**/ortho_1924_color.ktx2'):
                    blocked[0].continue_()
                p.wait_for_timeout(700)
                capture('late',1977,1996)
                p.close()
                p=open_page()
            p.route('**/ortho_1924_color.ktx2',bad)
            p.route('**/ortho_1996_native.ktx2',bad)
            p.route('**/charlotte_st_1996.png',bad)
            start(slug)
            slider('colorize-slider',100)
            with p.expect_response('**/charlotte_st_1924.png'):
                p.click('[data-ortho="1924"]')
            capture('fallback',1977,1924)
            p.click('[data-ortho="1996"]')
            capture('broken',1977,0,'error')
            if stage=='b':
                p.unroute('**/ortho_1996_native.ktx2')
                p.unroute('**/charlotte_st_1996.png')
                p.click('[data-ortho="1996"]')
                capture('retry',1977,1996)
            p.close()
        finally:
            (out/'report.json').write_text(json.dumps(dict(stage=stage,browser=b.version,index=digest((root/'index.html').read_bytes()),
                            errors=errors,events=events),indent=2)+'\n')
            b.close()
            server.shutdown()


if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

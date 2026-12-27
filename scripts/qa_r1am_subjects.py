"""Measure ordinary and diagnostic passes on the private, unmodified WebGL app."""
from pathlib import Path
import sys,json
from qa_r1af_pairs import (Host,ThreadingHTTPServer,partial,Thread,digest,
                            sync_playwright,shutil,STABLE,b64decode)
from qa_r1al_ground import COUNT, METER
from r1_pilots_bounds import arrays, ZONES

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtyninth'
PLAN=json.loads((DATA/'design.json').read_bytes())


def signatures(site,area):
    # Match raw positions to actual GLBs. Reject ambiguous signatures across buildings.
    subjects={v['uid'] for v in PLAN['views'] if v['area']==area}
    table={}
    paths=(site/'tilesets'/ZONES[area]/'meshes').glob('*.glb')
    for path in paths:
        for xyz,_,_ in arrays(path.read_bytes()):
            buf=xyz.tobytes()
            sig=2166136261
            for x in buf:
                sig=((sig^x)*16777619)&0xffffffff
            key=f'{len(buf)}-{sig}'
            if key in table and table[key]!=path.stem and subjects.intersection({path.stem,table[key]}):
                raise ValueError('Indistinguishable primitive')
            table[key]=path.stem
    return {k:v for k,v in table.items() if v in subjects}


# In the browser only, read the bound position buffer once per object. Keep original
# depth/discard operations, recolor target red, other buildings blue, terrain green.
INIT=r"""
 const names=new WeakMap();
 function target(ctx,program) {
    const loc=ctx.getAttribLocation(program,'position');
    if(loc<0)return null;
    const buffer=ctx.getVertexAttrib(loc,ctx.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING);
    if(!buffer)return null;
    if(!names.has(buffer)){
      const prev=ctx.getParameter(ctx.ARRAY_BUFFER_BINDING);
      ctx.bindBuffer(ctx.ARRAY_BUFFER,buffer);
      try{
        const n=ctx.getBufferParameter(ctx.ARRAY_BUFFER,ctx.BUFFER_SIZE);
        const bytes=new Uint8Array(n);
        ctx.getBufferSubData(ctx.ARRAY_BUFFER,0,bytes);
        let sig=2166136261;
        for(let x of bytes)sig=Math.imul(sig^x,16777619);
        names.set(buffer,window.signature[n+'-'+(sig>>>0)]||null);
      } finally {ctx.bindBuffer(ctx.ARRAY_BUFFER,prev);}
    }
    return names.get(buffer);
 }
"""
DRAW=r"""
     if(window.steps)window.submits++;
     if(mode==='isolated'||mode==='coded'){
        const selected=loc.uR1Bits && !loc.uR1Test && target(this,program)===window.subject;
        if(mode==='isolated'&&!selected)return;
        if(selected)window.hits++;
        if(loc.uR1Mask)change('uR1Mask','uniform1i',selected?3:1);
        return draw.apply(this,args);
     }
"""
PROBE=COUNT.replace('const programs=new WeakMap();',INIT+'const programs=new WeakMap();').replace(
    'gl_FragColor=uR1Mask==1?', 'gl_FragColor=uR1Mask==3?vec4(1.,0.,0.,1.):uR1Mask==1?').replace(
    's>=.70?vec4(1.,0.,0.,1.):vec4(0.,0.,1.,1.)','vec4(0.,0.,1.,1.)').replace(
    'const bits=7;',DRAW+'const bits=7;')
assert 'uR1Mask==3?' in PROBE and DRAW in PROBE
# Install request callbacks after the renderer has queued its own next frame.
SHOT=METER.replace('for(let j=0;j<3;j++)await new Promise(requestAnimationFrame);',"""
  window.steps=[];window.submits=0;window.hits=0;
  for(let i=0;i<3;i++){
    await new Promise(requestAnimationFrame);
    window.steps.push(window.submits);window.submits=0;
  }""").replace('left:0,top:0,',"""left:0,top:0,draws:window.steps,hits:window.hits,
  panels:[...document.querySelectorAll('.viewport-wrap .hud-top,.viewport-wrap .hud-legend,.viewport-wrap #context-banner')]
    .map(e=>e.getBoundingClientRect()).filter(t=>t.width&&t.height)
    .map(t=>[t.x-r.x,t.y-r.y,t.right-r.x,t.bottom-r.y]),""")
assert 'window.steps=[]' in SHOT


def dates(p,area,slider,key,settle,result,save,out):
    """Check held years when the raw GLB could already be eligible."""
    p.click('[data-ortho="1924"]')
    p.wait_for_selector('#aerial-status[data-state=ready][data-image="1924"]')
    def snap(label,year,drawn,held):
        settle()
        p.locator(selector).evaluate("e=>e.scrollIntoView({block:'center'})")
        state=p.evaluate("""()=>{const c=document.querySelector('#viewport-canvas');return {
            records:+document.querySelector('#hud-year').textContent,
            mosaic:+document.querySelector('#aerial-status').dataset.image,
            coverage:JSON.parse(c.dataset.coverage),inventory:JSON.parse(c.dataset.inventory),
            message:document.querySelector('#subject-status').innerText}}""")
        name=code+'-'+label
        state['sha256']=digest(p.screenshot(path=out/(name+'.jpg'),quality=90))
        state['disabled']=p.is_disabled(selector)
        result.setdefault('frames',{})[name]=state
        print(name,state['records'],state['disabled'],state['message'][:52],flush=True)
        save()
        assert state['records']==year and state['mosaic']==1924
        assert state['disabled']==held and p.is_disabled('#subject-reverse')==held
        assert (uid in state['inventory']['attached'])!=held
        assert (uid in state['coverage']['drawn'])==drawn and not result['errors']
    for view in PLAN['views']:
        if view['area']!=area:continue
        uid=view['uid']
        code=uid.split('_')[-1]
        selector=f'[data-frame="{uid}"]'
        year={'1892':1902,'2009865':1921,'2010282':1986}[code]
        slider('era',year)
        key(selector)
        snap('first',year,True,False)
        slider('era',year-1)
        snap('previous',year-1,False,True)
        slider('era',year)
        snap('again',year,True,False)
        p.check('#inspect-aerial')
        snap('image',year,False,False)
        p.uncheck('#inspect-aerial')
        snap('restore',year,True,False)
        key('#subject-back')


def run(site,out,area,width,prior=False,boundaries=False):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    result=dict(index=digest((site/'index.html').read_bytes()),area=area,width=width,prior=prior,
                errors=errors,events={},passed=False)
    def save():
        (out/'report.json').write_text(json.dumps(result,indent=1)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{host.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
            args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            p=b.new_page(viewport=dict(width=width,height=672 if width==1034 else 844),reduced_motion='reduce')
            p.set_default_timeout(180000)
            p.add_init_script('window.signature='+json.dumps(signatures(site,area))+';\n'+PROBE)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text[:220]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
            p.goto(url+'?pilot='+area+'&audit=1')
            p.wait_for_selector('#aerial-status[data-state=ready]')
            def settle():
                p.evaluate("()=>{window.stable=null;window.testMode='all'}")
                p.wait_for_function(STABLE)
            def slider(id,n):
                p.eval_on_selector('#'+id+'-slider',"(e,n)=>{e.value=n;e.dispatchEvent(new Event('input',{bubbles:true}))}",n)
            def key(selector):
                p.focus(selector)
                p.keyboard.press('Enter')
            def frame(name,mode='all'):
                rec=p.evaluate(SHOT,mode)
                png=b64decode(rec.pop('buffer'))
                (out/(name+'.png')).write_bytes(png)
                rec.update(sha256=digest(png),mode=mode,uid=view['uid'])
                if mode=='all':
                    rec['page']=digest(p.screenshot(path=out/(name+'.jpg'),quality=90))
                result['events'][name]=rec
                print(name,rec['hits'],rec['draws'],rec['stats'],flush=True)
                save()
                assert not errors and rec['idle']=='yes' and rec['image']==1996 and rec['year']==2026
            slider('era',2026)
            slider('doy',116)
            slider('hour',13)
            p.click('[data-ortho="1996"]')
            p.wait_for_selector('#aerial-status[data-state=ready][data-image="1996"]')
            settle()
            if boundaries:
                dates(p,area,slider,key,settle,result,save,out)
                result['passed']=not errors
                return
            if prior:
                key('#above-ground')
                settle()
            for view in PLAN['views']:
                if view['area']!=area:continue
                uid=view['uid']
                p.evaluate("uid=>{window.subject=uid}",uid)
                short=uid.split('_')[-1]
                if not prior:
                    selector=f'[data-frame="{uid}"]'
                    slider('era',{'1892':1891,'2009865':1920,'2010282':1984}[short])
                    assert p.is_disabled(selector)
                    slider('era',2026)
                    settle()
                    frame(short+'-start')
                for side in (['control'] if prior else ['first','other']):
                    if not prior:
                        key(selector if side=='first' else '#subject-reverse')
                        settle()
                    name=short+'-'+side
                    frame(name)
                    frame(name+'-coded','coded')
                    frame(name+'-isolated','isolated')
                    frame(name+'-repeat','repeat')
                    assert result['events'][name+'-coded']['hits']>0
                if not prior:
                    key('#subject-back')
                    settle()
                    frame(short+'-back')
            result['passed']=not errors
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]),'--prior' in sys.argv,'--dates' in sys.argv)

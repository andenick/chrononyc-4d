"""Private winter diagnostics. Diagnostic shader branches exist only in this browser context."""
from qa_r1aa import (Host, ThreadingHTTPServer, Thread, partial, digest, sync_playwright,
                     shutil, Path, json, STABLE)
import sys

PROBE=r"""(()=>{
 const gl=WebGL2RenderingContext.prototype;
 const source=gl.shaderSource;
 window.testMode="normal";
 window.instrumented=0;
 gl.shaderSource=function(shader,text){
   if(text.includes("uniform bool uInspectAerial;") && text.includes("procRgb *= sunLit;")){
     text=text.replace("uniform bool uInspectAerial;","uniform int uR1Test; uniform bool uInspectAerial;")
       .replace("procRgb *= sunLit;","if (uR1Test!=3) procRgb *= sunLit;")
       .replace("vec4(procRgb, uOpacity)","vec4(uR1Test==1?vec3(0.):uR1Test==2?vec3(1.):procRgb, uOpacity)");
     window.instrumented++;
   }
   return source.call(this,shader,text);
 };
 const programs=new WeakMap();
 function get(ctx,program){
   if(programs.has(program))return programs.get(program);
   const names='projectionMatrix modelMatrix viewMatrix uTerrainExag uDeltaMix uDeltaMin uDeltaMax uOpacity uPrimaryFlipY uColorizeMix uSwipePos uLoupeMode uCompareFlipY uStreetscapeMix uEraYear uSnowCover uRainWetness uNightFactor uSunDir uInspectAerial uR1Test fogDensity'.split(' ');
   const loc=Object.fromEntries(names.map(k=>[k,ctx.getUniformLocation(program,k)]));
   programs.set(program,loc);
   return loc;
 }
 for (const method of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){
   const draw=gl[method];
   gl[method]=function(...args){
     const mode=window.testMode;
     if(this.canvas.id!=='viewport-canvas'||this.getParameter(this.DRAW_FRAMEBUFFER_BINDING))
       return draw.apply(this,args);
     const program=this.getParameter(this.CURRENT_PROGRAM),loc=get(this,program);
     const saved=[];
     const read=k=>{
       const value=this.getUniform(program,loc[k]);
       return ArrayBuffer.isView(value)?Array.from(value):value;
     };
     const change=(k,fn,v)=>{
       saved.push([loc[k],fn,read(k)]);
       this[fn](loc[k],v);
     };
     try {
       if(loc.fogDensity&&mode==='fogOff'){
         change('fogDensity','uniform1f',0);
         window.fogDraws++;
       }
       if(loc.uR1Test){
         if(mode==='blank')return;
         if(mode==='black'||mode==='white')change('uR1Test','uniform1i',mode==='black'?1:2);
         if(mode==='unlit'||mode==='both')change('uR1Test','uniform1i',3);
         if(mode==='snowOff'||mode==='both')change('uSnowCover','uniform1f',0);
         if(mode==='streetsOff')change('uStreetscapeMix','uniform1f',0);
         if(mode==='photoWithModels')change('uInspectAerial','uniform1i',1);
         window.ground=Object.fromEntries(Object.keys(loc).filter(k=>loc[k]).map(k=>[k,read(k)]));
       }
       return draw.apply(this,args);
     } finally {
       for(const [where,fn,v] of saved)this[fn](where,v);
     }
   };
 }
})()"""

MODES=['normal','black','white','blank','snowOff','unlit','both','streetsOff','fogOff',
       'photoWithModels','repeat','image']


def run(root,out,groups):
    out.mkdir(parents=True,exist_ok=True)
    results=dict(index=digest((root/'index.html').read_bytes()),errors=[],events={},stage='diagnostic')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        def save():
            (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
        try:
            for group in groups:
                area='charlotte_st' if group=='BX' else 'eastern_pkwy'
                year=1996 if group in ('BK96','BKnew') else 2024
                p=b.new_page(viewport=dict(width=1160,height=760))
                p.add_init_script(PROBE)
                p.set_default_timeout(90000)
                errors=results['errors']
                p.on('console',lambda r:errors.append(r.text[:240]) if r.type=='error' else None)
                p.on('pageerror',lambda r:errors.append(str(r)))
                p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:','blob:')) else None)
                p.goto(url+'?pilot='+area+'&audit=1')
                p.wait_for_selector('#aerial-status[data-state=ready]')
                p.locator('#era-presets button').filter(has_text='2026').first.click()
                p.click(f'[data-ortho="{year}"]')
                p.wait_for_selector(f'#aerial-status[data-state=ready][data-image="{year}"]')
                if group=='BKnew':
                    p.mouse.move(357,392)
                    p.mouse.wheel(0,173)
                    p.wait_for_timeout(1500)
                p.wait_for_function(STABLE)
                for mode in MODES:
                    if mode=='image':p.locator('#inspect-aerial').set_checked(True)
                    rec=p.evaluate("""async mode=>{
                      window.testMode=mode;window.ground=null;window.fogDraws=0;
                      for(let j=0;j<3;j++)await new Promise(requestAnimationFrame);
                      const c=document.querySelector('#viewport-canvas'),r=c.getBoundingClientRect();
                      return {left:r.x,top:r.y,width:r.width,height:r.height,ground:window.ground,
                        idle:c.dataset.idle,inventory:JSON.parse(c.dataset.inventory),fog:window.fogDraws,
                        year:Number(document.querySelector('#hud-year').textContent),instrumented:window.instrumented};
                    }""",mode)
                    key=group+'-'+mode
                    path=out/(key+'.jpg')
                    p.screenshot(path=path,quality=95)
                    results['events'][key]=dict(**rec,image=year,area=area,sha256=digest(path.read_bytes()))
                    save()
                    print(key,rec['idle'],rec['instrumented'],rec['fog'],flush=True)
                    assert not errors and rec['instrumented'] and rec['year']==2026 and rec['idle']=='yes'
                    assert (rec['ground'] is None)==(mode=='blank')
                    if mode=='normal':base=rec
                    assert rec['inventory']==base['inventory']
                    if mode!='blank':
                        for k in ('projectionMatrix','viewMatrix','modelMatrix'):
                            assert rec['ground'][k]==base['ground'][k]
                    if mode=='repeat':assert rec['ground']==base['ground']
                p.close()
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])

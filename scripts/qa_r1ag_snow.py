"""Browser-only snow factorial. No scene parameters or assets are written."""
from pathlib import Path
import sys
import json
from qa_r1af_pairs import (PROBE, SNAP, Host, ThreadingHTTPServer, partial, Thread,
                            sync_playwright, STABLE, digest, b64decode, shutil, setup)

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtythird'
RUNS={'deep':(32,1996),'light':(45,1996),'reserve':(45,2024)}
# Bit 0 terrain, bit 1 upward-facing mesh fragments, bit 2 remainder.
MODES=['none','ground','up','groundUp','other','groundOther','models','all']
PASSES=['all','tag','slope',*MODES[:-1],'repeat','image']
CODE=r"""
   const terrain=text.includes('uniform int uR1Test;');
   const mesh=text.includes('uniform float uSnowCover;') && text.includes('varying vec3 vChronoWorldNormal;');
   if((terrain || mesh) && this.getShaderParameter(shader,this.SHADER_TYPE)===this.FRAGMENT_SHADER){
     if(mesh){
       const marker='float snowUp = smoothstep';
       if(!text.includes(marker))throw Error("Missing diffuse snow");
       text=text.replace(marker,
         'float factorSnow = ((uR1Bits & (normalize(vChronoWorldNormal).y>=.70 ? 2 : 4))!=0) ? uSnowCover : 0.0; '+marker)
         .replace('vChronoWorldNormal.y) * uSnowCover;','vChronoWorldNormal.y) * factorSnow;')
         .replace('0.92, uSnowCover * smoothstep','0.92, factorSnow * smoothstep');
       if(!text.includes('0.92, factorSnow * smoothstep') || !text.includes(') * factorSnow;'))
         throw Error("Building snow not intercepted");
     }
     const body=terrain?'gl_FragColor=vec4(0.,1.,0.,1.);':
       'vec3 n=cross(dFdx(vChronoWorldPos),dFdy(vChronoWorldPos));'+
       'float g=abs(n.y)/max(length(n),1e-12);float s=normalize(vChronoWorldNormal).y;'+
       'gl_FragColor=uR1Mask==1?(s>=.70?vec4(1.,0.,0.,1.):vec4(0.,0.,1.,1.)):vec4(g,max(s,0.),1.,1.);';
     text=text.replace(/void\s+main\s*\(\s*(?:void)?\s*\)/,
       'uniform int uR1Bits; uniform int uR1Mask; void originalFragment()');
     text+='\nvoid main(){originalFragment();if(uR1Mask>0){'+body+'}}\n';
   }
"""
DRAW=r"""
       const bits=window.r1Masks[mode]??7;
       if(loc.uR1Bits){
         change('uR1Bits','uniform1i',bits);
         window.tagDraws++;
       }
       if(loc.uR1Mask)change('uR1Mask','uniform1i',mode==='tag'?1:mode==='slope'?2:0);
       if(loc.uR1Test){
         if(!(bits&1))change('uSnowCover','uniform1f',0);
"""
TEST=("window.r1Masks="+json.dumps({k:i for i,k in enumerate(MODES)})+";\n"+
      PROBE.replace('return source.call',CODE+'   return source.call')
           .replace('uR1Test fogDensity','uR1Test uR1Bits uR1Mask fogDensity')
           .replace('if(loc.uR1Test){',DRAW))


def capture(root,out,*,probe=TEST,runs=RUNS,passes=PASSES,drag=(430,385),levels=None,snapshot=SNAP,expected_index=None,before_group=None):
    index=digest((root/'index.html').read_bytes())
    if index!=(expected_index or json.loads((DATA/'design.json').read_bytes())['index']):
        raise ValueError('Unrecognized pilot build')
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    report=dict(index=index,errors=errors,events={},passed=False)
    def save():
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{host.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        report['browser']=b.version
        p=b.new_page(viewport=dict(width=1160,height=760),reduced_motion='reduce')
        p.add_init_script(probe)
        p.set_default_timeout(180000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text[:600]) if e.type=='error' else None)
        p.on('request',lambda r:errors.append(r.url[:150]) if not r.url.startswith((url,'data:','blob:')) else None)
        try:
            setup(p,url,'BK')
            for group,(day,year) in runs.items():
                inspect=p.locator('#inspect-aerial')
                inspect.uncheck()
                if p.get_attribute('#aerial-status','data-image')!=str(year):
                    p.click(f'[data-ortho="{year}"]')
                    p.wait_for_selector(f'#aerial-status[data-state=ready][data-image="{year}"]')
                if group=='reserve':
                    # Damp the drag fully while displaying only the ground layer.
                    inspect.check()
                    p.mouse.move(368,394)
                    p.mouse.down()
                    p.mouse.move(*drag)
                    p.mouse.up()
                    p.evaluate("""async()=>{
                      let prev='',same=0;
                      for(let i=1;i<=500;i++){
                        await new Promise(requestAnimationFrame);
                        const state=JSON.stringify(window.ground.viewMatrix);
                        same=(prev===state)?same+1:0;
                        prev=state;
                        if(i>=260&&same>=20)return;
                      }
                      throw Error("Orbit still moving");
                    }""")
                    inspect.uncheck()
                p.evaluate("""day=>{
                    for(const [id,v] of [['doy-slider',day],['hour-slider',12]]){
                      const i=document.getElementById(id);i.value=v;
                      i.dispatchEvent(new Event('input',{bubbles:true}));
                    }
                    window.stable=null;
                }""",day)
                p.wait_for_function(STABLE)
                if before_group:
                    report.setdefault('controls',{})[group]=before_group(p,out,group)
                    save()
                for mode in passes:
                    if mode=='image':
                        inspect.check()
                    key=group+'-'+mode
                    event=p.evaluate(snapshot,mode)
                    if levels is not None:
                        event['probeCover']=levels.get(mode)
                        if mode in levels:
                            assert abs(event['ground']['uSnowCover']-levels[mode])<1e-6
                    png=b64decode(event.pop('buffer'))
                    (out/(key+'.png')).write_bytes(png)
                    if mode in ('all','none','image','tag'):
                        event['page']=digest(p.screenshot(path=out/(key+'.jpg'),quality=93))
                    event.update(area='eastern_pkwy',sha256=digest(png))
                    report['events'][key]=event
                    save()
                    print(key,event['tagDraws'],event['image'],event['weather'],flush=True)
                    assert not errors,errors
                    assert event['idle']=='yes' and event['clock']=='12:00'
                    assert event['year']==2026 and event['image']==year and event['ground']
                    assert (event['tagDraws']>0)==(mode!='image')
                    ref=report['events'][group+'-all']
                    assert event['inventory']==ref['inventory']
                    for k in ('projectionMatrix','modelMatrix','viewMatrix'):
                        assert event['ground'][k]==ref['ground'][k]
            report['passed']=True
        finally:
            save()
            b.close()


if __name__=='__main__':
    capture(*map(Path,sys.argv[1:]))

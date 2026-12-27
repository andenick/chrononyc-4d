"""Private paired season and fragment visibility experiments on a built tree."""
from base64 import b64decode
from pathlib import Path
import json
import sys
from qa_r1ae_winter import (Host, ThreadingHTTPServer, partial, Thread, digest,
                            sync_playwright, shutil, STABLE, PROBE)

# Preserve native fragment discard, depth and draw order. Override only the final
# color of the two tagged materials during one test draw. Other pixels stay unknown.
HOOK = r"""
   const ground=text.includes('uniform int uR1Test;');
   const historic=text.includes('uniform float uSnowCover;') && text.includes('varying vec3 vChronoWorldNormal;');
   if ((ground || historic) && this.getShaderParameter(shader,this.SHADER_TYPE)===this.FRAGMENT_SHADER) {
      const body=ground?'vec3(0.,1.,0.)':'(normalize(vChronoWorldNormal).y>=.70?vec3(1.,0.,0.):vec3(0.,0.,1.))';
      text=text.replace(/void\s+main\s*\(\s*(?:void)?\s*\)/,
        'uniform bool uR1Tag; void originalFragment()');
      text+='\nvoid main(){originalFragment();if(uR1Tag) gl_FragColor=vec4('+body+',1.);}\n';
   }
"""
TEST = PROBE.replace("return source.call", HOOK+"   return source.call").replace(
    "uR1Test fogDensity","uR1Test uR1Tag fogDensity").replace(
    "if(loc.uR1Test){", """if(loc.uR1Tag && mode==='tag'){
         change('uR1Tag','uniform1i',1);
         if(!loc.uR1Test)window.tagDraws++;
       }
       if(loc.uR1Test){""")

MODES=['normal','tag','black','white','blank','snowOff','photoWithModels','repeat','image']
SITES={'BK':('eastern_pkwy',1996),'BX':('charlotte_st',1996),'reserve':('charlotte_st',2024)}
MOVES={'feb':(32,'02-01'),'oct':(278,'10-05')}


def setup(p, url, site):
    area,year=SITES[site]
    p.goto(url+'?pilot='+area+'&audit=1')
    p.wait_for_selector('#aerial-status[data-state=ready]')
    p.locator('#era-presets button').filter(has_text='2026').first.click()
    p.click(f'[data-ortho="{year}"]')
    p.wait_for_selector(f'#aerial-status[data-state=ready][data-image="{year}"]')
    if site=='reserve':
        p.mouse.move(371,411)
        p.mouse.wheel(0,-139)
        p.wait_for_timeout(1500)
    p.wait_for_function(STABLE)


def clock(p,month):
    doy,label=MOVES[month]
    p.evaluate("""doy=>{
       for(const [id,v] of [['doy-slider',doy],['hour-slider',12]]){
         const input=document.getElementById(id);input.value=v;
         input.dispatchEvent(new Event('input',{bubbles:true}));
       }
       window.stable=null;
    }""",doy)
    p.wait_for_function(STABLE)
    assert p.inner_text('#doy-readout')==label and p.inner_text('#hour-readout')=='12:00'


SNAP="""async mode=>{
  window.testMode=mode;window.ground=null;window.tagDraws=0;
  for(let j=0;j<3;j++)await new Promise(requestAnimationFrame);
  const el=id=>document.getElementById(id), c=el('viewport-canvas'), r=c.getBoundingClientRect();
  return {left:0,top:0,width:c.width,height:c.height,css:[r.x,r.y,r.width,r.height],
    ground:window.ground,idle:c.dataset.idle,inventory:JSON.parse(c.dataset.inventory),
    year:+el('hud-year').textContent,image:+el('aerial-status').dataset.image,
    tagDraws:window.tagDraws,weather:el('hud-weather').textContent,details:el('weather-details').textContent,
    sun:el('sun-reading').textContent,clock:el('hour-readout').textContent,stats:el('hud-tiles-stats').textContent,
    buffer:c.toDataURL('image/png').split(',')[1]};
}"""


def run(root,out,groups):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    results=dict(index=digest((root/'index.html').read_bytes()),errors=errors,events={},passed=False)
    def save():
        (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as srv,sync_playwright() as pw:
        Thread(target=srv.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{srv.server_port}/'
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        results['browser']=browser.version
        try:
            for site in groups:
                p=browser.new_page(viewport=dict(width=1160,height=760),reduced_motion='reduce')
                p.add_init_script(TEST)
                p.set_default_timeout(120000)
                p.on('console',lambda r:errors.append(r.text[:500]) if r.type=='error' else None)
                p.on('pageerror',lambda r:errors.append(str(r)))
                p.on('request',lambda r:errors.append(r.url[:160]) if not r.url.startswith((url,'data:','blob:')) else None)
                camera=None
                setup(p,url,site)
                for month in MOVES:
                    p.locator('#inspect-aerial').set_checked(False)
                    clock(p,month)
                    for mode in MODES:
                        if mode=='image':
                            p.locator('#inspect-aerial').set_checked(True)
                        rec=p.evaluate(SNAP,mode)
                        key=site+'-'+month+'-'+mode
                        buf=b64decode(rec.pop('buffer'))
                        (out/(key+'.png')).write_bytes(buf)
                        if mode in ('normal','image','tag','photoWithModels'):
                            rec['page']=digest(p.screenshot(path=out/(key+'.jpg'),quality=92))
                        rec['area']=SITES[site][0]
                        rec['sha256']=digest(buf)
                        results['events'][key]=rec
                        save()
                        print(key,rec['idle'],rec['tagDraws'],rec['weather'][:90],flush=True)
                        assert not errors, errors
                        assert rec['year']==2026 and rec['image']==SITES[site][1] and rec['idle']=='yes'
                        assert '2026-'+MOVES[month][1] in rec['weather']
                        assert bool(rec['ground'])==(mode!='blank')
                        if mode=='normal':
                            base=rec
                        if mode=='tag':
                            assert rec['tagDraws']>0
                        assert rec['inventory']==base['inventory']
                        if rec['ground']:
                            ck=[rec['ground'][k] for k in ('projectionMatrix','viewMatrix','modelMatrix')]
                            if camera is None:
                                camera=ck
                            assert ck==camera
                        if mode=='repeat':
                            assert rec['ground']==base['ground']
                p.close()
            results['passed']=True
        finally:
            save()
            browser.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:] or list(SITES))

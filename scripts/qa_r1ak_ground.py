"""Two fixed poses and a round trip through the detailed pilot's camera controls."""
from pathlib import Path
import json,sys
from hashlib import sha256
from qa_r1ai_surface import TEST,SNAP,capture
from qa_r1ag_snow import STABLE

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtyseventh'
PLAN=json.loads((DATA/'design.json').read_bytes())
RUNS=dict(zip(['reserve','old','new','first','above','a-old','a-new','a-first','return'],
              [(PLAN['day'],y) for y in PLAN['years']*2+[1996]],strict=True))

# Classify the residual onscreen submissions by program and draw family. The
# 'alone' probe drops every non-ground family, including the sky background mesh.
PATCH="""
       if(window.families && !loc.uR1Bits && !loc.uR1Test){
         const shaders=this.getAttachedShaders(program).map(s=>this.getShaderSource(s)).join(' ');
         const name=shaders.match(/#define SHADER_NAME ([^\\n]+)/)?.[1]||"unknown";
         const key=name+' '+method+' '+args.slice(0,3).join(',');
         window.families[key]=(window.families[key]||0)+1;
         if(mode==='alone')return;
       }
"""
key="if(loc.fogDensity&&mode==='fogOff')"
assert TEST.count(key)==1
PROBE=TEST.replace(key,PATCH+key).replace("mode==='terrainNative')){","mode==='terrainNative'||mode==='alone')){")
SHOT=SNAP.replace('window.skips=0;',"""window.skips=0;
  window.families=mode==='terrain'||mode==='alone'?{}:null;""").replace(
    'skipped:window.skips','families:window.families,skipped:window.skips')


def controls(p,out,group):
    p.evaluate("()=>{window.testMode='all';window.families=null;window.stable=null}")
    if group in ('above','return'):
        p.click('#above-ground')
    p.wait_for_function(STABLE)
    p.click('#check-ground')
    state=p.locator('#ground-reading').evaluate("e=>({...e.dataset,text:e.textContent})")
    p.locator('#check-ground').evaluate("e=>e.scrollIntoView({block:'center'})")
    state['page']=sha256(p.screenshot(path=out/(group+'-check.jpg'),quality=91)).hexdigest()
    print(group,state,flush=True)
    return state


if __name__=='__main__':
    site,out=map(Path,sys.argv[1:3])
    pins=json.loads((DATA/'build.json').read_bytes())
    for k,v in pins.items():
        if sha256((site/k).read_bytes()).hexdigest()!=v:
            raise ValueError(k)
    capture(site,out,probe=PROBE,snapshot=SHOT,runs=RUNS,passes=[*PLAN['modes'][:-1],'alone','image'],
            drag=tuple(PLAN['drag']),expected_index=pins['index.html'],before_group=controls)

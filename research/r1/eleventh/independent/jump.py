"""Cross-check mark-to-camera navigation on desktop and touch with previous linked selection."""
from argparse import ArgumentParser
from pathlib import Path
import sys
import json
import math
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'tenth/independent'))
from harness import BX,BK,MN,QN,browser,ready,save,digest
from geometry import Camera
from occlusion import ordinary

KEYS={BX:'BX02',BK:'BK04',MN:'MN01',QN:'QN06'}


def size_check(p):
    return p.evaluate("""()=>{const d=document.querySelector('#ground'),c=document.querySelector('#g-jump');
      return d.scrollWidth<=d.clientWidth&&c.getBoundingClientRect().height>=44}""")


def check(p,url,root,out,slug,touch):
    path=root/'review'/slug/'scene.json'
    data=json.loads(path.read_bytes())
    ground=data['ground']
    assert not ground['accepted'] and not ground['fitted'] and not data['registration_accepted']
    ref=json.loads((HERE/'summary.json').read_text())['areas'][slug]
    for y in ['1996','2024']:
        assert data['images'][y]['sha256']==ref['hashes'][y]
    model=ordinary(root,data)
    do=p.tap if touch else p.click
    p.goto(url+slug+'&ground=1&pair=1')
    p.wait_for_selector('#ground[open][data-state="ready"]')
    ready(p)
    before=p.input_value('#choices')
    initial=p.inner_text('#record')
    assert before and size_check(p)
    size=p.evaluate("""()=>{let e=document.querySelector('#ground'),r=document.querySelector('#g-jump').getBoundingClientRect();
      return {overflow:e.scrollWidth-e.clientWidth,jumpBottom:r.bottom,height:e.clientHeight}}""")
    result=dict(scene=digest(path),previous=before,layout=size,checks=[])
    for i,(key,y) in enumerate([(KEYS[slug],1996),(ground['marks'][0]['id'],1924)]):
        if i:do('#open-ground')
        p.wait_for_selector('#ground[open][data-state="ready"]')
        do('[data-epoch="'+str(y)+'"]')
        p.select_option('#g-mark',value=key)
        if i:do('#g-zoom')
        p.wait_for_selector(f'#ground[data-mark="{key}"][data-epoch="{y}"][data-state="ready"]')
        mark=next(m for m in ground['marks'] if m['id']==key)
        delta=mark['observations'][str(y)]['delta']
        x,b,a,t=data['box']
        u,v=mark['ref']
        target=[x+u*(a-x)/ground['width'],t-v*(t-b)/ground['height'],0]
        rec=dict(id=key,year=y,ref=mark['ref'],delta=delta,text=p.inner_text('#g-delta'),
                 span=p.get_attribute('#ground','data-span'),target=target,
                 modal_frame=save(p,out,slug,key+'-'+str(y)+'-modal'))
        assert rec['span']==('56' if i else '96')
        assert ('No reliable match' in rec['text'])==bool(i)
        assert size_check(p)
        rec['overlay_ink']=p.evaluate('''()=>['g-vectors','g-origin'].map(k=>{
          let c=document.getElementById(k).getContext('2d').getImageData(0,0,640,400).data;
          return c.filter((n,i)=>i%4===3&&n).length})''')
        assert (rec['overlay_ink'][0]>0)==bool(delta) and rec['overlay_ink'][1]>0
        do('#g-jump')
        p.wait_for_selector(f'#review-scene[data-state="ready"][data-displayed-year="{y}"]')
        ready(p)
        live=p.evaluate("""()=>{let q=id=>document.getElementById(id),c=q('review-scene'),r=c.getBoundingClientRect();
          return {camera:JSON.parse(c.dataset.camera),modal:q('ground').open,
           current:q('choices').value,selected:c.dataset.selectedId,date:q('study-date').value,
           layer:q('layer').value,record:q('record').innerText,caption:q('view-label').innerText,
           center:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.id,
           notice:q('notice').innerText,css:[r.width,r.height],
           plan:!!q('locator').getClientRects().length,draws:Number(c.dataset.draws)}}""")
        raw=live.pop('camera')
        cam=Camera(raw)
        rec.update(live)
        rec['offset_px']=round(float(np.linalg.norm((cam.screen(target)-[.5,.5])*rec['css'])),8)
        rec['target_error_m']=math.dist(raw['target'],target)
        hits=model.hits(cam,[.5,.5])
        rec['center_occluder']=dict(id=hits[0][0],point=hits[0][1].tolist()) if hits else None
        rec['camera']=raw
        rec['stale']=bool(rec['record'].strip() and rec['record']==initial)
        rec['scene_frame']=save(p,out,slug,key+'-'+str(y)+'-scene')
        assert rec['offset_px']<1e-4 and rec['layer']=='mass' and not rec['modal'] and not rec['plan']
        assert rec['date']=='2026-12-26' and rec['target_error_m']<1e-5 and not rec['record'].strip() and rec['center']=='review-scene'
        assert not rec['current'] and not rec['selected'] and 0<rec['draws']<250
        if not touch:
            box=p.locator('#review-scene').bounding_box()
            cx=box['x']+box['width']*.45
            cy=box['y']+box['height']*.55
            p.mouse.move(cx,cy)
            p.mouse.down(button='right')
            p.mouse.move(cx+85,cy+38,steps=4)
            p.mouse.up(button='right')
            ready(p)
            moved=json.loads(p.get_attribute('#review-scene','data-camera'))
            rec['pan_m']=math.dist(raw['target'],moved['target'])
            rec['after_pan']=p.inner_text('#view-label')
            rec['pan_frame']=save(p,out,slug,key+'-'+str(y)+'-pan')
        result['checks'].append(rec)
        print(slug,key,y,size,'center',rec['center'],'stale',rec['stale'],rec['center_occluder'],flush=True)
    if touch:
        do('#open-ground')
        p.wait_for_selector('#ground[open][data-state="ready"]')
        dest=list(KEYS)[(list(KEYS).index(slug)+1)%4]
        option=p.locator('#g-area option[value*="review='+dest+'"]').get_attribute('value')
        p.select_option('#g-area',value=option)
        p.wait_for_selector('#review-scene[data-area="'+dest+'"]')
        p.wait_for_selector('#ground[open][data-state="ready"]')
        result['switch']=dest
        assert dest in p.input_value('#g-area') and 'pair' not in p.url
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--mobile',action='store_true')
    args=parser.parse_args()
    with browser(args.root,args.out,args.mobile) as (p,url,report):
        for slug in KEYS:
            report['areas'][slug]=check(p,url,args.root,args.out,slug,args.mobile)
            (args.out/'jump.json').write_text(json.dumps(report,indent=2)+'\n')

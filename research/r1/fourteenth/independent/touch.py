"""Fault, reversal, neighboring selection, controls and navigation challenge."""
from view import *

def inspect(root,old,out):
    with browser(root,out,True) as (p,url,q):
        q.update(public=False,accepted=False)
        bad='**/dates-4538214.webp'
        p.route(bad,lambda r:r.fulfill(body=(root/'review/astoria_33_31/dates-4542385.webp').read_bytes(),
             content_type='image/webp'),times=1)
        p.goto(url+'astoria_33_31&changes=1')
        ready(p)
        screen(p,out,'initial')
        p.select_option('#n-case','4538214')
        p.wait_for_selector('#changes[data-state=failed] #n-fail')
        q['failed']=p.evaluate("""()=>{
          const f=document.querySelector('#changes');
          return {uid:f.dataset.uid,go:f.querySelector('#n-go').disabled,
            clear:[...f.querySelectorAll('canvas')].every(c=>!c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(t=>t))}
        }""")
        assert q['failed']==dict(uid='',go=True,clear=True)
        q['alert_visible']=p.locator('#n-retry').bounding_box()['y']<800
        screen(p,out,'failed')
        p.tap('#n-retry');ready(p)
        p.select_option('#n-date','2024')
        assert p.locator('#changes').get_attribute('data-uid')==identity['4538214']['source']['id']
        q['retried']=p.inner_text('#n-id')
        p.evaluate("""()=>{
         const site=document.querySelector('#n-case');
         for(const b of ['4542385','4538214','4542385']){site.value=b;site.dispatchEvent(new Event('change'))}
        }""")
        ready(p)
        p.select_option('#n-date','2024')
        assert p.locator('#changes').get_attribute('data-uid')==identity['4542385']['source']['id']
        p.check('#n-sync')
        p.evaluate("""()=>{
          const buttons=document.querySelectorAll('#n-strip button');
          [0,13,1,10,2,3].forEach(i=>buttons[i].click());
        }""")
        assert p.input_value('#n-date')=='2001'
        p.select_option('#n-date','2002')
        assert not p.is_checked('#n-sync') and p.input_value('#n-right')=='2001'
        q['composite']=p.inner_text('#n-status')
        p.select_option('#n-left','2024')
        p.check('#n-trace')
        screen(p,out,'reversed')
        q['controls']=p.evaluate("""()=>{
            const dialog=document.querySelector('#changes');
            return {overflow:dialog.scrollWidth-dialog.clientWidth,
              sizes:[...dialog.querySelectorAll('select,button,input')].filter(e=>e.offsetWidth).map(e=>[
                e.id||e.innerText,e.offsetWidth,e.offsetHeight,e.scrollWidth-e.clientWidth])}
        }""")
        p.select_option('#n-date','2024')
        c=p.locator('#n-plan');c.scroll_into_view_if_needed()
        b=c.bounding_box();w=min(b['width'],b['height'])
        x,y=identity['4542385']['near']
        p.touchscreen.tap(b['x']+b['width']/2+(x-128)*w/256,b['y']+b['height']/2+(y-128)*w/256)
        assert p.locator('#changes').get_attribute('data-uid')==identity['4542385']['source']['id']
        q['neighbor']='No spatial selection on model plan'
        p.tap('#n-go')
        p.wait_for_selector('#review-scene[data-state=ready][data-displayed-year="2024"]')
        q['jump']=dict(record=p.input_value('#choices'),date=p.input_value('#study-date'),label=p.inner_text('#view-label'))
        screen(p,out,'jump')
        print(q,flush=True)
        save(out/'mobile.json',q)
        p.tap('#open-changes');ready(p)
        area=p.locator('#n-area option').evaluate_all("opts=>opts.map(o=>o.value)")
        mn=next(u for u in area if 'review=union_square' in u)
        p.select_option('#n-area',mn)
        p.wait_for_url(mn);ready(p)
        p.select_option('#n-case','1084306');ready(p)
        p.select_option('#n-date','1994')
        if p.locator('#n-go').is_enabled():
            p.tap('#n-go')
            p.wait_for_selector('#review-scene[data-state=ready][data-displayed-year="2024"]')
            q['former']=dict(record=p.input_value('#choices'),date=p.input_value('#study-date'),label=p.inner_text('#view-label'))
            screen(p,out,'former')
        else:q['former']='held'
        print(q['former'],flush=True)
        save(out/'mobile.json',q)
if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))

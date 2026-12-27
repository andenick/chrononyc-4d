"""Test the shipped local WebGL scene across breakpoints, holds and manual orbits."""
import json
import sys
from pathlib import Path
from qa_r1am_subjects import (Host,ThreadingHTTPServer,partial,Thread,digest,sync_playwright,shutil,
                              STABLE,b64decode,PLAN,PROBE,SHOT,signatures)

# The instrumented color passes return early before the usual ground submission.
# Capture view and projection uniforms from that same draw, even when masking it.
CAPTURE="window.ground=Object.fromEntries(Object.keys(loc).filter(k=>loc[k]).map(k=>[k,read(k)]));"
assert CAPTURE in PROBE
PROBE=PROBE.replace("if(window.steps)window.submits++;","if(loc.uR1Test)"+CAPTURE+"if(window.steps)window.submits++;")
HELD={'1892':1901,'2009865':1920,'2010282':1985}
SIZES={1034:672,390:844,320:740}


def run(site,out,area,verify=False,*,probe=PROBE,exercise=None):
    out.mkdir(parents=True)
    errors=[]
    result=dict(verify=verify,index=digest((site/'index.html').read_bytes()),area=area,errors=errors,events={},passed=False)
    def save():
        (out/'report.json').write_text(json.dumps(result,indent=1)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{host.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
            args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            p=b.new_page(viewport=dict(width=1034,height=672),reduced_motion='reduce')
            p.set_default_timeout(180000)
            p.add_init_script('window.signature='+json.dumps(signatures(site,area))+';\n'+probe)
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
            def size(width):
                p.set_viewport_size(dict(width=width,height=SIZES[width]))
            def frame(label,mask=False,*,modes=None,describe=None):
                settle()
                for mode in modes or (['all','coded','isolated','repeat'] if mask else ['all']):
                    name=short+'-'+label+('' if mode=='all' else '-'+mode)
                    rec=p.evaluate(SHOT,mode)
                    png=b64decode(rec.pop('buffer'))
                    rec.update(sha256=digest(png),mode=mode,uid=uid,window=p.viewport_size)
                    (out/(name+'.png')).write_bytes(png)
                    if mode=='all':
                        rec.update(p.evaluate("""selector=>{const e=document.activeElement;
                          return {focus:e.dataset.frame||e.id,held:document.querySelector(selector).disabled,
                            other:document.getElementById('subject-reverse').disabled,
                            coverage:JSON.parse(document.querySelector('#viewport-canvas').dataset.coverage),
                            status:document.querySelector('#subject-status').textContent}}""",selector))
                        rec['visible']=p.evaluate("""()=>{
                            const b=document.activeElement.getBoundingClientRect();
                            const r=document.querySelector('.sidebar').getBoundingClientRect();
                            return b.height>0&&b.top>=Math.max(0,r.top)&&b.bottom<=Math.min(innerHeight,r.bottom)
                              &&b.left>=r.left&&b.right<=r.right;
                        }""")
                        if describe:rec.update(describe())
                        rec['page']=digest(p.screenshot(path=out/(name+'.jpg'),quality=91))
                    result['events'][name]=rec
                    print(name,rec['draws'],rec.get('focus'),flush=True)
                    save()
                    assert rec['ground'] and not errors and rec['idle']=='yes' and rec['image']==1996
                p.evaluate("()=>{window.testMode='all'}")
            slider('era',2026)
            slider('doy',116)
            slider('hour',13)
            p.click('[data-ortho="1996"]')
            p.wait_for_selector('#aerial-status[data-state=ready][data-image="1996"]')
            settle()
            for view in PLAN['views']:
                if view['area']!=area:continue
                uid=view['uid']
                p.evaluate("uid=>{window.subject=uid}",uid)
                short=uid.split('_')[-1]
                selector=f'[data-frame="{uid}"]'
                if exercise:
                    exercise(p,short,selector,frame,key,slider,size,settle)
                    continue
                frame('start')
                key(selector)
                frame('first')
                if verify:
                    box=p.locator('#viewport-canvas').bounding_box()
                    p.mouse.click(box['x']+box['width']*.13,box['y']+box['height']*.45)
                    p.focus(selector)
                size(390)
                frame('narrow',True)
                key(selector)
                frame('refit')
                key('#subject-reverse')
                size(320)
                frame('alternate',True)
                size(1034)
                frame('desktop',True)
                slider('era',HELD[short])
                frame('held')
                slider('era',HELD[short]+1)
                frame('open')
                slider('era',2026)
                frame('again')
                key('#subject-back')
                frame('back')
                key(selector)
                if verify:
                    size(390)
                    key(selector)
                    frame('phone-start')
                    box=p.locator('#viewport-canvas').bounding_box()
                    p.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2)
                    p.mouse.wheel(0,180)
                    frame('manual')
                    size(320)
                    frame('manual-phone')
                    size(1034)
                    key('#subject-back')
                    frame('restored')
                    continue
                key('#above-ground')
                frame('above')
                size(390)
                frame('above-phone')
                size(1034)
                key('#above-ground')
                frame('lower')
                box=p.locator('#viewport-canvas').bounding_box()
                x,y=box['x']+box['width']/2,box['y']+box['height']/2
                p.mouse.move(x,y)
                if area=='eastern_pkwy':
                    p.mouse.down()
                    p.mouse.move(x+63,y-9,steps=5)
                    p.mouse.up()
                    p.evaluate("async()=>{for(let i=0;i<155;i++)await new Promise(requestAnimationFrame)}")
                else:
                    # Exercise the independent wheel path on the two Bronx models.
                    p.mouse.wheel(0,180)
                frame('manual')
                size(390)
                frame('manual-phone')
                size(1034)
                key('#subject-back')
                frame('restored')
            result['passed']=not errors
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],'--verify' in sys.argv)

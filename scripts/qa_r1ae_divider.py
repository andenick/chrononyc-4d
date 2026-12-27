"""Compare actual rendered RGB with two separately rendered controls at identical cameras."""
from qa_r1aa import (Host, ThreadingHTTPServer, Thread, partial, digest, sync_playwright, PROBE,
                     shutil, Path, json, STABLE)
from base64 import b64decode
import sys

import numpy as np
from PIL import Image
from r1ae_winter import compare

def run(root,out,groups):
    out.mkdir(parents=True,exist_ok=True)
    results=dict(index=digest((root/'index.html').read_bytes()),errors=[],frames={},scores={})
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        results['browser']=b.version
        def save():
            (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')

        try:
            for group in groups:
                area='charlotte_st' if group in ('BX','phone') else 'eastern_pkwy'
                year=1996 if group in ('BK96','BKnew') else 2024
                w,h,ratio={'phone':(320,640,1),'dense':(390,844,2),'pick':(1440,900,1)}.get(group,(1160,760,1))
                p=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=ratio,reduced_motion='reduce')
                p.add_init_script(PROBE.replace("uEraYear'","uEraYear uInspectAerial'"))
                p.set_default_timeout(150000)
                errors=results['errors']
                p.on('console',lambda r:errors.append(r.text[:200]) if r.type=='error' else None)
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
                print(group,'ready',flush=True)
                def shot(label,screen=False):
                    key=group+'-'+label
                    rec=p.evaluate("""async()=>{
                       window.observe=true;window.ground=null;
                       for(let i=0;i<2;i++)await new Promise(requestAnimationFrame);
                       const c=document.querySelector('#viewport-canvas'), rect=c.getBoundingClientRect();
                       const grip=document.querySelector('#source-grip'),box=grip.getBoundingClientRect();
                       window.observe=false;
                       return {data:c.toDataURL('image/png').split(',')[1],ground:window.ground,
                         top:rect.top,left:rect.left,width:rect.width,height:rect.height,ratio:devicePixelRatio,
                         grip:[box.x,box.y,box.width,box.height],focus:document.activeElement.id,
                         idle:c.dataset.idle,inventory:c.dataset.inventory,drawn:JSON.parse(c.dataset.coverage).drawn,
                         warning:document.querySelector('#aerial-status').textContent,
                         overflow:document.documentElement.scrollWidth-innerWidth};
                    }""")
                    file=out/(key+'.png')
                    file.write_bytes(b64decode(rec.pop('data')))
                    if screen:
                        page=out/(key+'.jpg')
                        p.screenshot(path=page,quality=93)
                        rec['page']=digest(page.read_bytes())
                    results['frames'][key]=dict(**rec,sha256=digest(file.read_bytes()))
                    save()
                    print(key,rec['idle'],rec['grip'],rec['overflow'],flush=True)
                    assert not errors and rec['ground'] and rec['idle']=='yes' and rec['overflow']==0
                    before=results['frames'][group+'-normal']
                    assert before['inventory']==rec['inventory']
                    for prop in ['modelMatrix','viewMatrix','projectionMatrix']:
                        assert before['ground'][prop]==rec['ground'][prop]
                    with Image.open(file) as im:
                        rgb=np.asarray(im.convert('RGB'))
                    assert rgb.std()>1
                    return rgb
                normal=shot('normal')
                p.locator('#inspect-aerial').check()
                assert p.is_disabled('#compare-source')
                image=shot('source')
                p.locator('#inspect-aerial').uncheck()
                p.focus('#compare-source')
                p.keyboard.press('Space')
                p.wait_for_selector('#source-grip')
                grip=p.locator('#source-grip')
                assert p.evaluate("document.activeElement.id")=='source-grip'
                for n in [50,25,75]:
                    if n!=50:
                        p.keyboard.press('Home')
                        for _ in range((n-15)//10):p.keyboard.press('PageUp')
                    assert grip.get_attribute('aria-valuenow')==str(n)
                    frame=shot(str(n),n==50 or w<500)
                    d=compare(frame,image,normal,n/100,ratio)
                    results['scores'][group+'-'+str(n)]=d
                    print(d,flush=True)
                    save()
                box=grip.bounding_box()
                p.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2)
                p.mouse.down()
                p.mouse.move(normal.shape[1]/ratio*.41,box['y']+box['height']/2,steps=3)
                p.mouse.up()
                assert abs(int(grip.get_attribute('aria-valuenow'))-41)<=1
                p.keyboard.press('Escape')
                assert not grip.is_visible() and not p.is_checked('#compare-source')
                after=shot('return')
                results['scores'][group+'-return']=compare(after,normal,normal,.5,ratio)
                if group in ('phone','dense','BK24'):
                    for other in ['#toggle-loupe','#shadow-study','#inspect-aerial']:
                        p.locator('#compare-source').check()
                        p.locator(other).check()
                        assert not grip.is_visible() and p.is_disabled('#compare-source')
                        p.locator(other).uncheck()
                    p.locator('#compare-source').check()
                    p.click('[data-ortho="0"]')
                    assert not grip.is_visible() and p.is_disabled('#compare-source')
                p.close()
            results['passed']=all(d['passed'] for s in results['scores'].values() for d in s.values())
            assert results['passed'] and not errors
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])

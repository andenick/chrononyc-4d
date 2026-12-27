"""Replay keyboard clearing in the uninstrumented app. Inspect the actual UID field."""
from qa_r1am_subjects import (Host,ThreadingHTTPServer,partial,Thread,digest,sync_playwright,
                              shutil,STABLE,Path,json,sys)
from PIL import Image
import numpy as np


def run(site,out):
    out.mkdir()
    info=dict(index=digest((site/'index.html').read_bytes()),errors=[],pages={},selected={},passed=False)
    errors=info['errors']
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
            args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            p=b.new_page(viewport=dict(width=1034,height=672),reduced_motion='reduce')
            p.set_default_timeout(180000)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text[:160]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
            p.goto(url+'?pilot=charlotte_st&audit=1')
            p.wait_for_selector('#aerial-status[data-state=ready]')
            for key,num in [('era',2026),('doy',116),('hour',13)]:
                p.eval_on_selector('#'+key+'-slider',"(e,n)=>{e.value=n;e.dispatchEvent(new Event('input',{bubbles:true}))}",num)
            p.click('[data-ortho="1996"]')
            p.wait_for_selector('#aerial-status[data-state=ready][data-image="1996"]')
            canvas=p.locator('#viewport-canvas')
            def settle():
                p.evaluate("()=>{window.stable=null}")
                p.wait_for_function(STABLE)
            def capture(label,uid):
                settle()
                fields=p.locator('#inspector-body .inspector-k').filter(has_text='building_uid')
                actual=fields.evaluate('x=>x.nextElementSibling.textContent') if fields.count() else ''
                info['selected'][label]=actual
                assert actual==uid==canvas.get_attribute('data-selected-uid')
                assert bool(uid)==p.is_visible('#subject-clear')
                box=canvas.bounding_box()
                info['pages'][label]=digest(p.screenshot(path=out/(label+'.jpg'),clip=box,quality=97))
                print(label,actual,flush=True)
            def press(selector):
                p.focus(selector)
                p.keyboard.press('Enter')
            capture('base','')
            press('[data-frame="bldg_bx_b2966_2010282"]')
            settle()
            r=canvas.bounding_box()
            p.mouse.click(r['x']+r['width']*.13,r['y']+r['height']*.45)
            p.wait_for_selector('#subject-clear')
            press('#subject-back')
            capture('selected','bldg_bx_b2966_2010281')
            press('#subject-clear')
            capture('clear','')
            def rgb(k):
                return np.asarray(Image.open(out/(k+'.jpg')).convert('RGB'),int)
            # Mask HUD band and legend, which report loaded cache size.
            diff=np.abs(rgb('base')-rgb('clear'))[145:-48]
            picked=np.abs(rgb('base')-rgb('selected'))[145:-48]
            info.update(restoredMax=int(diff.max()),selectedMax=int(picked.max()))
            assert not errors and info['restoredMax']==0 and info['selectedMax']>40
            info['passed']=True
        finally:
            (out/'report.json').write_text(json.dumps(info,indent=2)+'\n')
            b.close()


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

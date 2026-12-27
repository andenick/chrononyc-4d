"""Test the combined single file without network access, including nested WebGL."""
from qa_r1aa import (ThreadingHTTPServer, partial, Host, Thread, sync_playwright, shutil, Path, json, digest)
import sys

file,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Host,directory=file.parent))
Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/{file.name}"
results=dict(index=digest(file.read_bytes()),errors=[],frames={})
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    try:
        for width in [1280,320]:
            p=b.new_page(viewport=dict(width=width,height=930 if width==1280 else 660),reduced_motion='reduce')
            errors=results['errors']
            p.on('console',lambda r:errors.append(r.text) if r.type=='error' else None)
            p.on('pageerror',lambda r:errors.append(str(r)))
            p.set_default_timeout(90000)
            p.on('request',lambda r:errors.append(r.url[:70]) if not r.url.startswith((url,'blob:','data:')) else None)
            def capture(name,extra=None):
                img=out/f'{width}-{name}.jpg'
                p.screenshot(path=img,quality=93)
                results['frames'][img.name]=dict(extra=extra,sha256=digest(img.read_bytes()))
                print(img.name,extra,flush=True)
                assert not errors
            for area in ['union_square','astoria_33_31','eastern_pkwy','charlotte_st']:
                if area=='union_square':
                    p.goto(url+'#'+area)
                else:
                    p.click('nav a[href="#'+area+'"]')
                p.wait_for_selector('#review-scene[data-area="'+area+'"][data-state=ready]',timeout=60000)
                p.click('#now')
                p.wait_for_selector('#now[aria-pressed=true]')
                camera=p.get_attribute('#review-scene','data-camera')
                capture(area)
                if area=='eastern_pkwy':
                    continue
                launch='roof-study' if area=='charlotte_st' else 'plate-study'
                p.focus('#'+launch)
                p.keyboard.press('Enter')
                if area!='charlotte_st':
                    p.locator('dialog[open] img').evaluate('e=>e.decode()')
                    capture(area+'-fit')
                    p.locator('dialog[open] button').last.click()
                    sample=p.locator('dialog[open] img').evaluate("""e=>{
                      const b=e.getBoundingClientRect();
                      return {x:b.x+b.width*(location.hash.includes("union") ? .28 : .366),y:b.y+b.height*.49};
                    }""")
                    capture(area+'-enlarge',sample)
                    assert 0<sample['x']<width and 46<sample['y']<p.viewport_size['height']
                    p.keyboard.press('Escape')
                    p.wait_for_selector('dialog[open]',state='detached')
                    assert camera==p.get_attribute('#review-scene','data-camera')
            frame=p.frame_locator('dialog[open] iframe')
            frame.locator('body[data-ready="3d"]').wait_for()
            def study(name):
                frame.locator('#scene').scroll_into_view_if_needed()
                nd=frame.locator('#modeNote').inner_text()
                state=frame.locator('body').get_attribute('data-state')
                grid=frame.locator('#gridNote').inner_text()
                overflow=frame.locator('body').evaluate('e=>document.documentElement.scrollWidth-innerWidth')
                capture(name,dict(note=nd,state=state,grid=grid,overflow=overflow))
                assert not overflow and not errors
                return nd,grid
            for overhead in [False,True]:
                if overhead:frame.locator('#top').click()
                for key,flight in [('mesh',1),('early',0),('late',1),('trial2',2),('trial4',3)]:
                    frame.locator('#'+key).click()
                    frame.locator('#flights button').nth(flight).click()
                    note,grid=study(('plan-' if overhead else 'oblique-')+key)
                    if key.startswith('trial'):
                        assert 'Trial only' in note and grid.split('Selected cell · ')[1] in note
            frame.locator('#examples button').nth(1).click()
            frame.locator('#early').click()
            frame.locator('#flights button').first.click()
            assert 'Gap' in study('gap')[1]
            p.locator('dialog[open] button').click()
            p.wait_for_selector('dialog[open]',state='detached')
            assert p.evaluate("document.activeElement.id")=='roof-study'
            assert camera==p.get_attribute('#review-scene','data-camera')
            p.close()
        results['passed']=True
    finally:
        (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
        b.close()

"""Reversible private pier count study from each independent reader path."""
import sys
import math
from PIL import Image,ImageChops
from qa_r1ac_areas import (Path,json,Host,ThreadingHTTPServer,Thread,partial,ready,
                            sync_playwright,shutil)
from r1ae_field import sha


def run(site,out):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    result=dict(index=sha(site/'index.html'),frames={},errors=errors,passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                             args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            for width in [1280,390]:
                p=b.new_page(viewport=dict(width=width,height=850),reduced_motion='reduce')
                p.on('console',lambda e:errors.append(e.text[:150]) if e.type=='error' else None)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:','blob:')) else None)
                p.goto(url+'?review=eastern_pkwy')
                ready(p)
                p.click('.archive-toggle')

                def shot(name,mode='off',bad=False):
                    ready(p,'error' if bad else 'ready')
                    p.wait_for_timeout(200)
                    path=out/f'{width}-{name}.jpg'
                    png=path.with_suffix('.png')
                    view=p.locator('#review-scene')
                    state=view.evaluate('c=>({...c.dataset})')
                    note=p.inner_text('#record')
                    caption=p.inner_text('.caption')
                    p.screenshot(path=path,quality=94)
                    view.screenshot(path=png)
                    result['frames'][path.stem]=dict(sha256=sha(path),state=state,canvas=sha(png),note=note,caption=caption)
                    assert state['pier']==mode and not errors and int(state['draws'])<250
                    assert ('Estimated piers' in caption)==(mode=='estimated')
                    assert ('Front pier count study' in note)==(mode=='estimated')
                    if bad:
                        assert 'Missing geometry withheld' in p.inner_text('#load-error')
                    else:
                        assert '3347227' in note and state['selection']=='visible'
                    print(path.stem,mode,caption,flush=True)
                    return (state['camera'],sha(png),png)
                def jump(year):
                    p.locator('#archive article').get_by_text(str(year)+' study',exact=True).click()
                    ready(p)
                    p.wait_for_timeout(250)
                def toggle():
                    p.click('.pier-compare')
                for plate,angle in [('5',30),('3',-30),('4',0)]:
                    p.select_option('#archive-select',plate)
                    p.wait_for_selector('#archive article[data-state=ready]')
                    toggle()
                    shot(plate+'-direct','estimated')
                    jump(1892)
                    bounds=p.locator('#review-scene').bounding_box()
                    x=bounds['x']+bounds['width']/2
                    y=bounds['y']+bounds['height']/2
                    dx=(math.radians(angle)-.125-math.atan2(90,960))*bounds['height']/(2*math.pi)
                    p.mouse.move(x,y)
                    p.mouse.down()
                    p.mouse.move(x+dx,y-.07*bounds['height'])
                    p.mouse.up()
                    ready(p)

                    camera,before,base=shot(plate+'-base')
                    toggle()
                    changed,after,new=shot(plate+'-detail','estimated')
                    assert camera==changed and before!=after
                    with Image.open(base) as left, Image.open(new) as right:
                        assert left.size==right.size
                        box=ImageChops.difference(left.convert('RGB'),right.convert('RGB')).getbbox()
                        assert box
                        result['frames'][new.stem]['difference']=box
                    toggle()
                    assert shot(plate+'-back')[:2]==(camera,before)
                    toggle()
                    ready(p)
                    jump(1901)
                    shot(plate+'-later')
                    assert p.input_value('#study-date')=='1901-12-31'
                p.reload()
                ready(p)
                p.click('.archive-toggle')
                p.select_option('#archive-select','5')
                p.wait_for_selector('#archive article[data-state=ready]')
                p.route('**/review/archive/*.glb',lambda r:r.fulfill(status=200,body=b'changed'))
                toggle()
                shot('damaged',bad=True)
                toggle()
                shot('recovered')
                p.close()
            result['passed']=True
        finally:
            b.close()
            (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

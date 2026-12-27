"""Follow the original Arch plate into two schematic phases and back."""
import sys
import math
from qa_r1ac_areas import (Path,json,Host,ThreadingHTTPServer,Thread,partial,ready,
                            sync_playwright,shutil)
from r1ae_field import sha


def run(site,out,front=False,eagle=False,plate=None,angle=0):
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
                p.select_option('#archive-select',plate or '3')
                p.wait_for_selector('#archive article[data-state=ready]')
                for i,year in enumerate((1892,1901,1892)):
                    if eagle and i:
                        p.select_option('#archive-select','3')
                        p.wait_for_selector('#archive article[data-state=ready]')
                    p.locator('#archive article').get_by_text(str(year)+' study',exact=True).click()
                    ready(p)
                    p.wait_for_timeout(250)
                    if front:
                        bounds=p.locator('#review-scene').bounding_box()
                        x=bounds['x']+bounds['width']/2
                        y=bounds['y']+bounds['height']/2
                        dx=(math.radians(angle)-.125-math.atan2(90,960))*bounds['height']/(2*math.pi)
                        p.mouse.move(x,y)
                        p.mouse.down()
                        p.mouse.move(x+dx,y-.07*bounds['height'])
                        p.mouse.up()
                        ready(p)
                    if eagle:
                        p.select_option('#archive-select','4')
                        p.wait_for_selector('#archive article[data-state=ready]')
                        assert 'Reading the Arch piers' in p.inner_text('#archive article')
                    name=f'{width}-{year}-{i}'
                    path=out/(name+'.jpg')
                    p.screenshot(path=path,quality=94)
                    state=p.locator('#review-scene').evaluate('c=>({...c.dataset})')
                    note=p.inner_text('#record')
                    result['frames'][name]=dict(sha256=sha(path),state=state,note=note)
                    if front:
                        png=path.with_suffix('.png')
                        p.locator('#review-scene').screenshot(path=png)
                        result['frames'][name].update(canvas=sha(png),bounds=bounds)
                    print(name,state['selection'],note[:116],flush=True)
                    assert '3347227' in note and 'Arch study · '+str(year) in note
                    assert p.input_value('#study-date')==str(year)+'-12-31' and state['selection']=='visible'
                    assert int(state['draws'])<250 and state['displayedYear']=='1924'
                    assert p.input_value('#archive-select')==(plate or ('4' if eagle else '3')) and not p.is_checked('#held') and not errors
                    if i:
                        assert state['camera']==result['frames'][f'{width}-1892-0']['state']['camera']
                p.close()
            result['passed']=True
        finally:
            b.close()
            (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:3]),front='--front' in sys.argv,eagle='--eagle' in sys.argv)

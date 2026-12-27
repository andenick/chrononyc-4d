"""Separate camera return from a selection left on by a genuine click."""
from qa_r1am_subjects import (Host,ThreadingHTTPServer,partial,Thread,digest,sync_playwright,
                              shutil,STABLE,b64decode,SHOT,PROBE,signatures,Path,json,sys)
from r1am_subjects import camera
from PIL import Image
import numpy as np


def run(site,frames):
    proof=json.loads((frames/'report.json').read_bytes())
    assert proof['index']==digest((site/'index.html').read_bytes())
    log={'index':proof['index'],'errors':[],'checks':{}}
    events=proof['events']
    area='charlotte_st'
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{host.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
            args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            p=b.new_page(viewport=dict(width=1034,height=672),reduced_motion='reduce')
            p.set_default_timeout(180000)
            p.add_init_script('window.signature='+json.dumps(signatures(site,area))+';\n'+PROBE)
            p.on('pageerror',lambda e:log['errors'].append(str(e)))
            p.on('console',lambda e:log['errors'].append(e.text[:140]) if e.type=='error' else None)
            p.on('request',lambda r:log['errors'].append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
            p.goto(url+'?pilot='+area+'&audit=1')
            p.wait_for_selector('#aerial-status[data-state=ready]')
            for key,num in [('era',2026),('doy',116),('hour',13)]:
                p.eval_on_selector('#'+key+'-slider',"(e,n)=>{e.value=n;e.dispatchEvent(new Event('input',{bubbles:true}))}",num)
            p.click('[data-ortho="1996"]')
            p.wait_for_selector('#aerial-status[data-state=ready][data-image="1996"]')
            def settle():
                p.evaluate("()=>{window.stable=null;window.testMode='all'}")
                p.wait_for_function(STABLE)
            def check(label,saved):
                settle()
                current=p.evaluate(SHOT,'all')
                ref=events['2010282-'+saved]
                tag=digest(b64decode(current['buffer']))
                selected=[v for v in p.locator('#inspector-body').inner_text().split() if v.startswith('bldg_')]
                log['checks'][label]=dict(selected=selected,sha256=tag,exact=tag==ref['sha256'],
                     camera=camera(current)==camera(ref),attached=current['inventory']['attached']==ref['inventory']['attached'])
            def press(key):
                p.focus(key)
                p.keyboard.press('Enter')
                settle()
            select='[data-frame="bldg_bx_b2966_2010282"]'
            check('start','start')
            press(select)
            press('#subject-back')
            check('no-click','start')
            press(select)
            r=p.locator('#viewport-canvas').bounding_box()
            p.mouse.click(r['x']+r['width']*.13,r['y']+r['height']*.45)
            press('#subject-back')
            check('click','back')
            press(select)
            press('#subject-back')
            check('retained','restored')
        finally:
            b.close()
    with Image.open(frames/'2010282-back.png') as x, Image.open(frames/'2010282-start.png') as y:
        delta=np.abs(np.asarray(x,dtype=int)-np.asarray(y,dtype=int)).max(2)
    y,x=np.nonzero(delta)
    log.update(changed=len(x),over8=int((delta>8).sum()),box=[int(z) for z in (x.min(),y.min(),x.max(),y.max())])
    print(json.dumps(log,indent=2))
    assert not log['errors']
    assert all(e['exact'] and e['camera'] and e['attached'] for e in log['checks'].values())
    assert not log['checks']['no-click']['selected'] and log['checks']['click']['selected']


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

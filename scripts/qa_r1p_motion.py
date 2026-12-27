"""Exercise bidirectional camera sweeps, three local builds, touch, retry and disposal."""
from qa_r1p_camera import Host, ThreadingHTTPServer, partial, Thread, sync_playwright, shutil, ArgumentParser
from pathlib import Path
import json


def ready(p):
    p.wait_for_selector('#camera-review[data-state=ready]')


def state(p):
    return json.loads(p.get_attribute('#p-model','data-frame'))


def spin(p,k):
    p.tap('#p-'+k)
    return p.evaluate("""async () => {
      const d=document.querySelector('#camera-review');
      const c=document.querySelector('#p-model');
      const t0=performance.now(), rows=[];
      while(performance.now()-t0<22000){
        await new Promise(requestAnimationFrame);
        const frame=JSON.parse(c.dataset.frame);
        rows.push([Math.round(performance.now()-t0),Number(frame.key.slice(4)),frame.calls]);
        if(rows.length>1&&!d.dataset.motion)break;
      }
      return rows;
    }""")


def exercise(b,base,label,out,report):
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=base)) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{http.server_port}/'
        p=b.new_page(viewport={'width':390,'height':844},has_touch=True)
        p.set_default_timeout(30000)
        errors=report['errors']
        p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'blob:','data:')) else None)
        route='Explore.html?camera=1#' if label=='standalone' else '?camera=1&review='
        try:
            p.goto(url+route+'charlotte_st')
            ready(p)
            p.select_option('#p-date','survey')
            p.select_option('#p-pose','wide210')
            assert state(p)['study']
            p.select_option('#p-ref','2024')
            ready(p)
            for width in (320,390,768,1440):
                p.set_viewport_size({'width':width,'height':844})
                p.eval_on_selector('#camera-review','d=>d.scrollTop=0')
                result=p.eval_on_selector('#camera-review',"""d=>[d.scrollWidth-d.clientWidth,
                    [...d.querySelectorAll('button,select,summary')].filter(el=>{
                        const r=el.getBoundingClientRect();
                        return r.width>0&&(r.width<44||r.height<44)
                    }).map(el=>el.id)]""")
                report['widths'][label+str(width)]=result
                p.screenshot(path=out/f'{label}-{width}.jpg',quality=90)
            if label=='pack':
                p.route('**/charlotte_st/1951.webp',lambda route:route.fulfill(path=base/'review/union_square/1951.webp'),times=1)
                p.select_option('#p-ref','1951')
                p.wait_for_selector('#camera-review[data-state=error]')
                assert p.get_attribute('#p-model','data-frame') is None
                p.screenshot(path=out/'rejected.jpg')
                p.tap('#p-retry')
                ready(p)
                p.screenshot(path=out/'recovered.jpg')
            p.tap('#p-close')
            p.tap('#open-camera')
            ready(p)
            assert state(p)['study']
            p.tap('#p-next')
            assert state(p)['key']=='wide240'
            p.tap('#p-prev')
            assert state(p)['key']=='wide210'
            if label=='pack':
                for area in ('charlotte_st','eastern_pkwy'):
                    if area=='eastern_pkwy':
                        p.select_option('#p-area',area)
                        p.wait_for_url(url+route+area)
                        ready(p)
                    p.select_option('#p-date','survey')
                    p.select_option('#p-pose','wide0')
                    for mode in ('cw','ccw'):
                        rows=spin(p,mode)
                        report['sweeps'][area+'-'+mode]=rows
                        values=[v for _,v,_ in rows[1:-1]]
                        print(area,mode,len(rows),max(values)-min(values),flush=True)
                        assert max(values)-min(values)>340 and rows[-1][1]==0
                        assert all((x-y)*(1 if mode=='ccw' else -1)>=0 for x,y in zip(values,values[1:]))
                    p.tap('#p-cw')
                    p.wait_for_selector('#camera-review[data-motion]')
                    p.tap('#p-stop')
                    assert not p.get_attribute('#camera-review','data-motion')
            p.select_option('#p-area','astoria_33_31')
            p.wait_for_url(url+route+'astoria_33_31')
            ready(p)
            p.select_option('#p-pose','plan126')
            p.tap('#p-trace')
            p.screenshot(path=out/f'{label}-pair.jpg')
            assert state(p)['width']==126
        finally:
            p.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    report=dict(errors=[],widths={},sweeps={})
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            for name in ('pack','full','standalone'):
                exercise(b,args.root/name,name,args.out,report)
            assert not report['errors']
            assert all(value==[0,[]] for value in report['widths'].values())
        finally:
            print(report['errors'],report['widths'])
            (args.out/'motion.json').write_text(json.dumps(report)+'\n')
            b.close()

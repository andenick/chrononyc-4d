"""Check dated census subsets and the independent illustrative props in the full build."""
import argparse
from datetime import date
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import shutil
from threading import Thread

from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright

from r1g_forest import PILOTS,ROOT,check,digest


def run(full,out,wide=False):
    check(not out.resolve().is_relative_to(ROOT),'Private QA only')
    out.mkdir(parents=True,exist_ok=True)
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self,*_):
            pass
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=full))
    Thread(target=server.serve_forever,daemon=True).start()
    host='http://127.0.0.1:'+str(server.server_port)
    snapshots=[]
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        for slug in PILOTS:
            page=b.new_page(viewport=dict(width=1152,height=760))
            page.set_default_timeout(120000)
            page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') and not r.url.startswith(host+'/') else None)
            points=json.loads((full/'data'/(slug+'_trees.geojson')).read_bytes())['features']
            plants=[p['properties'] for p in points if p['properties'].get('status')=='Alive']
            models=[p['properties'] for p in points if p['properties'].get('illustrative')]
            lamps=json.loads(next((full/'tilesets').glob('*'+slug+'/streetlights.json')).read_bytes())
            with page.expect_response('**/'+slug+'_buildings.geojson',timeout=120000):
                page.goto(host+'/?pilot='+slug)
            page.wait_for_function('document.getElementById("hud-tiles-stats").textContent.includes("Calls: ")')
            dates=sorted(set(p['observed_on'] for p in plants))
            checks=['2014-12-31',dates[0],dates[len(dates)//2],dates[-1],'2026-06-30']
            check(not page.is_checked('#toggle-census') and not page.is_checked('#toggle-illustrations'),'Opt in')
            def clock(iso):
                day=date.fromisoformat(iso)
                page.evaluate('''([year,doy])=>{
                for(const [id,n] of [["era-slider",year],["doy-slider",doy]]){
                  const e=document.getElementById(id);e.value=n;e.dispatchEvent(new Event("input"));
                }}''',[day.year,day.timetuple().tm_yday])
            def snap(name,iso,census,props,save=True):
                expected=sum(r['observed_on']<=iso for r in plants) if census else 0
                mocked=sum(r['model_start']<=int(iso[:4]) for r in models) if props else 0
                text=f'{expected} census trees · {mocked} illustrative trees · {len(lamps) if props else 0} illustrative lamps'
                actual=page.inner_text('#street-counts')
                check(actual==text,slug+' '+name+' '+actual+' != '+text)
                row=dict(slug=slug,iso=iso,name=name,counts=actual)
                if save:
                    page.evaluate('async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
                    path=out/(slug+'-'+name+'.png')
                    img=page.locator('#viewport-canvas').screenshot(path=path,timeout=120000)
                    row['sha256']=digest(img)
                    row['png']=path.name
                snapshots.append(row)
                print(slug,name,iso,actual,flush=True)
            clock(checks[-1])
            if wide:
                rect=page.locator('#viewport-canvas').bounding_box()
                page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2)
                page.mouse.wheel(0,2100)
                page.evaluate('async()=>{for(let i=0;i<6;i++)await new Promise(requestAnimationFrame)}')
                snap('off',checks[-1],False,False)
                page.check('#toggle-census')
                snap('on',checks[-1],True,False)
                page.uncheck('#toggle-census')
                snap('again',checks[-1],False,False)
                def sample(k):
                    a=np.asarray(Image.open(out/(slug+'-'+k+'.png')).convert('RGB'),dtype=np.int16)
                    return a[95:-60]
                on=sample('on')
                initial,restored=sample('off'),sample('again')
                # Mask the two HUD strips. Require a stable background and
                # a reversible increase of green in the interior of the scene.
                visible=((abs(initial-restored).max(axis=-1)<4) & (on[:,:,1]>on[:,:,0]*1.3)
                         & (on[:,:,1]>on[:,:,2]*1.15) & ((on[:,:,1]-on[:,:,0])>(initial[:,:,1]-initial[:,:,0])+20))
                n=int(visible.sum())
                snapshots[-1]['reversible_green_pixels']=n
                print(slug,n,'reversible green pixels',flush=True)
                Image.fromarray(visible).save(out/(slug+'-mask.png'))
                check(n>=100,'No conclusive visible cluster in the wider view')
                page.close()
                continue
            snap('default',checks[-1],False,False)
            page.check('#toggle-census')
            snap('census',checks[-1],True,False)
            page.check('#toggle-illustrations')
            snap('both',checks[-1],True,True)
            page.uncheck('#toggle-illustrations')
            for i,iso in enumerate(checks[:-1]):
                clock(iso)
                snap('date-'+str(i),iso,True,False,i in (0,2))
            page.uncheck('#toggle-census')
            clock(checks[-1])
            snap('restored',checks[-1],False,False)
            # This view may contain no census points. Test visible crowns separately with --wide.
            page.close()
        b.close()
    server.shutdown()
    check(not errors,str(errors))
    (out/'results.json').write_text(json.dumps(snapshots,indent=2)+'\n')
    print('No console, request or page errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('full',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument("--wide",action="store_true")
    run(**vars(cli.parse_args()))

"""Compare verified 2D captures with decoded imagery and reserved control positions."""
from argparse import ArgumentParser
from pathlib import Path
from threading import Thread
from io import BytesIO
import json
import shutil

import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
from r1o_delivery import server, digest

ROOT=Path(__file__).resolve().parents[1]
DESIGN=json.loads((ROOT/'research/r1/fifteenth/reader/design.json').read_bytes())
ORDER=[*DESIGN['controls'],'separate_3029669']
YEARS=(1924,1947,1951,1996,2024)


def compare(actual,image,box,v):
    """Inverse projection. Exclude a two-pixel margin along the crop boundary."""
    w,h,x,y,s=(v[k] for k in ('w','h','x','y','s'))
    l,b,r,t=box
    iw,ih=image.size
    left=((x-w/(2*s)-l)/(r-l))*iw
    top=((t-y-h/(2*s))/(t-b))*ih
    dx,dy=iw/(s*(r-l)),ih/(s*(t-b))
    expected=image.transform((w,h),Image.Transform.AFFINE,(dx,0,left,0,dy,top),Image.Resampling.BILINEAR)
    assert actual.size==(w,h)
    xx,yy=np.arange(w)+.5,np.arange(h)+.5
    valid=(np.minimum((iw-left)/dx-xx,xx+left/dx)>2)[None,:] & (np.minimum((ih-top)/dy-yy,yy+top/dy)>2)[:,None]
    def score(i):
        return np.array(i.filter(ImageFilter.GaussianBlur(2)),float)[valid]
    a,c=score(actual),score(expected)
    return {'mae':round(float(np.abs(a-c).mean()),2),'samples':len(a)},expected


def view(p):
    return json.loads(p.get_attribute('#m-map','data-view'))


def tap(p,x,y):
    v=view(p)
    p.locator('#m-map').tap(position={'x':v['w']/2+(x-v['x'])*v['s'],'y':v['h']/2-(y-v['y'])*v['s']})
    return view(p)['selected']


def sweep(browser,url,base,out,report):
    p=browser.new_page(viewport={'width':1180,'height':820},has_touch=True)
    p.set_default_timeout(10000)
    errors=report['errors']
    p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith((url,'data:','blob:')) else None)
    for area in ORDER:
        d=json.loads((base/'review'/area/'scene.json').read_bytes())
        subject,*xy=DESIGN['controls'].get(area,['3029669'])
        uid=next(r['id'] for r in d['records'] if r.get('bin')==subject)
        print(area,flush=True)
        p.goto(url+'?review='+area)
        p.wait_for_selector('#m-map[data-state=ready]')
        assert not p.evaluate("!!document.createElement('canvas').getContext('webgl2')")
        canvas=p.locator('#m-map')
        for y in YEARS:
            source=d['images'][str(y)]
            raw=(base/source['path']).read_bytes()
            assert digest(raw)==source['sha256']
            im=Image.open(BytesIO(raw)).convert('RGB')
            p.click('#m-fit')
            p.click(f'#m-years [value="{y}"]')
            p.wait_for_selector('#m-map[data-state=ready]')
            expected=y if y!=1947 else (1941 if area in ('charlotte_st','astoria_33_31') else 1940)
            assert view(p)['date']==str(expected)+'-07-01'
            allowed=(area!='separate_3029669' and not (area=='union_square' and y<=1955 or area=='astoria_33_31' and y==1924))
            for focus in (False,True):
                if focus:
                    p.click('#m-station')
                    assert view(p)['selected']==uid and view(p)['visible']==allowed,(area,y,view(p))
                for lines in ([False,True] if focus else [True,False]):
                    if view(p)['overlay']!=lines:p.click('#m-lines')
                    v=view(p)
                    name=f'{area}-{y}-'+('detail' if focus else 'fit')+('-lines' if lines else '-raster')
                    # Three adjacent animation frames from the actual backing store.
                    stable=canvas.evaluate("""async c=>{
                        const samples=[];
                        for(let i=0;i<3;i++){
                            await new Promise(requestAnimationFrame);
                            const pixels=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
                            samples.push(crypto.subtle.digest('SHA-256',pixels));
                        }
                        return (await Promise.all(samples)).map(buf=>Array.from(new Uint8Array(buf),
                            x=>x.toString(16).padStart(2,'0')).join(''));
                    }""")
                    assert len(set(stable))==1,name
                    raw=canvas.screenshot()
                    shot=dict(view=v,rgba_3_frames=stable,sha256=digest(raw),source=source['sha256'])
                    screen=Image.open(BytesIO(raw)).convert('RGB')
                    if not lines:
                        diff,expected_im=compare(screen,im,d['box'],v)
                        shot.update(diff)
                        assert diff["mae"]<2,(name,diff)
                        expected_im.save(out/(name+'-expected.jpg'),quality=89)
                    screen.save(out/(name+'.jpg'),quality=90)
                    report['captures'][name]=shot
            if xy and allowed:assert tap(p,*xy)==uid,(area,y,view(p))
            if y in [1947,2024]:p.screenshot(path=out/f'ui-{area}-{y}.jpg',quality=90)
        if area=='astoria_33_31':
            uid=next(r['id'] for r in d['records'] if r.get('bin')=='4008510')
            p.select_option('#m-index',uid)
            assert tap(p,-43.9201,107.8891)==uid
            assert not tap(p,-53.6416,104.8114) and not tap(p,-54.5096,105.3223)
            p.screenshot(path=out/'courtyard.jpg')
        elif area=='separate_3029669':
            p.select_option('#m-date','2026-12-26')
            assert view(p)['visible']
            p.screenshot(path=out/'separate.jpg')
        elif area=='union_square':
            for date in (1955,1956):
                p.select_option('#m-date',str(date)+'-07-01')
                assert view(p)['visible']==(date==1956)
        elif area=='charlotte_st':
            for bn in ('2124572','2124436'):
                p.select_option('#m-index',next(r['id'] for r in d['records'] if r.get('bin')==bn))
                for date in (2003,2013,2024):
                    p.select_option('#m-date',str(date)+'-07-01')
                    assert view(p)['visible']==(date==2024)
    p.close()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ('base','coded','out'):cli.add_argument(k,type=Path)
    args=cli.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    pin=digest((args.coded/'manifest.json').read_bytes())
    report={'captures':{},'errors':[],'pin':pin}
    with server(args.coded,pin) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        report.update(browser=b.version,dpr=1,viewport=[1180,820],webgl=False)
        try:
            sweep(b,f'http://127.0.0.1:{host.server_port}/',args.base,args.out,report)
            assert not report['errors']
        finally:
            print(report['errors'])
            (args.out/'captures.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            host.shutdown()

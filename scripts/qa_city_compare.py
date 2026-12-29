"""Private offline browser verification of the city comparison app."""
from pathlib import Path
import json
import argparse
import hashlib
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from city_cases import reviews

REG=Path(__file__).resolve().parents[1]/'research/citywide'
PLACES=['union_square','astoria_33_31','charlotte_st','eastern_pkwy','SI9591-1','SI9591-2',
        'BX0291-1','BX0291-2','MN1203','MN1191','BK1602','SI0291','BX0101','QN0191','MN0401']
YEARS=[1924,1951,1996,2001,2006,2008,2024]


def serve(raw):
    class Files(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/':
                self.send_response(204)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self,*args):
            pass
    http=ThreadingHTTPServer(('127.0.0.1',0),Files)
    Thread(target=http.serve_forever,daemon=True).start()
    return http


def verify(browser,url,out,width,errors,smoke=False):
    touch=width<600
    page=browser.new_page(viewport={'width':width,'height':844 if touch else 980},
        device_scale_factor=1,has_touch=touch,is_mobile=touch,service_workers='block')
    page.set_default_timeout(20000)
    page.on('pageerror',lambda e:errors.append(str(e)[:350]))
    page.on('console',lambda e:errors.append(e.text[:350]) if e.type=='error' else None)
    page.on('request',lambda r:errors.append(r.url[:120]) if r.url.startswith('http') and not r.url.startswith(url) else None)
    page.on('response',lambda r:errors.append(str(r.status)) if r.status>=400 else None)
    page.goto(url,wait_until='load',timeout=60000)
    def ready():
        page.wait_for_function("()=>document.getElementById('stage').dataset.ready==='yes'")
        if errors:raise ValueError(str(errors))
    def tap(id):
        el=page.locator('#'+id)
        if touch: el.tap()
        else: el.click()
        ready()
    def shot(label):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        page.screenshot(path=out/f'{width}-{label}.png',scale='css',animations='disabled')
    def place(code):
        page.select_option('#place',code)
        ready()
        assert page.locator('#stage').get_attribute('data-area')==code
    def state():
        return page.locator('#stage').evaluate('el=>({...el.dataset})')
    try:
        ready()
        shot('start')
        tap('orbit')
        assert state()['mode']=='orbit',state()
        shot('mass')
        print(width,state(),flush=True)
        if smoke:
            for code in PLACES[1:4]:
                place(code)
                shot(code+'-mass')
            return {}
        if touch:
            for name in PLACES[:4]:
                place(name)
                box=page.locator('#webgl').bounding_box()
                x,y=round(box['x']+box['width']/2),round(box['y']+box['height']/2)
                cdp=page.context.new_cdp_session(page)
                def gesture(start,end):
                    for step in range(7):
                        pts=[dict(id=i+1,x=round(x+s+(e-s)*step/6),y=y)
                             for i,(s,e) in enumerate(zip(start,end))]
                        cdp.send('Input.dispatchTouchEvent',dict(type='touchStart' if step==0 else 'touchMove',touchPoints=pts))
                    cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
                shot(name+'-3d')
                start=state()
                gesture([-40],[40])
                assert abs(float(state()['azimuth'])-float(start['azimuth']))>.02
                gesture([-40,40],[-75,75])
                assert float(state()['zoom'])>float(start['zoom'])*1.3
                shot(name+'-zoom')
                tap('fit')
                assert abs(float(state()['zoom'])-float(start['zoom']))<.0001
                tap('plan');shot(name+'-outlines')
                tap('orbit')
                print('Gestures',name,flush=True)
            place('astoria_33_31')
            for view in ('plan','orbit'):
                tap(view)
                el=page.locator('#map' if view=='plan' else '#webgl')
                for dx,dy in [(0,0),(-40,0),(15,18),(-35,-20),(75,-18),(-78,35),(28,54),(-12,58)]:
                    el.tap(position={'x':box['width']/2+dx,'y':box['height']/2+dy})
                    if state().get('picked'):break
                assert state().get('picked'),('pick failed',view)
                shot('picked-'+view)
            tap('plan')
            for name in PLACES[4:]:
                place(name)
                for yr in ([1951,1996,2024] if '-' in name else [2001]):
                    tap('y'+str(yr))
                    shot(name+'-'+str(yr))
            place('MN1191');tap('y2001')
            assert 'Blank white' in page.inner_text('#message')
            page.fill('#search','zz-nothing')
            assert state()['ready']=='empty' and not page.inner_text('#links')
            page.fill('#search','');ready()
            page.select_option('#group','Bronx');ready()
            place('QN0151')
            assert 'Bronx' in page.text_content('#region')
            page.select_option('#group','Islands');ready()
            assert page.locator('#place option').count()==4
            place('SI9591-1')
            assert page.locator('#source img').count()>0
            assert page.locator('#source details').count()==page.locator('#source img').count()+1
            assert '0 outlines' in page.inner_text('#help')
            tap('orbit')
            assert 'flat plane' in page.inner_text('#help')
            tap('y1996')
            assert 'No usable aerial' in page.inner_text('#help')
            tap('y1951')
            assert page.locator('#scope').bounding_box()['y']<800
            page.locator('#source summary').first.tap()
            assert page.locator('#source details').first.locator('p').first.inner_text().strip()
            shot('island-source')
            page.locator('#evidence button').tap()
            assert page.locator('#scope').input_value()=='dated'
            assert not errors
            return dict(width=width,gestures=PLACES[:4],picking=['plan','orbit'],blank=True)
        tap('photo')
        pairs=[]
        for name in PLACES[:8]:
            place(name)
            for y in YEARS:
                tap('y'+str(y))
                assert reviews()[name][str(y)] in page.text_content('#evidence')
                code=name+'-'+str(y)
                page.locator('#map').screenshot(path=out/(code+'-aerial.png'),scale='css')
                page.select_option('#scope','dated')
                if state()['mode']!='plan':tap('plan')
                page.locator('#map').screenshot(path=out/(code+'-dated.png'),scale='css')
                r=dict(area=name,year=y,count=int(state()['count']))
                tap('orbit')
                r['volumes']=int(state()['volumes'])
                page.locator('#webgl').screenshot(path=out/(code+'-3d.png'),scale='css')
                pairs.append(r)
                tap('photo')
            print('Compared',name,flush=True)
        if errors:raise ValueError(errors)
        return dict(width=width,pairs=pairs)
    finally:
        if errors:print(errors,flush=True)
        page.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('html',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--smoke',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(REG.parents[1]):
        parser.error('Enable assertions and choose a private folder')
    raw=args.html.read_bytes()
    http=serve(raw)
    out=args.out
    out.mkdir(exist_ok=True,parents=True)
    report=dict(html=hashlib.sha256(raw).hexdigest(),tests=[],errors=[],passed=False)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            report['chromium']=browser.version
            for w in (390,1360):
                report['tests'].append(verify(browser,'http://127.0.0.1:'+str(http.server_port)+'/',out,
                                               w,report['errors'],args.smoke))
            browser.close()
        if report['errors']:raise ValueError('Unexpected errors')
        report['passed']=True
    finally:
        http.shutdown()
        report['screens']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob('*.png'))}
        (out/'result.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()

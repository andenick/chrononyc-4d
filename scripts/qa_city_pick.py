"""Tap both views across the four original pilot areas on a narrow handset."""
from pathlib import Path
import argparse
import json
import hashlib
import shutil

from playwright.sync_api import sync_playwright
from qa_city_compare import serve,PLACES,REG


def check(html,out):
    raw=html.read_bytes()
    http=serve(raw)
    url='http://127.0.0.1:'+str(http.server_port)+'/'
    findings=[]
    errors=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page=browser.new_page(viewport={'width':360,'height':800},has_touch=True,is_mobile=True)
            page.on('pageerror',lambda e:errors.append(str(e)[:250]))
            page.on('console',lambda e:errors.append(e.text[:250]) if e.type=='error' else None)
            page.on('request',lambda r:errors.append(r.url[:120]) if r.url.startswith('http') and not r.url.startswith(url) else None)
            page.goto(url,timeout=90000)
            page.wait_for_selector('#stage[data-ready=yes]')
            for code in PLACES[:4]:
                page.select_option('#place',code)
                page.wait_for_selector(f'#stage[data-area="{code}"][data-ready=yes]')
                for mode in ('plan','orbit'):
                    page.locator('#'+mode).tap()
                    stage=page.locator('#stage')
                    el=page.locator('#map' if mode=='plan' else '#webgl')
                    rect=el.bounding_box()
                    if rect['x']<0 or rect['x']+rect['width']>361:
                        raise ValueError('Canvas overflow')
                    for x,y in [(.645,.424),(.456,.566),(.32,.65),(.7,.55),(.3,.6),(.25,.35),(.8,.45),(.6,.4),(.21,.68),
                                (.37,.38),(.52,.48),(.38,.72),(.5,.55),(.63,.57),(.6,.75)]:
                        el.tap(position=dict(x=rect['width']*x,y=rect['height']*y))
                        if stage.get_attribute('data-picked'):break
                    record=stage.get_attribute('data-picked')
                    detail=page.locator('#pick').inner_text()
                    if not record or 'BIN' not in detail:
                        raise ValueError('No record hit '+mode+' '+code)
                    page.screenshot(path=out/f'{code}-{mode}.png')
                    findings.append(dict(place=code,mode=mode,record=record,position=[x,y],detail=detail))
                    page.locator('#y1951').tap()
                    page.wait_for_selector('#stage[data-ready=yes][data-year="1951"]')
                    if stage.get_attribute('data-picked'):
                        raise ValueError('Old pick carried across year')
                    page.locator('#y2024').tap()
                    page.wait_for_selector('#stage[data-ready=yes][data-year="2024"]')
                print('Plan and 3D picks',code,flush=True)
            browser.close()
    finally:
        http.shutdown()
    if errors or len(findings)!=8:
        raise ValueError(errors)
    result=dict(html=hashlib.sha256(raw).hexdigest(),touch=True,width=360,height=800,
                selected=findings,errors=errors)
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html',type=Path)
    ap.add_argument('out',type=Path)
    args=ap.parse_args()
    if args.out.resolve().is_relative_to(REG.parents[1]):
        ap.error('Choose a private output folder')
    args.out.mkdir(exist_ok=True,parents=True)
    check(args.html,args.out)

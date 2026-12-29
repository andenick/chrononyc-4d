"""Check all 56 3D states and four map swipes against the larger edition."""
import argparse
import json
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright
from city_frames import REG, private_root, digest, read
from city_survey_pilots import PILOTS
from qa_city_compare import serve


def run(html,out):
    raw=html.read_bytes()
    out=private_root(out)
    out.mkdir(exist_ok=True,parents=True)
    errors=[]
    http=serve(raw)
    url=f'http://127.0.0.1:{http.server_port}/'
    report=dict(html=digest(raw),width=360,height=812,touch=True,draft=False,errors=errors,passed=False,screens={})
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                        args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=b.new_page(viewport=dict(width=360,height=812),is_mobile=True,has_touch=True,service_workers='block')
            p.on('pageerror',lambda e:errors.append(str(e)[:240]))
            p.on('console',lambda e:errors.append(e.text[:240]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append('Unexpected request') if r.url.startswith('http') and not r.url.startswith(url) else None)
            p.goto(url,timeout=60000)
            p.context.set_offline(True)
            p.wait_for_selector('#stage[data-ready=yes]')
            def ready(code,year,mode):
                p.wait_for_selector(f'#stage[data-ready=yes][data-area="{code}"][data-year="{year}"][data-mode="{mode}"]')
                if p.evaluate('document.documentElement.scrollWidth>innerWidth+1'):
                    raise ValueError('Overflow')
            def shot(name):
                p.locator('#stage').evaluate("el=>el.scrollIntoView({block:'center'})")
                report['screens'][name]=digest(p.screenshot(path=out/(name+'.png')))
            for code in PILOTS:
                p.select_option('#place',code)
                p.wait_for_selector(f'#stage[data-area="{code}"][data-ready=yes]')
                p.tap('#survey')
                ready(code,1924,'survey')
                if p.inner_text('#surveyNote')!=read(REG/'early-views.json')['captures'][code]['note']:
                    raise ValueError('Wrong note')
                shot(code+'-map')
                p.tap('#orbit')
                for r in read(REG/'phase-views.json')['captures'][code]:
                    y=r['year']
                    p.tap('#y'+str(y))
                    ready(code,y,'orbit')
                    state=p.locator('#stage').evaluate('el=>({...el.dataset})')
                    if (int(state['count']),int(state['volumes']),int(state['calls']))!=(r['outlines'],r['volumes'],r['calls']):
                        raise ValueError((code,y,state))
                    shot(code+'-'+str(y))
                print(code,flush=True)
            b.close()
        if errors or len(report['screens'])!=60:
            raise ValueError(errors)
        report['passed']=True
    finally:
        http.shutdown()
        (out/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('html',type=Path)
    p.add_argument('out',type=Path)
    run(**vars(p.parse_args()))

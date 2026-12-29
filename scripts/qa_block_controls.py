"""Exercise the compact and full readers, including all open archival comparisons."""
import argparse
import json
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright
from city_frames import private_root, read, digest, REG
from qa_city_compare import serve


def exercise(p,out,view,touch,compact):
    p.set_default_timeout(45000)
    def ready(code,year,mode):
        p.wait_for_selector(f'#stage[data-area="{code}"][data-year="{year}"][data-mode={mode}][data-ready=yes]')
    def require(ok,msg):
        if not ok:
            raise ValueError(msg)
    def click(k):
        (p.tap if touch else p.click)('#'+k)
    def shot(k):
        require(not p.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'Overflow '+k)
        p.screenshot(path=out/f'{view}-{k}.png')
    def aim():
        p.locator('#stage').evaluate("el=>el.scrollIntoView({block:'center'})")
    def state(k):
        return p.get_attribute('#stage','data-'+k)
    ready('union_square',1924,'plan')
    shot('home')
    click('openSources')
    require(p.is_visible('#blockSources'),'No sources')
    scan={r['name']:r for r in read(REG/'block-archive.json')['records']}
    seen=set()
    for site,total in [('BK0261',12),('charlotte_st',15)]:
        p.select_option('#sourcePlace',site)
        require(p.locator('#sourceItem option').count()==total,'Reference total')
        for i in range(total):
            p.evaluate("()=>Promise.all(['archivePicture','pairedPhoto'].map(id=>document.getElementById(id).decode()))")
            key=p.input_value('#sourceItem')
            record=scan[key]
            require(p.inner_text('#archiveReading')==record['note'] and key not in seen and site==record['site'],'Reading '+key)
            require(p.get_attribute('#archiveCredit a','href')==record['url'],'Link '+key)
            require(p.evaluate("()=>{const e=document.getElementById('blockSources');return e.scrollWidth<=e.clientWidth+1}"),'Dialog overflow')
            if (view==1360 and not compact) or i<2:
                shot(site+'-'+str(i))
            seen.add(key)
            click('newerRef')
    require(len(seen)==27,'References')
    p.select_option('#sourceDate','1924')
    click('toBlock')
    ready('charlotte_st',1924,'orbit')
    require(state('volumes')=='6','Pilot')
    aim()
    shot('charlotte')
    p.select_option('#place','QN1001')
    ready('QN1001',1924,'orbit')
    require(state('start')=='1920' and state('count')=='96','Focus 1920')
    click('noStart')
    require(state('count')=='1','1920 sensitivity')
    aim()
    shot('omit')
    require(p.get_attribute('#replay','href')=='#QN1001/1924/orbit/dated/omit/1920','Test link')
    click('oneStart')
    require(state('count')=='95','Only 1920')
    click('allStarts')
    p.evaluate("()=>location.hash='QN1101/1924/orbit/dated/omit/1920'")
    ready('QN1101',1924,'orbit')
    require(state('volumes')=='0' and '0 volumes' in p.inner_text('#message'),'Zero label')
    click('allStarts')
    require(state('volumes')=='68','Restore all')
    p.evaluate("()=>location.hash='astoria_33_31/1924/photo/dated'")
    ready('astoria_33_31',1924,'photo')
    click('focusBlock')
    require(state('magnification')=='4','Focus')
    aim()
    shot('focus')
    click('plan')
    require(state('magnification')=='4','Keep plan focus')
    aim()
    shot('focused-plan')
    b=p.locator('#map').bounding_box()
    for x,y in [(.5,.5),(.54,.46),(.49,.51),(.51,.51),(.57,.45),(.48,.58),(.44,.54),(.33,.45)]:
        (p.touchscreen.tap if touch else p.mouse.click)(b['x']+b['width']*x,b['y']+b['height']*y)
        if state('picked'):break
    require(state('picked') and 'DOITT' in p.inner_text('#pick'),'Focus picking')
    click('y1951')
    ready('astoria_33_31',1951,'plan')
    require(state('magnification')=='4' and not state('picked'),'Year')
    click('fit')
    require(state('magnification')=='1','Fit')
    click('photo')
    click('map')
    require(state('magnification')=='2','Tap zoom')
    click('survey')
    ready('astoria_33_31',1924,'survey')
    require(state('survey')=='divide','Map')
    click('plan')
    click('orbit')
    require(state('volumes')=='212','Astoria dated view')
    p.select_option('#startYear','1923')
    click('noStart')
    require(state('count')=='143','1923 holdout')
    click('y2024')
    ready('astoria_33_31',2024,'orbit')
    require(state('start')=='1923' and state('test')=='omit','Stay on year test')
    p.select_option('#place','eastern_pkwy')
    ready('eastern_pkwy',2024,'orbit')
    require(state('test')=='all' and state('volumes')=='70','Reset between places')
    click('y1924')
    ready('eastern_pkwy',1924,'orbit')
    require(state('volumes')=='49' and 'Arch omitted' in p.inner_text('#totals'),'Arch')
    p.select_option('#place','QN8492')
    ready('QN8492',1924,'orbit')
    require('transparent' in p.inner_text('#message'),'1924 gap')
    click('y1951')
    ready('QN8492',1951,'orbit')
    require('unavailable' in p.inner_text('#message'),'1951 gap')
    aim()
    shot('gap')
    if not compact:
        p.evaluate("()=>location.hash='BX0902/1924/photo/dated'")
        ready('BX0902',1924,'photo')
        require('Bright scan lines' in p.inner_text('#message'),'Soundview band')
        aim()
        shot('soundview')
        p.select_option('#group','20 close-ups')
        require(p.locator('#place option').count()==20,'Collection')
        p.fill('#search','zznomatch')
        require(state('ready')=='empty' and not p.is_visible('#detailNote'),'Stale card')


def run(html,out,widths):
    out=private_root(out)
    out.mkdir(exist_ok=True,parents=True)
    raw=html.read_bytes()
    proof=read(html.with_suffix('.json'))
    if proof['html']!=digest(raw):
        raise ValueError('Wrong build')
    http=serve(raw)
    url=f'http://127.0.0.1:{http.server_port}/'
    errors=[]
    report=dict(html=proof['html'],draft=proof['draft'],passed=False,errors=errors,widths=widths,archive=27)
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                    args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            for width in widths:
                touch=width<600
                p=b.new_page(viewport=dict(width=width,height=812 if touch else 1080),is_mobile=touch,
                             has_touch=touch,service_workers='block')
                p.on('pageerror',lambda e:errors.append(str(e)[:240]))
                p.on('console',lambda e:errors.append(e.text[:240]) if e.type=='error' else None)
                p.on('request',lambda r:errors.append('Unexpected request') if r.url.startswith('http') and not r.url.startswith(url) else None)
                p.goto(url,timeout=90000)
                p.context.set_offline(True)
                try:
                    exercise(p,out,width,touch,proof['compact'])
                except Exception:
                    p.screenshot(path=out/'failed.png')
                    raise
                p.close()
                print(width,flush=True)
            b.close()
        if errors:
            raise ValueError(errors)
        report['passed']=True
    finally:
        http.shutdown()
        report['screens']={f.name:digest(f.read_bytes()) for f in sorted(out.glob('*.png'))}
        (out/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('html','out'):
        p.add_argument(key,type=Path)
    p.add_argument('--widths',type=int,nargs='+',default=[360,390,1360])
    run(**vars(p.parse_args()))

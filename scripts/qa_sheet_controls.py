"""Test the private atlas offline, record touch and desktop controls, sweep the four dates."""
import argparse
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

from city_block_sources import PILOTS
from city_frames import private_root, read, digest
from qa_city_compare import serve
from qa_city_sheets import FLAGS, model, open_reader


def require(result,label):
    if not result:
        raise ValueError(label)


def sweep(p, data):
    """All 220 date choices, including deliberate gaps. Check counts on the rendered plan."""
    out = []
    cases = data['phase']['cases']
    for r in data['atlas']['cards']:
        code, key = r['code'], r['key']
        checks = p.evaluate("""async key=>{
            const $=id=>document.getElementById(id), s=$('stage').dataset
            const pause=()=>new Promise(done=>setTimeout(done,15))
            async function wait(){
              for(let i=0;i<450 && s.ready!=='yes';i++)await pause()
              if(s.ready!=='yes')throw Error('Timed out at '+key)
            }
            $('mapPick').value=key
            $('mapPick').dispatchEvent(new Event('change'))
            await Promise.all([$('atlasCrop').decode(),$('wholePrint').decode(),wait()])
            $('scenePlan').click()
            const rows={}
            for(const y of [1924,1951,1996,2024]){
              $('s'+y).click()
              await wait()
              await pause()
              if(+s.year!==y||s.mode!=='plan'||$('s'+y).getAttribute('aria-pressed')!=='true'||
                 document.documentElement.scrollWidth>innerWidth||$('sheets').dataset.card!==key)
                throw Error('Incorrect year, overflow or stale card at '+key+'/'+y)
              rows[y]=[s.area,+s.count,$('message').textContent]
            }
            return rows
        }""",key)
        for y,(area,count,warning) in checks.items():
            require(area==code and count==cases[code][y]['outlines'], (key,code,y,count))
            out.append([key,code,int(y),count,warning])
        if len(out)%40==0:
            print('Checked',len(out),flush=True)
    require(len(out)==220,'date count')
    return out


def control(p, out, width, compact, data):
    shots = {}
    taps = []
    touch = width<500
    p.set_default_timeout(8500)
    def click(id):
        (p.tap if touch else p.click)('#'+id)
    def shot(name):
        p.wait_for_timeout(140)
        require(p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (width,name))
        file = f'{width}-'+name+'.png'
        shots[file] = digest(p.screenshot(path=out/file))
    def ready(code,year,mode):
        p.wait_for_function("""([c,y,m])=>{
           let s=document.getElementById('stage').dataset
           return s.area===c&&s.ready==='yes'&&+s.year===y&&s.mode===m
        }""",arg=[code,year,mode])
    def ed(label):
        p.wait_for_function("""x=>document.getElementById('edCount').textContent.startsWith(x+' of')""",arg=label)
    def check_hash(part):
        p.wait_for_function('v=>location.hash===v',arg=part)
    def state(k):
        return p.get_attribute('#stage','data-'+k)
    ready('union_square',1951,'photo')
    shot('home')
    click('sheetButton')
    require(p.is_visible('#cropBox') and not p.is_visible('#atlasCrop'),'locator')
    shot('locator')
    click('zoomPrint')
    click('zoomTwo')
    require(p.evaluate("document.getElementById('bigPicture').scrollWidth>innerWidth*.8"),'zoom')
    shot('zoom')
    click('zoomClose')
    click('cropButton')
    p.select_option('#mapGroup','coast')
    require(p.locator('#mapPick option').count()==14,'Coast Survey')
    click('mapForward')
    ready('MN0191',1924,'photo')
    check_hash('#pair/C05/1924/photo')
    shot('governors')
    click('mapBack')
    ready('MN1191',1924,'photo')
    click('jump3d')
    require(state('volumes')=='0' and '0 volumes' in p.inner_text('#caseTotals'),'flat')
    shot('flat')
    p.select_option('#mapGroup','all')
    require(p.locator('#mapPick option').count()==55,'collection')
    for key,code in zip(('MN04','QN04','BX04','BK02'),PILOTS,strict=True):
        p.select_option('#mapPick',key)
        ready(code,1951,'photo')
        click('jump3d')
        ready(code,1951,'orbit')
        check_hash('#pair/'+key+'/1951/orbit')
        require(int(state('volumes'))==data['phase']['cases'][code]['1951']['volumes'],code)
        shot(key)
        b = p.locator('#webgl').bounding_box()
        for x,y in [(.5,.5),(.35,.6),(.61,.45),(.33,.35),(.48,.66),(.63,.53),(.22,.56),(.66,.66)]:
            (p.touchscreen.tap if touch else p.mouse.click)(b['x']+b['width']*x,b['y']+b['height']*y)
            p.wait_for_timeout(50)
            if state('picked'):
                break
        if state('picked'):
            require('DOITT' in p.inner_text('#atlasPicked'),'picked text')
            taps.append([key,state('picked')])
        click('s2024')
        ready(code,2024,'orbit')
        require(not state('picked'),'stale selection')
        click('scenePlan')
        ready(code,2024,'plan')
        click('scenePhoto')
        click('map')
        require(state('magnification')=='2','tap zoom')
        click('resetPair')
        require(state('magnification')=='1','reset')
        click('sceneOrbit')
        click('browseBuilding')
        ready(code,2024,'orbit')
        check_hash('#'+code+'/2024/orbit/dated')
        click('sheetsTab')
        ready(code,1951,'photo')
    require(len(taps)>=2,('selection',taps))
    click('edTab')
    ed('10,844')
    click('edNext')
    require(p.locator('#edList article').count()==24,'pagination')
    for status,n in [('open','71'),('read','32'),('fix','2')]:
        p.select_option('#districtStatus',status)
        ed(n)
    corrected = p.inner_text('#edList')
    require('Audubon Ave.' in corrected and 'Bard Ave.' in corrected and
            'Sharon' not in corrected and 'Queens borough' not in corrected,'district summary')
    shot('corrections')
    click('edClear')
    p.fill('#districtQuery','ED 3-823')
    ed('1')
    require('3-823' in p.inner_text('#edList'),'exact')
    p.fill('#districtQuery','NY-1950-41-1695')
    p.wait_for_function("document.querySelector('#edList article')?.dataset.district==='41-1695'")
    require(not p.locator('#edList a').count(),'conflict')
    shot('gap')
    p.fill('#districtQuery','43-35')
    p.wait_for_function("document.getElementById('edList').textContent.includes('Possible index conflict')")
    require('Fort Tilden' not in p.inner_text('#edList'),'unreviewed district')
    shot('suspect')
    p.fill('#districtQuery','Charlotte')
    p.select_option('#districtBoro','Bronx')
    p.wait_for_function("document.getElementById('edList').textContent.toLowerCase().includes('charlotte')")
    shot('charlotte')
    p.locator('#edList button').first.click()
    require(p.input_value('#mapGroup')=='Bronx','county')
    click('caseEra')
    require(p.locator('#topic option').count()==12 and p.locator('#eraArea option').count()==270,'index')
    p.select_option('#eraArea','BK0101')
    for i in range(1,11):
        click('era'+str(i))
        require(p.locator('#era'+str(i)).evaluate('el=>el.scrollWidth<=el.clientWidth'), 'era label')
        p.select_option('#topic',str(i-1))
        check_hash(f'#history/BK0101/E{i:02d}/T{i:02d}')
        require(p.inner_text('#eraRoute') and p.inner_text('#eraTask'),'empty')
        if i in [1,4,10]:
            shot('era'+str(i))
    p.select_option('#topic','11')
    require('BK0101/E10/T12' in p.inner_text('#questionKey'),'question')
    if compact:
        require('full edition' in p.inner_text('#eraActions'),'unavailable window')
    p.evaluate("location.hash='history/union_square/E08/T11'")
    p.wait_for_function("document.getElementById('eraArea').value==='union_square'")
    require('Additional' in p.text_content('#questionKey'),'pilot')
    p.locator('#eraActions button').first.click()
    ready('union_square',1951,'orbit')
    require(p.locator('#place option').count()==(57 if compact else 270),'windows')
    shot('explorer')
    p.evaluate("location.hash='pair/QN14/1951/photo'")
    ready('QN8492',1951,'photo')
    require('No imagery' in p.inner_text('#message') and 'unavailable' in p.inner_text('#caseTotals'),'aerial gap')
    click('s1996')
    ready('QN8492',1996,'photo')
    shot('replacement')
    return dict(width=width,touch=touch,picks=taps,shots=shots)


def run(html,out):
    out = private_root(out)
    out.mkdir(exist_ok=True)
    raw = html.read_bytes()
    receipt = read(html.with_suffix('.json'))
    data = model(raw,receipt)
    compact = receipt['compact']
    errors = []
    result = dict(html=digest(raw),draft=False,passed=False,errors=errors,controls=[])
    http = serve(raw)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=shutil.which('chromium'),args=FLAGS)
            for width in ((360,) if compact else (390,1366)):
                p = open_reader(b,http,width,844 if width<500 else 976,errors)
                try:
                    info = control(p,out,width,compact,data)
                    print(width,info['picks'],flush=True)
                    result['controls'].append(info)
                    if width<500:
                        result['dates'] = sweep(p,data)
                except Exception:
                    print(p.url,errors[:3],flush=True)
                    p.screenshot(path=out/'failed.png')
                    raise
                p.close()
            b.close()
        result['passed'] = not errors
    finally:
        http.shutdown()
        http.server_close()
        (out/'report.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
    require(result['passed'],errors[:3])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('html',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))

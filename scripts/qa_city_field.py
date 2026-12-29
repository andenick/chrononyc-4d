"""Exercise the private field reader on a narrow touch display and desktop."""
from pathlib import Path
import argparse
import json
import shutil
from playwright.sync_api import sync_playwright
from qa_city_compare import serve
from city_frames import private_root, digest, REG, read
from city_field import MARKER

VERIFY = """async (rows)=>{
 const articles=Array.from(document.querySelectorAll('#library article'));
 if(articles.length!==rows.length)throw Error('Archive length');
 for(let [i,r] of rows.entries()){
   const a=articles[i], text=a.textContent, im=a.querySelector('img');
   if(a.dataset.id!==r.id||!text.includes(r.title)||!text.includes(r.limit)||!text.includes(r.observation)
      ||!text.includes(r.author)||!text.includes(r.rights)||a.querySelector('a').href!==new URL(r.url).href)
         throw Error('Card '+r.id);
   if(Boolean(im)!==r.preview||!im&&!text.includes('withheld'))throw Error('Rights '+r.id);
   if(im){im.loading='eager';await im.decode();if(!im.naturalWidth)throw Error('Image '+r.id)}
 }
 return {records:articles.length,previews:articles.filter(a=>a.querySelector('img')).length}
}"""


def test_ui(browser, url, folder, data, width, errors):
    touch=width<600
    page=browser.new_page(viewport=dict(width=width, height=812 if touch else 960),
                          is_mobile=touch, has_touch=touch, service_workers='block')
    page.set_default_timeout(20000)
    page.on('pageerror',lambda e:errors.append(str(e)[:240]))
    page.on('console',lambda e:errors.append(e.text[:240]) if e.type=='error' else None)
    page.on('request',lambda r:errors.append(r.url[:130]) if r.url.startswith('http') and not r.url.startswith(url) else None)
    page.goto(url,timeout=90000)
    find=page.locator
    def shot(name):
        page.screenshot(path=folder/f'{width}-{name}.png',animations='disabled')
        assert page.evaluate("""()=>[document.documentElement,document.querySelector('#field')].every(
            e=>e.scrollWidth<=e.clientWidth+2)"""), ('Width',width,name)
    def press(sel):
        el=find(sel)
        if touch:
            el.tap()
        else:
            el.click()
    def ready(key):
        page.wait_for_selector(f'#stage[data-ready=yes][data-area="{key}"]')
    ready('union_square')
    shot('home')
    press('#fieldOpen [data-tab=map]')
    assert find('#boroughPlot path').count()==262 and find('#placeList button').count()==270
    shot('map')
    page.select_option('#subset','gaps')
    gap_count=find('#placeList button').count()
    assert gap_count==len([r for r in data['index'] if any(
        f['coverage']<1 or f['white']>=.999 for f in r['frames'].values())])
    page.select_option('#subset','scans')
    scans={f['code'] for f in read(REG/'frame-qa.json')['anomalies']
           if f['coverage']==1 and f['white']<.999 and (f['white']>.08 or f['white_rows'] or f['white_columns'])}
    assert set(find('#placeList button').evaluate_all('(buttons)=>buttons.map(b=>b.dataset.code)'))==scans
    case='#placeList [data-code="MN0191"]'
    assert 'Scan review 2001–02' in page.inner_text(case)
    press(case)
    ready('MN0191')
    press('#y2001')
    page.wait_for_selector('#stage[data-ready=yes][data-year="2001"]')
    assert 'Bright scan lines' in page.inner_text('#message')
    press('#fieldOpen [data-tab=map]')
    page.select_option('#subset','empty')
    assert find('#placeList button').count()==20
    page.select_option('#subset','local')
    page.fill('#needle','Hoffman')
    press('#placeList [data-code="SI9591-1"]')
    ready('SI9591-1')
    press('#y1924')
    page.wait_for_selector('#stage[data-ready=yes][data-year="1924"]')
    press('#orbit')
    assert find('#stage').get_attribute('data-mode')=='orbit'
    shot('island')
    press('#localSources button')
    page.wait_for_selector('#library article[data-id="sheet-SI9591-1"]')
    assert find('#library article[data-id="local-hist-h28"] img').count()==0
    shot('near')
    press('#field [data-tab=archive]')
    expect=[dict({k:r[k] for k in ('id','title','limit','author','observation','rights','url')},
                 preview='src' in r) for r in data['field']['archive']]
    stats=page.evaluate(VERIFY,expect)
    assert stats==dict(records=297,previews=280)
    page.select_option('#subset','survey')
    page.select_option('#where','BK')
    assert find('#library article').count()==1
    shot('survey')
    press('#library article button')
    ready('BK1091')
    assert find('#stage').get_attribute('data-year')=='1924'
    assert data['reviews']['BK1091']['1924'] in page.inner_text('#evidence')
    press('#fieldOpen [data-tab=archive]')
    press('#field [data-tab=landscape]')
    assert find('#library article').count()==len(data['field']['landscape'])
    page.fill('#needle','Delaware')
    assert find('#library article').count()>=1
    shot('land')
    press('#field [data-tab=map]')
    page.select_option('#where','Bronx')
    page.fill('#needle','QN0151')
    assert find('#placeList button').count()==1
    press('#placeList button')
    ready('QN0151')
    page.fill('#search','missing-zzz')
    assert page.get_attribute('#stage','data-ready')=='empty'
    for k in ('#localSources','#links','#evidence','#source','#info'):
        assert not page.inner_text(k), (k, page.inner_text(k))
    page.fill('#search','')
    ready('union_square')
    press('#fieldOpen [data-tab=map]')
    page.evaluate('''() => document.querySelector('#boroughPlot [data-code="QN0302"]').dispatchEvent(new MouseEvent('click'))''')
    ready('QN0302')
    press('#y1951')
    page.wait_for_selector('#stage[data-ready=yes][data-year="1951"]')
    press('#evidence button')
    assert page.input_value('#scope')=='dated'
    shot('dated')
    assert page.get_attribute('#replay','href')=='#QN0302/1951/orbit/dated'
    page.evaluate("location.hash='astoria_33_31/1924/orbit/dated'")
    ready('astoria_33_31')
    assert page.get_attribute('#stage','data-volumes')=='212'
    assert page.input_value('#scope')=='dated'
    page.evaluate("location.hash='MN1191/2001/photo/now'")
    ready('MN1191')
    assert 'Blank white' in page.inner_text('#message')
    page.evaluate("location.hash='SI9591-2/1996/plan/old'")
    ready('SI9591-2')
    assert page.input_value('#scope')=='old' and page.get_attribute('#stage','data-mode')=='plan'
    assert 'missing coverage' in page.inner_text('#message')
    assert find('#library article[data-id="local-1_12"] button').count()==0
    shot('missing')
    page.close()
    return dict(width=width, gaps=gap_count, scan_windows=len(scans), **stats)


def run(html, folder, widths):
    out=private_root(folder)
    out.mkdir(parents=True,exist_ok=True)
    raw=html.read_bytes()
    data=json.loads(raw.decode().split(MARKER,1)[1].split('</script>',1)[0])
    report=dict(html=digest(raw), errors=[], checks=[], passed=False, draft=data['field']['draft'])
    http=serve(raw)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            url='http://127.0.0.1:'+str(http.server_port)+'/'
            for width in widths:
                case=test_ui(browser,url,out,data,width,report['errors'])
                print(case,flush=True)
                report['checks'].append(case)
            browser.close()
        if report['errors']:
            raise ValueError(report['errors'])
        report['passed']=True
    finally:
        http.shutdown()
        report['screens']={f.name:digest(f.read_bytes()) for f in sorted(out.glob('*.png'))}
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('html',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('--widths',type=int,nargs='+',default=[360,390,1360])
    if not __debug__:
        p.error('Enable assertions')
    run(**vars(p.parse_args()))

"""Test dated plan membership at every place, including the 1920 sensitivity case."""
import argparse
import csv
from pathlib import Path
import json
import shutil
from playwright.sync_api import sync_playwright
from city_frames import read, digest, private_root
from qa_city_compare import serve

TEST="""async expected=>{
 const $=id=>document.getElementById(id), s=$('stage').dataset
 const need=(p,m)=>{if(!p)throw Error(s.area+'/'+s.year+' '+m)}
 const select=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('change'))}
 async function wait(){
  const begin=performance.now()
  while(s.ready==='no'&&performance.now()-begin<30000)await new Promise(d=>setTimeout(d,5))
  need(s.ready==='yes','loading')
 }
 const results={}
 for(const [code,dates] of Object.entries(expected)){
   $('plan').click()
   select('place',code)
   await wait()
   need(s.area===code,'wrong area')
   const views={}
   for(const [y,entry] of Object.entries(dates)){
     $('y'+y).click()
     await wait()
     need(s.mode==='plan'&&s.year===y&&+s.count===entry.outlines&&s.test==='all','all outlines')
     const flags=$('message').textContent,focus=s.start
     if(flags.includes('No imagery')){
       const unavailable=['QN8492/1951','SI9591-1/1996','SI9591-2/1996'].includes(code+'/'+y)
       need(flags.includes(unavailable?'unavailable':'transparent'),'gap type')
     }
     const h=entry.years[focus]||0
     $('noStart').click()
     need(+s.count===entry.outlines-h,'hide')
     $('oneStart').click()
     need(+s.count===h,'only')
     $('allStarts').click()
     const n=entry.years['1920']||0
     if([...$('startYear').options].some(el=>el.value==='1920')){
       select('startYear','1920')
       $('noStart').click()
       need(+s.count===entry.outlines-n,'1920')
       $('allStarts').click()
       select('startYear',focus)
     }else need(!n,'missing option')
     const view={outlines:+s.count,focus,group:h,reported1920:n,flags}
     if(y==='1924'){
       $('orbit').click()
       need(s.mode==='orbit'&&+s.volumes===entry.volumes&&+s.calls<=2,'1924 volumes')
       view.volumes=+s.volumes
       $('noStart').click()
       need(+s.volumes===entry.volumes-(entry.raised[focus]||0),'1924 omit volumes')
       $('allStarts').click()
       $('plan').click()
     }
     views[y]=view
   }
   results[code]=views
 }
 return results
}"""


def main(html,ledger,out):
    dest=private_root(out)
    raw=html.read_bytes()
    proof=read(html.with_suffix('.json'))
    if proof['html']!=digest(raw) or proof['draft']:
        raise ValueError('Unexpected build')
    with ledger.open(encoding='utf-8-sig') as f:
        prev={r['id']:r for r in csv.DictReader(f)}
    checks=proof['checks']
    for k,dates in checks.items():
        for y,case in dates.items():
            old=prev[k+'/'+y]
            if (int(old['outlines']),int(old['volumes']))!=(case['outlines'],case['volumes']):
                raise ValueError('Prior review mismatch '+k)
    errors=[]
    report=dict(html=proof['html'],errors=errors,passed=False,views={})
    http=serve(raw)
    url=f'http://127.0.0.1:{http.server_port}/'
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                    args=['--disable-accelerated-2d-canvas','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=b.new_page(viewport=dict(width=1120,height=900),service_workers='block')
            p.on('pageerror',lambda e:errors.append(str(e)[:240]))
            p.on('console',lambda e:errors.append(e.text[:240]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append('Unexpected request') if r.url.startswith('http') and not r.url.startswith(url) else None)
            p.goto(url,timeout=90000)
            p.wait_for_selector('#stage[data-ready=yes]')
            for start in range(0,len(checks),10):
                part={k:checks[k] for k in list(checks)[start:start+10]}
                results=p.evaluate(TEST,part)
                report['views'].update(results)
                print(len(report['views']),flush=True)
            b.close()
        if errors or len(report['views'])!=(20 if proof['compact'] else 270):
            raise ValueError(errors)
        report['passed']=True
    finally:
        http.shutdown()
        dest.write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('html','ledger','out'):
        p.add_argument(k,type=Path)
    main(**vars(p.parse_args()))

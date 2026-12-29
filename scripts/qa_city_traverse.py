"""Independently traverse every place in the private reader, recording unresolved coverage."""
from pathlib import Path
import argparse
import json
from hashlib import sha256
import shutil
from playwright.sync_api import sync_playwright
from qa_city_compare import serve,REG

TEST="""async expected=>{
 const $=id=>document.getElementById(id), s=$('stage').dataset;
 const check=(ok,msg)=>{if(!ok)throw Error(msg)};
 const select=(id,value)=>{const el=$(id);el.value=value;el.dispatchEvent(new Event('change'))};
 const wait=async()=>{
   while(s.ready==='no')await new Promise(done=>setTimeout(done,2));
   check(s.ready==='yes','load failed '+s.area)
 };
 const results={places:0,dates:0,currentVolumes:0,datedVolumes:0,modelWindows:0,
  emptyWindows:[],retiredOnly:[],noAerial:[],opaqueBlank:[],partial:[],maxDraws:0};
 const ctx=$('map').getContext('2d',{willReadFrequently:true});
 check($('place').length===270,'place count');
 for(const r of expected){
   $('photo').click();
   select('place',r.code);
   await wait();
   check(s.area===r.code && $('title').innerText===r.name && $('region').textContent.includes(r.borough),r.code+' name');
   if(r.phases){
     const dates=[...$('years').querySelectorAll('button')].filter(b=>!b.hidden).map(b=>b.id.slice(1));
     check(dates.length===Object.keys(r.frames).length && dates.every(y=>Object.hasOwn(r.frames,y)),r.code+' date choices');
   }
   for(const [y,f] of Object.entries(r.frames)){
     $('y'+y).click();await wait();
     const label=r.code+'/'+y, msg=$('message').innerText;
     check(s.year===y && s.mode==='photo' && $('y'+y).getAttribute('aria-pressed')==='true',label+' label');
     const px=ctx.getImageData(0,0,1024,1024).data;
     let visible=false;
     for(let j=3;j<px.length;j+=124)if(px[j]){visible=true;break}
     if(f.coverage===0){check(!visible && msg.includes('missing'),label+' gap');results.noAerial.push(label)}
     else if(f.white>=.999){check(!visible && msg.includes('Blank white'),label+' opaque');results.opaqueBlank.push(label)}
     else {
       check(visible,label+' no pixels');
       if(f.coverage<1){check(msg.includes('Partial'),label+' partial');results.partial.push(label)}
     }
     if(r.readings){
       check($('evidence').textContent.includes(r.readings[y]),label+' visual reading');
       check($('replay').hash==='#'+label+'/photo/'+$('scope').value,label+' replay address');
       check($('evidence').querySelector('button'),label+' comparison shortcut')
     }
     results.dates++
   }
   select('scope','now');
   check(s.mode==='plan' && Number(s.count)===r.visible,r.code+' unfiltered');
   $('orbit').click();
   check(s.mode==='orbit' && Number(s.volumes)===r.current3 && Number(s.calls)<=2,r.code+' current 3D '+s.volumes);
   if(!r.current3)check($('help').textContent.includes('0 volumes'),r.code+' no model explanation');
   results.currentVolumes+=Number(s.volumes);results.maxDraws=Math.max(results.maxDraws,Number(s.calls));
   if(r.current3)results.modelWindows++;
   else if(r.old3)results.retiredOnly.push(r.code);
   else results.emptyWindows.push(r.code);
   $('plan').click();
   select('scope','old');check(Number(s.count)===r.retired_visible,r.code+' retired');
   select('scope','dated');
   $('y1951').click();await wait();
   check(Number(s.count)===r.dated,r.code+' dated '+s.count+' v '+r.dated);
   $('orbit').click();
   check(Number(s.volumes)===r.dated3,r.code+' dated volumes');
   if(r.readings && r.code==='MN0902'){
     const text=$('evidence').innerText;
     check(r.phases ? /campus/i.test(text) : text.includes('3 campus date holds'),'Campus hold explanation');
     check($('evidence').querySelectorAll('a').length===2,'Campus citations')
   }
   results.datedVolumes+=Number(s.volumes);
   results.places++
 }
 return results
}"""


def expected(stage):
    items=json.loads((stage/'payload.json').read_text())
    baseline=json.loads((REG/'frame-sources.json').read_text())['windows']
    def count(rows):
        return sum(1 for r in rows if r[2] and r[1]!='3347227')
    for x in baseline:
        rows=items[x['code']]['roofs']
        dated=[r for r in rows if r[5] and r[5]<1951 and
               ((r[7] and r[6] and r[6]>1951) or (not r[7] and not r[6]))]
        x.update(current3=count([r for r in rows if not r[7]]),
                 old3=count([r for r in rows if r[7]]),dated=len(dated),dated3=count(dated))
    return baseline


def extend_phases(source):
    """Add the independently pinned new frames and explicit editorial revisions."""
    from city_phases import REVISIONS, readings

    frames=json.loads((REG/'phase-sources.json').read_text())['frames']
    notes=readings(False)
    expected_keys={f'{code}/{y}' for code in notes for y in range(2010,2024,2)}
    if len(expected_keys)!=112 or set(frames)!=expected_keys:
        raise ValueError('Expected 16 complete seven-date additions')
    by_code={row['code']:row for row in source}
    for row in source:
        row['phases']=True
    for key,frame in frames.items():
        code,year=key.split('/')
        row=by_code[code]
        if year in row['frames'] or year in row['readings']:
            raise ValueError('Duplicate phase date '+key)
        row['frames'][year]=frame
        row['readings'][year]=notes[code][year]
    for key,reading in REVISIONS.items():
        code,year=key.split('/')
        row=by_code[code]
        if year not in row['frames'] or not reading.strip():
            raise ValueError('Invalid phase revision '+key)
        row['readings'][year]=reading

    # The two independently challenged 1951 terminal candidates are withheld.
    airport=by_code['QN8081']
    if (airport['dated'],airport['dated3'])!=(4,4):
        raise ValueError('Unexpected QN8081 register counts')
    airport.update(dated=2,dated3=2)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('html',type=Path)
    cli.add_argument('stage',type=Path)
    cli.add_argument('report',type=Path)
    cli.add_argument('--field',action='store_true')
    cli.add_argument('--phases',action='store_true',help='Verify the 2,002-date Field edition')
    args=cli.parse_args()
    if args.phases and not args.field:
        cli.error('--phases requires --field')
    raw=args.html.read_bytes()
    source=expected(args.stage)
    if args.field:
        from city_field import observations
        from city_cases import reviews
        notes={**observations({p['code']:p for p in source}),**reviews()}
        for row in source:
            row['readings']=notes[row['code']]
            if row['code']=='MN0902':
                # Independent 1951 expectation from the campus review.
                assert (row['dated'], row['dated3']) == (91,89)
                row.update(dated=88,dated3=86)
    if args.phases:
        extend_phases(source)
    http=serve(raw)
    url='http://127.0.0.1:'+str(http.server_port)+'/'
    errors=[]
    report=dict(html=sha256(raw).hexdigest(),passed=False,errors=errors)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page=browser.new_page(viewport={'width':1280,'height':920})
            page.on('pageerror',lambda e:errors.append(str(e)[:250]))
            page.on('console',lambda e:errors.append(e.text[:250]) if e.type=='error' else None)
            page.on('request',lambda r:errors.append(r.url[:120]) if r.url.startswith('http') and not r.url.startswith(url) else None)
            page.goto(url,timeout=60000)
            page.wait_for_selector('#stage[data-ready=yes]')
            totals={}
            for start in range(0,len(source),15):
                part=page.evaluate(TEST,source[start:start+15])
                for k,v in part.items():
                    totals[k]=max(totals.get(k,0),v) if k=='maxDraws' else totals.get(k,[] if isinstance(v,list) else 0)+v
                print(totals['places'],totals['dates'],flush=True)
            report.update(totals)
            browser.close()
        if errors or totals['places']!=270 or totals['dates']!=(2002 if args.phases else 1890):
            raise ValueError('Incomplete or browser errors')
        report['passed']=True
    finally:
        http.shutdown()
        args.report.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()

"""Compare the actual aerial, candidate plan and WebGL canvases, before and after review."""
import argparse
import base64
import json
from pathlib import Path
import shutil
from io import BytesIO

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from city_frames import REG, YEARS, private_root, digest, read
from city_field import MARKER
from city_phase_sources import AREAS, DATES
from city_phases import comparisons,readings
from qa_city_compare import serve
from qa_city_scenes import sheet

RENDER="""async ({code,years,expected})=>{
 const $=id=>document.getElementById(id),s=$('stage').dataset;
 const ok=(p,msg)=>{if(!p)throw Error(code+' '+msg)};
 const select=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('change'))};
 const wait=async()=>{
  const start=performance.now();
  while(s.ready==='no'&&performance.now()-start<20000)await new Promise(done=>setTimeout(done,8));
  ok(s.ready==='yes' && s.area===code,'load')
 };
 $('photo').click();select('changes',code);await wait();select('scope','dated');
 ok($('place').length===16 && document.querySelectorAll('#years button:not([hidden])').length===14,'selector');
 const out=document.createElement('canvas');out.width=960;out.height=320;
 const ctx=out.getContext('2d',{alpha:false,willReadFrequently:true});
 ctx.imageSmoothingQuality='high';
 function draw(id,n){
   $(id).click();
   const surface=id==='orbit'?$('webgl'):$('map');
   ok(!surface.hidden&&s.mode===id,'render mode');
   ctx.fillStyle='#203835';ctx.fillRect(n*320,0,320,320);
   ctx.drawImage(surface,n*320,0,320,320)
 }
 const frames=[];
 for(const y of years){
   const row=expected[y];
   $('photo').click();$('y'+y).click();await wait();
   ok(+s.year===y&&$('scope').value==='dated','wrong year');
   ok($('replay').hash==='#'+code+'/'+y+'/photo/dated','address');
   draw('photo',0);draw('plan',1);draw('orbit',2);
   ok(+s.count===row.outlines && +s.volumes===row.volumes,'wrong counts '+y+' '+s.count+' '+s.volumes);
   ok((s.deck==='aerial')===row.deck,'deck '+y);
   ok(+s.calls===(row.volumes?2:1)&&Number(s.zoom)===.735,'draws');
   const a={year:y,outlines:+s.count,volumes:+s.volumes,calls:+s.calls,deck:s.deck,warning:$('message').textContent,
       zoom:+s.zoom,azimuth:+s.azimuth,reading:$('evidence').querySelector('p').textContent,
       sources:[...$('links').querySelectorAll('a')].map(o=>o.href),
       image:out.toDataURL('image/jpeg',.94).split(',')[1]};
   const change=Boolean(row.hide.length||row.flat.length||row.deck);
   ok($('before').hidden===!change,'comparison control');
   if(change){
      $('before').click();
      ok($('scope').value==='raw' && s.deck==='off','raw layer');
      draw('plan',1);draw('orbit',2);
      ok(+s.count===row.original_outlines && +s.volumes===row.original_volumes,'raw counts '+y);
      a.original=out.toDataURL('image/jpeg',.94).split(',')[1];
      ok(a.original!==a.image,'no visible change '+y);
      $('before').click();
      ok($('scope').value==='dated' && +s.volumes===row.volumes,'restore');
   }
   frames.push(a)
 }
 return frames
}"""

def run(html,stage,out,draft=False):
    out=private_root(out)
    out.mkdir(parents=True,exist_ok=True)
    raw=html.read_bytes()
    meta=json.loads(raw.decode().split(MARKER,1)[1].split('</script>',1)[0])
    if meta['field']['draft']!=draft:
        raise ValueError('Unexpected edition')
    payload=read(stage/'payload.json')
    sources=read(REG/'phase-sources.json')
    editorial=readings(draft)
    errors=[]
    shots={}
    report=dict(html=digest(raw),sources=digest((REG/'phase-sources.json').read_bytes()),draft=draft,
                captures=shots,errors=errors,passed=False)
    http=serve(raw)
    url='http://127.0.0.1:'+str(http.server_port)+'/'
    def save():
        (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                    args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            report['chromium']=browser.version
            page=browser.new_page(viewport=dict(width=1360,height=980),service_workers='block')
            page.on('console',lambda e:errors.append(e.text[:500]) if e.type=='error' else None)
            page.on('pageerror',lambda e:errors.append(str(e)[:500]))
            page.on('request',lambda r:errors.append(r.url[:150]) if r.url.startswith('http') and not r.url.startswith(url) else None)
            page.goto(url,timeout=90000)
            page.wait_for_selector('#stage[data-ready=yes]')
            for code in AREAS:
                area=payload[code]
                expected={str(y):comparisons(code,area['roofs'],y) for y in YEARS+DATES}
                frames=page.evaluate(RENDER,dict(code=code,years=YEARS+DATES,expected=expected))
                if errors:
                    raise ValueError(errors)
                for row in frames:
                    y=row['year']
                    if y in DATES:
                        case=sources['frames'][f'{code}/{y}']
                        if not set(case['tiles'])<=set(row['sources']) or (not draft and row['reading']!=editorial[code][str(y)]):
                            raise ValueError('Source or reading mismatch')
                    for key in ['image','original']:
                        if key not in row:
                            continue
                        data=base64.b64decode(row.pop(key),validate=True)
                        ext='' if key=='image' else '-before'
                        row['sha256' if not ext else 'before_sha256']=digest(data)
                        (out/f'{code}-{y}{ext}.jpg').write_bytes(data)
                        with Image.open(BytesIO(data)) as im:
                            if im.size!=(960,320):
                                raise ValueError('Image shape')
                            if ext:
                                with Image.open(out/f'{code}-{y}.jpg') as revised:
                                    delta=ImageChops.difference(revised,im).getbbox()
                                    if not delta or delta[0]<320:
                                        raise ValueError('Aerial mismatch')
                shots[code]=frames
                for title,rows in [('old',frames[:7]),('new',frames[7:])]:
                    sheet(area,rows,out,252)
                    (out/(code+'.jpg')).replace(out/f'{code}-{title}.jpg')
                print(code,sum('before_sha256' in f for f in frames),flush=True)
                save()
            browser.close()
            report['passed']=not errors and len(shots)==16
    finally:
        save()
        http.shutdown()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('html','stage','out'):
        cli.add_argument(name,type=Path)
    cli.add_argument('--draft',action='store_true')
    run(**vars(cli.parse_args()))

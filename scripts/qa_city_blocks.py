"""Replay four dates, magnification and date-filter controls on private HTML."""
import argparse
from base64 import b64decode
from io import BytesIO
from pathlib import Path
import json
import shutil
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from city_frames import private_root, read, digest
from city_block_sources import SITES, DATES
from qa_city_compare import serve

N=268
CAPTURE="""async ({code,rows,size})=>{
 const $=id=>document.getElementById(id), d=$('stage').dataset
 const need=(ok,n)=>{if(!ok)throw Error(code+' '+d.year+' '+n)}
 const wait=async()=>{
   const start=performance.now()
   while(d.ready==='no'&&performance.now()-start<24000)await new Promise(f=>setTimeout(f,8))
   need(d.ready==='yes'&&d.area===code,'location')
 }
 const click=id=>$(id).click()
 $('place').value=code
 $('place').dispatchEvent(new Event('change'))
 await wait()
 let results=[]
 for(const [year,v] of Object.entries(rows)){
   click('photo')
   click('y'+year)
   await wait()
   need(d.mode==='photo'&&d.year===year,'year')
   const canvas=document.createElement('canvas')
   canvas.width=size*5;canvas.height=size
   const ctx=canvas.getContext('2d',{willReadFrequently:true})
   ctx.fillStyle='#203835';ctx.fillRect(0,0,canvas.width,size)
   ctx.imageSmoothingQuality='high'
   function panel(i){
     const el=$(i>=3?'webgl':'map')
     ctx.drawImage(el,i*size,0,size,size)
   }
   const note=$('blockText').textContent
   const links=[...$('links').querySelectorAll('a')].map(k=>k.href)
   const warning=$('message').innerText
   need($('detailNote').hidden===false&&note.length,'note')
   click('fit');panel(0)
   click('focusBlock')
   click('z2');need(d.magnification==='2','2x')
   panel(1)
   click('z4');need(d.magnification==='4','4x')
   click('plan');need(d.magnification==='4','matched crop')
   click('fit')
   need(d.magnification==='1'&&+d.count===v.outlines,'all starts')
   panel(2)
   click('orbit')
   need(d.mode==='orbit'&&+d.volumes===v.volumes&&+d.calls<=2&&+d.zoom===.735,'all volumes')
   panel(3)
   const focus=d.start, group=v.years[focus]||0, lifted=v.raised[focus]||0
   click('noStart')
   need(d.test==='omit'&&+d.count===v.outlines-group&&+d.volumes===v.volumes-lifted,'omit')
   const replay=$('replay').hash
   need(replay==='#'+code+'/'+year+'/orbit/dated/omit/'+focus,'address')
   panel(4)
   click('oneStart')
   need(+d.count===group&&+d.volumes===lifted,'only')
   click('allStarts')
   need(d.test==='all'&&+d.volumes===v.volumes&&+d.count===v.outlines,'reset')
   results.push({year,focus,group,lifted,note,links,warning,replay,calls:+d.calls,
    plans:v.outlines,volumes:v.volumes,jpg:canvas.toDataURL('image/jpeg',.95).split(',')[1]})
 }
 return results
}"""


def sheet(out,code,rows):
    img=Image.new('RGB',(5*N,4*(N+34)),'#f6f3eb')
    draw=ImageDraw.Draw(img)
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
    for i,row in enumerate(rows):
        y=i*(N+34)
        draw.text((8,y+5),f"{code}    {row['year']}",font=f,fill='#143b36')
        for j,t in enumerate(('2× detail'+('  ·  See alert' if row['warning'] else ''),str(row['plans'])+' outlines',str(row['volumes'])+' volumes',
                              f"Omit {row['focus']} · {row['volumes']-row['lifted']} left"),1):
            draw.text((j*N+7,y+5),t,font=f,fill='#94391c')
        with Image.open(out/f"{code}-{row['year']}.jpg") as im:
            img.paste(im,(0,y+33))
    img.save(out/(code+'.jpg'),quality=93)


def run(html,out):
    raw=html.read_bytes()
    out=private_root(out)
    out.mkdir(exist_ok=True,parents=True)
    receipt=read(html.with_suffix('.json'))
    if receipt['html']!=digest(raw):
        raise ValueError('Wrong HTML')
    errors=[]
    info=dict(html=receipt['html'],draft=receipt['draft'],passed=False,errors=errors,captures={})
    http=serve(raw)
    url=f'http://127.0.0.1:{http.server_port}/'
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                    args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=b.new_page(viewport=dict(width=1360,height=980),service_workers='block')
            p.on('pageerror',lambda e:errors.append(str(e)[:240]))
            p.on('console',lambda e:errors.append(e.text[:220]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append('Unexpected request') if r.url.startswith('http') and not r.url.startswith(url) else None)
            p.goto(url,timeout=60000)
            p.wait_for_selector('#stage[data-ready=yes]')
            info['chromium']=b.version
            for code in SITES:
                rows=p.evaluate(CAPTURE,dict(code=code,rows=receipt['checks'][code],size=N))
                if [int(r['year']) for r in rows]!=list(DATES) or errors:
                    raise ValueError((code,errors))
                for r in rows:
                    raw=b64decode(r.pop('jpg'),validate=True)
                    with Image.open(BytesIO(raw)) as im:
                        if im.size!=(N*5,N):
                            raise ValueError('Bad strip')
                    r['sha256']=digest(raw)
                    (out/f"{code}-{r['year']}.jpg").write_bytes(raw)
                info['captures'][code]=rows
                sheet(out,code,rows)
                print(code,len(rows),flush=True)
            b.close()
        info['passed']=not errors and len(info['captures'])==len(SITES)
    finally:
        http.shutdown()
        (out/'report.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('html','out'):
        p.add_argument(k,type=Path)
    run(**vars(p.parse_args()))

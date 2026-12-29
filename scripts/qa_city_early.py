"""Capture survey context, focused map, 1924 aerial, dated plan and real WebGL."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path
import argparse
import json
import shutil

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from city_survey import groups, observations
from city_field import MARKER
from city_frames import REG, digest, private_root, read
from qa_city_compare import serve

SIDE=224
BATCH=6
RENDER="""async ({code,n})=>{
  const $=id=>document.getElementById(id),stage=$('stage').dataset;
  const need=(p,why)=>{if(!p)throw Error(code+' '+why)};
  const wait=async()=>{
    const start=performance.now();
    while(stage.ready==='no'&&performance.now()-start<24000)await new Promise(d=>setTimeout(d,6));
    need(stage.ready==='yes'&&stage.area===code,'load')
  };
  $('photo').click();
  $('place').value=code;$('place').dispatchEvent(new Event('change'));
  await wait();
  $('survey').click();await wait();
  need(stage.mode==='survey'&&stage.year==='1924'&&stage.survey==='divide'&&$('scope').value==='dated','survey');
  need($('replay').hash==='#'+code+'/1924/survey/dated','replay');
  const out=document.createElement('canvas');out.width=5*n;out.height=n;
  const ctx=out.getContext('2d',{willReadFrequently:true});
  ctx.fillStyle='#203835';ctx.fillRect(0,0,5*n,n);ctx.imageSmoothingQuality='high';
  const refs=[...$('surveySources').querySelectorAll('a')].map(a=>a.href);
  const note=$('surveyNote').innerText;
  const read=()=>{const c=$('map');return c.toDataURL('image/jpeg',.8)};
  const split=read();
  for(const [k,id] of ['context','historic','recent'].entries()){
    $(id).click();need(stage.survey===id,'mode '+id);
    ctx.drawImage($('map'),n*k,0,n,n);
  }
  const aerial=read();
  $('divide').click();need(read()===split&&read()!==aerial,'slider reset');
  $('photo').click();need(read()===aerial,'different aerial');
  const warning=$('message').innerText;
  $('plan').click();ctx.drawImage($('map'),3*n,0,n,n);
  $('orbit').click();ctx.drawImage($('webgl'),4*n,0,n,n);
  need(stage.mode==='orbit' && stage.calls<=2 && Number(stage.zoom)===.735,'3D');
  return {code,note,warning,refs,volumes:+stage.volumes,plans:+stage.count,calls:+stage.calls,
          jpg:out.toDataURL('image/jpeg',.94).split(',')[1]}
}"""


def sheet(path,cases):
    image=Image.new('RGB',(SIDE*5,(SIDE+33)*len(cases)),'#f8f6ee')
    draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
    for i,r in enumerate(cases):
        y=(SIDE+33)*i
        title=f"{r['code']}   {r['name']}    /    {r['sheet']}    /    1924   ·   {r['plans']} outlines   ·   {r['volumes']} volumes   {r['warning']}"
        draw.text((7,y+6),title,fill='#173830',font=font)
        with Image.open(path.parent/(r['code']+'.jpg')) as src:
            image.paste(src,(0,y+32))
    image.save(path,'JPEG',quality=91)


def run(html,folder,draft=False):
    folder=private_root(folder)
    folder.mkdir(exist_ok=True,parents=True)
    raw=html.read_bytes()
    data=json.loads(raw.decode().split(MARKER,1)[1].split('</script>',1)[0])
    if data['field']['draft']!=draft:
        raise ValueError('Wrong build')
    names={r['code']:r['name'] for r in data['index']}
    notes={} if draft else observations()
    meta=read(REG/'early-sources.json')
    target=read(REG/'phase-views.json')
    cards=groups()
    errors=[]
    captures={}
    report=dict(html=digest(raw),sources=digest((REG/'early-sources.json').read_bytes()),
                draft=draft,captures=captures,errors=errors,passed=False)
    http=serve(raw)
    url=f'http://127.0.0.1:{http.server_port}/'
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                     args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            report['chromium']=b.version
            p=b.new_page(viewport=dict(width=1360,height=980), service_workers='block')
            p.on('pageerror',lambda e:errors.append(str(e)[:200]))
            p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append(r.url[:120]) if r.url.startswith('http') and not r.url.startswith(url) else None)
            p.goto(url,timeout=90000)
            p.wait_for_selector('#stage[data-ready=yes]')
            for i in range(0,max(map(len,cards.values())),BATCH):
                for group,codes in cards.items():
                    rows=[]
                    for code in codes[i:i+BATCH]:
                        r=p.evaluate(RENDER,dict(code=code,n=SIDE))
                        parts=meta['frames'][code]['parts']
                        if (set(r['refs'])!={meta['sheets'][k]['url'] for k in parts}
                                or (not draft and r['note']!=notes[code]) or errors):
                            raise ValueError((code,errors))
                        if code in target['captures']:
                            orig=target['captures'][code][0]
                            if (orig['outlines'],orig['volumes'])!=(r['plans'],r['volumes']):
                                raise ValueError('1924 baseline changed')
                        buf=b64decode(r.pop('jpg'),validate=True)
                        r['sha256']=digest(buf)
                        r['name']=names[code]
                        r['sheet']=' + '.join(meta['sheets'][k]['title'] for k,v in parts.items() if v['inside'])
                        with Image.open(BytesIO(buf)) as im:
                            if im.size!=(5*SIDE,SIDE):
                                raise ValueError('Bad capture')
                        (folder/(code+'.jpg')).write_bytes(buf)
                        rows.append(r)
                        captures[code]=r
                    if rows:
                        name=group+f'-{1+i//BATCH:02d}.jpg'
                        sheet(folder/name,rows)
                        print(name,len(captures),flush=True)
            b.close()
        report['passed']=len(captures)==270 and not errors
    finally:
        http.shutdown()
        (folder/'report.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('html',type=Path)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--draft',action='store_true')
    run(**vars(cli.parse_args()))

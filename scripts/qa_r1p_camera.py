"""Record isolated camera passes from the private browser build. No synthetic rendering."""
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image
from qa_r1j_link import Host, ThreadingHTTPServer, partial, Thread, sync_playwright, shutil, ArgumentParser

AREAS=dict(bx='charlotte_st',bk='eastern_pkwy',mn='union_square',qn='astoria_33_31')
PASSES=('color','id','depth')
SCRIPT="""async ([date,key])=>{
    const node=id=>document.getElementById('p-'+id);
    const change=(el,v)=>{el.value=v;el.dispatchEvent(new Event('change'));};
    node('date').value=date;
    node('pose').value=key;
    const c=node('model');
    const data={};
    for(const mode of ['color','id','depth']){
        change(node('mode'),mode);
        let first;
        for(let i=0;i<3;i++){
            await new Promise(requestAnimationFrame);
            const frame=c.toDataURL();
            if(i===0)first=frame;
            if(first!==frame)throw Error('Unstable '+mode);
        }
        data[mode]=first.split(',')[1];
    }
    return [JSON.parse(c.dataset.frame),data];
}"""


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def pixels(raw):
    a=np.asarray(Image.open(BytesIO(raw)).convert('RGB'),dtype=np.int32)
    assert a.shape==(480,720,3)
    return a[:,:,0]*65536+a[:,:,1]*256+a[:,:,2]


def write_frame(p,area,date,key,out):
    name=f'{area}-{date}-{key}'
    frame,passes=p.evaluate(SCRIPT,[date,key])
    assert frame['date']==('2017-07-01' if date in ('survey','ledge') else date) and frame['key']==key
    assert bool(frame.get('study'))==(date=='survey')
    assert bool(frame.get('repaired'))==(date=='ledge')
    assert frame['area']==AREAS[area]
    raw={k:base64.b64decode(v) for k,v in passes.items()}
    ids=pixels(raw['id'])
    depth=pixels(raw['depth'])
    codes=[r['code'] for r in frame['rows']]
    assert set(np.unique(ids))<={0,*codes},(name,np.unique(ids)[:6],codes)
    assert np.array_equal(ids!=0,depth!=0)
    frame['pixels']={str(row['bin']):int((ids==row['code']).sum()) for row in frame['rows']}
    frame['border']=int(sum(int(np.count_nonzero(s)) for s in (ids[0],ids[-1],ids[1:-1,0],ids[1:-1,-1])))
    frame['near_mm']=int(depth[depth>0].min()) if ids.any() else None
    frame['far_mm']=int(depth.max())
    frame['stable']=3
    frame['sha256']={k:sha256(v).hexdigest() for k,v in raw.items()}
    for k,v in raw.items():
        (out/f'{name}-{k}.png').write_bytes(v)
    (out/(name+'.json')).write_text(json.dumps(frame,indent=2)+'\n')
    return frame


def sweep(p,url,out,report):
    def options(k):
        return p.eval_on_selector_all(f'#p-{k} option','xs=>xs.map(x=>x.value)')
    def ready():
        p.wait_for_selector('#camera-review[data-state=ready]')
    for area,slug in AREAS.items():
        print(slug,flush=True)
        p.goto(url+'?camera=1&review='+slug)
        ready()
        p.screenshot(path=out.parent/(area+'-start.jpg'),quality=91)
        for date in options('date'):
            for key in options('pose'):
                name=f'{area}-{date}-{key}'
                folder=out if date not in ('survey','ledge') else out.parent/date
                folder.mkdir(exist_ok=True)
                frame=write_frame(p,area,date,key,folder)
                report['frames'][name]=sha(folder/(name+'.json'))
                print(name,frame['pixels'],frame['border'],flush=True)
        p.select_option('#p-pose','plan')
        p.select_option('#p-mode','color')
        for ref in options('ref'):
            p.select_option('#p-ref',ref)
            ready()
            for trace in ([False] if ref=='plate' else [False,True]):
                if ref!='plate' and (p.get_attribute('#p-trace','aria-pressed')=='true')!=trace:
                    p.click('#p-trace')
                name=f'{area}-{ref}'+('-trace' if trace else '')
                raw=p.eval_on_selector('#p-photo',"c=>c.toDataURL().split(',')[1]")
                path=out.parent/(name+'.png')
                path.write_bytes(base64.b64decode(raw))
                report['sources'][name]=sha(path)
        p.screenshot(path=out.parent/(area+'-end.jpg'),quality=91)


def main(pack,out):
    out.mkdir(exist_ok=True,parents=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=pack)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1420,'height':910})
        p.set_default_timeout(18000)
        errors=[]
        report=dict(app=sha(pack/'index.html'),browser=b.version,errors=errors,frames={},sources={})
        p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:70]) if not r.url.startswith((url,'blob:','data:')) else None)
        try:
            sweep(p,url,out,report)
            assert not errors
        finally:
            print(errors)
            (out.parent/'run.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('pack',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    main(args.pack,args.out)

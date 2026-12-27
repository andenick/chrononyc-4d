"""Capture actual class C shader pairs, and test their negative controls pixel by pixel."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image
from qa_r1q_context import Host, ThreadingHTTPServer, partial, Thread, sync_playwright, shutil

PILOTS={'bx':'charlotte_st','bk':'eastern_pkwy'}
CASES={str(y):(y,1924,1,False,1,'') for y in [1899,1900,1924,1940,1941,1948,1950,1951]}
CASES.update({f'base{y}':(1924,y,1,False,1,'') for y in (1951,1996,2024)})
CASES.update(all2024=(1924,1924,0,False,1,''),half=(1924,1924,.5,False,1,''),
             through=(1924,1924,.64,False,1,''),lens=(1924,1924,.5,True,1,''),zero=(1924,1924,1,False,0,''))
CASES.update({k:(1924,1924,1,False,1,k) for k in ('year','within','layer','clock')})


def comparison(area,swipe,loupe):
    j,i=np.indices((480,640))
    r=area['rect']
    x=area['x']+(i+.5-320)*area['width']/640
    y=area['y']-(j+.5-240)*area['width']/640
    u=(x-r['west_m'])/(r['east_m']-r['west_m'])
    v=(y-r['south_m'])/(r['north_m']-r['south_m'])
    return (u-swipe)**2+(v-.5)**2 <= .19**2 if loupe else u>=swipe


def sample(raw,out):
    b=b64decode(raw)
    h=sha256(b).hexdigest()
    d=out/(h+'.png')
    if not d.exists():
        d.write_bytes(b)
    assert d.read_bytes()==b
    return h,np.array(Image.open(BytesIO(b)).convert('RGB'))


def inspect(p,out,report):
    for code,slug in PILOTS.items():
        area=p.evaluate('s=>probe.load(s)',slug)
        report['areas'][code]=area
        results=area['cases']={}
        for label,args in CASES.items():
            yr,base,swipe,circle,detail,change=args
            data=p.evaluate('a=>probe.pair(...a)',args)
            off,x=sample(data['off'],out)
            on,y=sample(data['on'],out)
            assert x.shape==y.shape==(480,640,3) and x.std()>3
            mask=np.any(x!=y,axis=-1)
            other=comparison(area,swipe,circle)
            leak=int((other&mask).sum())
            n=int(mask.sum())
            allowed=1900<=yr<1951 and base==1924 and detail and change in ('','clock') and swipe>0 and (code,label)!=('bk','half')
            row=dict(params=args,off=off,on=on,changed=n,comparison=leak,allowed=bool(allowed),
                     fail=bool(leak or bool(allowed)!=bool(n)))
            results[label]=row
            print(code,label,n,leak,row['fail'],flush=True)


def run(site,out,prior):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(probe=sha256((site/'probe.html').read_bytes()).hexdigest(),areas={},errors=[])
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        p=b.new_page()
        p.set_default_timeout(90000)
        err=report['errors']
        p.on('pageerror',lambda e:err.append(str(e)))
        p.on('console',lambda e:err.append(e.text[:180]) if e.type=='error' else None)
        p.on('request',lambda r:err.append(r.url[:110]) if not r.url.startswith((base,'blob:','data:')) else None)
        try:
            p.goto(base+'probe.html')
            inspect(p,out,report)
            assert not err,err
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()
    if prior:
        old=json.loads(prior.read_bytes())['areas']
        for code,area in report['areas'].items():
            for k,r in area['cases'].items():
                ref=old[code]['cases'][k]
                assert ref['off']==r['off'] and not r['fail'],(code,k)
                if r['allowed'] and k not in ('half','through','lens'):
                    assert ref['on']==r['on'],(code,k)
                if k in ('half','through','lens'):
                    cut=comparison(area,*r['params'][2:4])
                    def rgb(key):
                        return np.array(Image.open(out/(key+'.png')).convert('RGB'))
                    before=np.array(Image.open(prior.parent/(ref['on']+'.png')).convert('RGB'))
                    assert np.array_equal(rgb(r['on']),np.where(cut[:,:,None],rgb(r['off']),before))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('site',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--prior',type=Path)
    a=cli.parse_args()
    run(a.site,a.out,a.prior)

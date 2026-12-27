"""Assemble private archival windows and the rendered Arch experiment offline."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'research/r1/twentythird'
SLUGS={'BK':'eastern_pkwy','BX':'charlotte_st','MN':'union_square','QN':'astoria_33_31'}


def load(p):
    return json.loads(p.read_bytes())


def read(p,pin):
    b=p.read_bytes()
    if sha256(b).hexdigest()!=pin:
        raise ValueError('Unexpected image or metadata '+p.name)
    return b


def data(raw,mime):
    return 'data:image/'+mime+';base64,'+b64encode(raw).decode('ascii')


def render(im,size=None):
    out=BytesIO()
    if size:
        im=im.copy()
        im.thumbnail((size,size),Image.Resampling.LANCZOS)
        im.save(out,format='WEBP',quality=90,method=4)
    else:
        im.save(out,format='PNG')
    return data(out.getvalue(),'webp' if size else 'png')


def window(a,b,width):
    cx,cy=[round((x+y)/2) for x,y in zip(a,b or a)]
    x,y=cx-width//2,cy-width//2
    return [x,y,x+width,y+width]


def study(pack,plates,frames):
    records=load(W/'areas/checks.json')['sites']
    bk=load(W/'brooklyn/results.json')
    if bk['exposure_confirmed'] or bk['accepted'] or bk['public']:
        raise ValueError('Review status')
    w=bk['warren']
    picks=load(W/'areas/picks.json')
    arch=load(W.parent/'thirteenth/brooklyn/marks.json')['1924']
    mid=[(x+y)/2 for x,y in zip(arch['west'],arch['east'])]
    picks.extend([['BK1','General Warren on the west mound',w['base'],w['tip']],
                  ['BK2','Arch · apparent midpoint to northern speck',mid,arch['tip']]])
    records['BK']={'scene':bk['scene'],'picks':[dict(id='BK1',length_m=w['length_m'],bearing_deg=w['direction_deg']),
        dict(id='BK2',length_m=29.13)]}
    book={'areas':{},'plates':[],'times':{}}
    for code,slug in SLUGS.items():
        site=records[code]
        m=json.loads(read(pack/'review'/slug/'scene.json',site['scene']))
        if m['public'] or m['registration_accepted']:
            raise ValueError('Study status')
        layers={}
        for year in ['1924','1951','2024']:
            meta=m['images'][year]
            layers[year]=Image.open(BytesIO(read(pack/meta['path'],meta['sha256']))).convert('RGB')
        size=layers['1924'].size
        assert len(set(im.size for im in layers.values()))==1
        area=book['areas'][code]=dict(size=size,cases=[],wide=render(layers['1924'],640))
        for key,title,a,b in picks:
            if key[:2]!=code:
                continue
            row=next(p for p in site['picks'] if p['id']==key)
            # Brooklyn picks use pixel centers. Other sites use the outer corner.
            offset=.5 if code=='BK' else 0
            a=[v+offset for v in a]
            b=[v+offset for v in b] if b else None
            box=window(a,b,80 if key=='BK1' else 176)
            assert min(box)>=0 and box[2]<=size[0] and box[3]<=size[1]
            area['cases'].append(dict(key=key,title=title,a=a,b=b,box=box,length=row.get('length_m'),
                bearing=row.get('bearing_deg'),range=row.get('length_range'),images={k:render(im.crop(box)) for k,im in layers.items()}))
    for entry in load(W/'brooklyn/plates.json'):
        im=Image.open(BytesIO(read(plates/entry['id'],entry['sha256']))).convert('RGB')
        im=im.rotate(-entry.get('rotate',0),expand=True)
        x,y,r,s=entry['box']
        assert 0<=x<r<=im.width and 0<=y<s<=im.height
        book['plates'].append({**entry,'image':render(im.crop(entry['box']),1440)})
    report=load(W/'d.json')
    for key,t in report['captures'].items():
        plane=t['plane']
        assert plane==t['stress'] and t['aerial']==t['return']
        assert (plane['elevation']>0)==bool(plane['archPixels'])
        book['times'][key]=dict(angle=round(plane['elevation'],1),count=plane['archPixels'])
        for kind in ['arch','box']:
            pin=plane[kind]
            book['times'][key][kind]=data(read(frames/(pin+'.png'),pin),'png')
    return book


def run(pack,plates,frames,out):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError('Private, external output only')
    doc=(ROOT/'viewer/shadows.html').read_text()
    raw=json.dumps(study(pack,plates,frames),separators=(',',':')).replace('<',r'\u003c')
    assert doc.count('/*STUDY*/null')==1
    html=doc.replace('/*STUDY*/null',raw).encode()
    if len(html)>10_000_000:
        raise ValueError('Oversize')
    out.write_bytes(html)
    print(len(html),sha256(html).hexdigest())


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('pack','plates','frames','out'):
        cli.add_argument(name,type=Path)
    run(**vars(cli.parse_args()))

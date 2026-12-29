"""Assemble registered detail tiles and compare with Survey's smaller images."""
from pathlib import Path
from base64 import b64decode
from io import BytesIO
import argparse
import json

import numpy as np
from PIL import Image

from city_block_sources import SITES, DATES, detail, tile, url, metadata
from city_field import pinned_reader
from city_frames import REG, addresses, check, digest, private_root
from city_model import encode, wire


def alignment(old,new):
    """Luma disagreement at common support, 3% displacement controls and reflection."""
    a=np.asarray(old.convert('L'),dtype=np.float32)
    small=new.resize(old.size,Image.Resampling.LANCZOS)
    b=np.asarray(small.convert('L'),dtype=np.float32)
    valid=(np.asarray(small.getchannel('A'))>245)&(np.asarray(old.convert('RGBA').getchannel('A'))>245)
    p=round(old.width*.03)
    x=a[p:-p,p:-p]
    masks=[valid[p:-p,p:-p],valid[p:-p,2*p:],valid[2*p:,p:-p],valid[::-1][p:-p,p:-p]]
    keep=np.logical_and.reduce(masks)
    if int(keep.sum())<1000:
        return dict(shared=int(keep.sum()))
    crops=[b[p:-p,p:-p],b[p:-p,2*p:],b[2*p:,p:-p],b[::-1][p:-p,p:-p]]
    score=lambda v:round(float(np.abs(x[keep]-v[keep]).mean()),4)
    return dict(shared=int(keep.sum()),shift=p,mae=score(crops[0]),controls=list(map(score,crops[1:])))


def make_frame(root,r,y,receipt):
    a=detail(r,y)
    n=a['size']
    im=Image.new('RGBA',(n,n))
    origins=[]
    for x,j in addresses(a):
        path=tile(root,y,a['z'],x,j)
        u=url(y,a['z'],x,j)
        if not path.is_file() or path.is_symlink():
            if (r['code'],y)==('QN8492',1951) and not path.is_symlink() and not path.exists():
                rows=[json.loads(v) for v in (root/'access.jsonl').read_text().splitlines()]
                if any(t.get('url')==u and t.get('status')=='404' and t['sha256'] is None for t in rows):
                    receipt[u]='404'
                    origins.append(u)
                    continue
            raise ValueError('Missing tile '+u)
        raw=path.read_bytes()
        check(raw,True)
        receipt[u]=digest(raw)
        origins.append(u)
        with Image.open(BytesIO(raw)) as t:
            im.paste(t.convert('RGBA'),(256*x-a['left'],256*j-a['top']))
    if any(receipt[u]=='404' for u in origins) and not all(receipt[u]=='404' for u in origins):
        raise ValueError('Mixed tile gap')
    mask=np.asarray(im.getchannel('A'))>0
    white=np.all(np.asarray(im)[:,:,:3]>=249,axis=2)&mask
    coverage=round(float(mask.mean()),6)
    light=round(float(white.mean()),6)
    original=r['frames'][str(y)]
    flags=dict(coverage=coverage,white=light,tiles=origins,**a)
    flags['white_rows']=int((white.mean(axis=1)>.85).sum())
    flags['white_columns']=int((white.mean(axis=0)>.85).sum())
    flags['raw']=digest(im.tobytes()) if receipt[origins[0]]!='404' else None
    flags['prior_coverage']=original['coverage']
    if original.get('src'):
        with Image.open(BytesIO(b64decode(original['src'],validate=True))) as ref:
            flags['alignment']=alignment(ref,im)
    flags['webp']=None
    if mask.any():
        src=encode(im,82)
        flags['webp']=digest(src.encode())
        return flags,src
    return flags,None


def build(reader,root):
    root=private_root(root)
    parent=pinned_reader(reader,'early-views.json','html')
    index={a['code']:a for a in parent['index']}
    receipts,frames,images={},{},{}
    for code in SITES:
        for year in DATES:
            key=code+'/'+str(year)
            flags,src=make_frame(root,index[code],year,receipts)
            frames[key]=flags
            if src:
                images[key]=src
        print(code,len(images),flush=True)
    manifest=dict(parent=digest(reader.read_bytes()),public_export=False,historical_approval=False,
                  catalog=metadata(root,False),frames=frames,tiles=receipts)
    content=wire(manifest).encode()
    pin=REG/'block-sources.json'
    if pin.exists() and content!=pin.read_bytes():
        raise ValueError('Acquisition changed. Review as a separate edition.')
    (root/'block-sources.json').write_bytes(content)
    (root/'blocks.json').write_text(wire(images))
    print(len(receipts),len(frames),len(wire(images)),digest(content))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('reader','root'):
        p.add_argument(k,type=Path)
    build(**vars(p.parse_args()))

"""Recreate the extra, authorized private previews and six historic map details."""
from pathlib import Path
import argparse
import math
import time
from urllib.parse import urlsplit
import pymupdf
import pyproj
import requests
from pyproj import Transformer
from city_frames import REG, read, digest, private_root
from city_field import HOLD, check

SCALE=22.04861111111375


def get(path, url, sha, allow):
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError('Use a private directory without links')
    endpoint=urlsplit(url)
    if endpoint.scheme!='https' or endpoint.netloc not in {
            'thumb.wikimedia.org','upload.wikimedia.org','prd-tnm.s3.amazonaws.com'}:
        raise ValueError('Review source address')
    if not path.exists() and allow:
        time.sleep(1.5)
        r=requests.get(url,allow_redirects=False,timeout=90,
                       headers={'User-Agent':'ChronoNYCResearch/1.0 (private review)'})
        if r.status_code!=200:
            raise ValueError(f'Review status {r.status_code} for {path.name}')
        data=check(r.content,sha)
        with path.open('xb') as f:
            f.write(data)
    return check(path.read_bytes(),sha)


def replay(base, fetch=False):
    root=private_root(base)
    n=0
    for group, folder in [('areas-early','historic'), ('areas-postwar','modern')]:
        directory=root/folder
        directory.mkdir(parents=True,exist_ok=True)
        for r in read(REG/(group+'.json')):
            if not r['preview_ok']:
                continue
            if (r['id'] in HOLD or r['public_export'] is not False or
                    r.get('export_allowed_public_tiles',False) is not False or
                    Path(r['file']).name!=r['file'] or r['preview_ok'] is not True):
                raise ValueError('Verify preview restrictions '+r['id'])
            get(directory/r['file'],r['image_url'],r['sha256'],fetch)
            n+=1
    if n!=23:
        raise ValueError('Preview count')
    print(n,'additional source images checked')
    info=read(REG/'harbor-1898.json')
    if (info['public_export'] is not False or info['approved_geometry'] is not False or
            info['manifest_sha256']!=digest((REG/'frame-sources.json').read_bytes())):
        raise ValueError('Review control frame and usage')
    cache=root/'early'
    cache.mkdir(parents=True,exist_ok=True)
    pdf=get(cache/'255388.pdf',info['url'],info['sha256'],fetch)
    pyproj.network.set_network_enabled(False)
    tr=Transformer.from_crs(4326,info['source_crs'],always_xy=True)
    centers={}
    marks={}
    with pymupdf.open(stream=pdf,filetype='pdf') as doc:
        for code, control in info['controls'].items():
            e,n=tr.transform(*control['center'])
            x,y=(e+13119.42869421313)/SCALE,1430.32786-(n+1939.0515)/22.04861111111374
            centers[code]=x,y
            clip=x-60,y-43,min(1075,x+60),y+43
            if [round(v,2) for v in clip]!=control['clip_pdf_pt']:
                raise ValueError('Check the NAD27 operation for '+code)
            pixmap=doc[0].get_pixmap(matrix=pymupdf.Matrix(7,7),clip=clip)
            data=check(pixmap.tobytes('png'),control['map_detail_sha256'])
            file=cache/(code+'.png')
            if file.is_symlink() or cache.is_symlink():
                raise ValueError('Refuse linked preview')
            if not file.exists():
                with file.open('xb') as f:
                    f.write(data)
            check(file.read_bytes(),control['map_detail_sha256'])
            xy={'SI9591-1':(423,279),'SI9591-2':(418,305)}.get(code)
            if xy:
                marks[code]=((pixmap.x+xy[0]+.5)/7,(pixmap.y+xy[1]+.5)/7)
    for key, pick in marks.items():
        print(key, {ref:round(math.dist(pick,centers[ref])*SCALE,1) for ref in marks})
    print(len(centers),'map details checked')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('--fetch',action='store_true')
    replay(**vars(p.parse_args()))

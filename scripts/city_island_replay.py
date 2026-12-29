"""Replay the six federal sheet crops and four permitted historical photo previews."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import time
from urllib.parse import urlsplit

from PIL import Image

from city_frames import REG, read, digest, private_root


def retrieve(url,path,sha,fetch):
    from requests import get
    parts=urlsplit(url)
    if parts.scheme!='https' or parts.netloc not in {
            'thumb.wikimedia.org','upload.wikimedia.org','prd-tnm.s3.amazonaws.com'}:
        raise ValueError('Review unexpected host')
    if path.is_symlink():
        raise ValueError('Choose an isolated cache')
    if not path.exists() and fetch:
        time.sleep(1)
        r=get(url,allow_redirects=False,timeout=75,headers={'User-Agent':'ChronoNYCResearch/1.0 (private review)'})
        if r.status_code!=200 or digest(r.content)!=sha:
            raise ValueError('Recheck source '+url)
        with path.open('xb') as stream:
            stream.write(r.content)
    if digest(path.read_bytes())!=sha:
        raise ValueError('Changed original '+path.name)


def crop(pdf,box,out):
    x,y,w,h=box
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        under=Path(tmp)
        target=under/out.name
        command=['gdal_translate','-q','--config','GDAL_PDF_DPI','300']
        if pdf.stem in ('si8','bx2'):
            subprocess.run(command+['-of','PNG','-srcwin',*map(str,box),pdf,target],check=True)
        else:
            raster=under/'sheet.ppm'
            subprocess.run(command+['-of','PNM',pdf,raster],check=True)
            with Image.open(raster) as sheet:
                sheet.crop((x,y,x+w,y+h)).save(target,'PNG')
        return target.read_bytes()


def restore(raw,out,fetch):
    raw=private_root(raw)
    out=private_root(out)
    raw.mkdir(exist_ok=True,parents=True)
    out.mkdir(exist_ok=True,parents=True)
    count=0
    for r in read(REG/'islands.json'):
        if r['public_export'] is not False or r['export_allowed_public_tiles'] is not False:
            raise ValueError('Check rights')
        if r['preview_ok'] is not True:
            continue
        if r['id']=='isl-c26' or Path(r['file']).name!=r['file']:
            raise ValueError('Review hold or location')
        target=out/r['file']
        if target.is_symlink():
            raise ValueError('Refuse linked output')
        if 'crop_300dpi' in r:
            pdf=raw/(target.stem+'.pdf')
            retrieve(r['url'],pdf,r['source_sha256'],fetch)
            body=crop(pdf,r['crop_300dpi'],target)
        else:
            photo=raw/r['file']
            retrieve(r['image_url'],photo,r['sha256'],fetch)
            body=photo.read_bytes()
        if digest(body)!=r['sha256']:
            raise ValueError('Render drift '+r['id'])
        if not target.exists():
            with target.open('xb') as stream:
                stream.write(body)
        if target.read_bytes()!=body:
            raise ValueError('Changed local file '+target.name)
        count+=1
        print(r['id'],'matched',flush=True)
    if count!=10:
        raise ValueError('Check inventory')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('raw',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--fetch',action='store_true')
    args=ap.parse_args()
    restore(args.raw,args.output,args.fetch)

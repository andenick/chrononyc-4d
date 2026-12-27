"""Stage original NYC OTI tile bytes and unwarped USGS scan crops privately."""
import argparse
import base64
import io
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image
from r1b_tiles import OUT, ROOT, YEARS, verify_receipt, check, digest, validate

SIZE=640
STEP=544
SHEETS={
    'CENTRAL':('122894','6d0f5fe2f26fdc92784673b670a85e1528a2f06958f5b2f76cdd6730a3c47365'),
    'BROOKLYN':('123124','9a6b41d409a17934510d59d7f13d1517c4d35836633b22c6220986b0908a7952'),
}
LABELS={'charlotte_st':'Charlotte Street','eastern_pkwy':'Eastern Parkway','union_square':'Union Square',
        'astoria_33_31':'33rd St & 31st Ave','separate_3029669':'Empire Blvd · separate site'}


def offsets(length):
    check(isinstance(length,int) and length>0,'Invalid pixel dimension')
    n=max(0,math.ceil((length-SIZE)/STEP))
    margin=(n*STEP+SIZE-length)//2
    return [i*STEP-margin for i in range(n+1)]


def payload(raw):
    return dict(sha256=digest(raw),body=base64.b64encode(raw).decode())


def sheet(src,extent):
    key,pin=SHEETS[src.name]
    check(digest(src.read_bytes())==pin,'Unapproved map edition')
    info=json.loads(subprocess.check_output(['gdalinfo','-json',src]))
    # Locate the target in the original raster. Warp no pixels. Pad one
    # context band for cartographic features that cross the study boundary.
    w,s,e,n=extent
    samples=''.join(f'{x} {y}\n' for x in (w,(w+e)/2,e) for y in (s,(s+n)/2,n))
    out=subprocess.check_output(['gdaltransform','-i','-t_srs','EPSG:4326',src],
                                input=samples,text=True)
    points=[list(map(float,line.split()[:2])) for line in out.splitlines()]
    check(len(points)==9,'Map transform')
    u,v=zip(*points)
    x,y=math.floor(min(u))-48,math.floor(min(v))-48
    width,height=math.ceil(max(u))+48-x,math.ceil(max(v))+48-y
    check(0<=x and 0<=y and x+width<=info['size'][0] and y+height<=info['size'][1],'Unsupported map extent')
    with TemporaryDirectory() as tmp:
        raw=Path(tmp)/'source.png'
        subprocess.run(['gdal_translate','-q','-of','PNG','-srcwin',*map(str,(x,y,width,height)),src,raw],check=True)
        img=raw.read_bytes()
        with Image.open(io.BytesIO(img)) as im:
            check(im.size==(width,height) and im.mode=='RGB','Sheet decoding')
            rgb=digest(im.tobytes())
    return dict(**payload(img),sheet=src.name,number=key,parent=pin,origin=[x,y],size=[width,height],
                sourceSize=info['size'],rgb=rgb,columns=offsets(width),rows=offsets(height))


def stage(tiles,archives,file):
    check(not file.resolve().is_relative_to(ROOT),'Output must stay outside checkout')
    receipt=(OUT/'receipts.json').read_bytes()
    review=json.loads((OUT/'review.json').read_bytes())
    data=json.loads(receipt)
    check(digest(receipt)==review['receipt_sha256']==digest((tiles/'receipts.json').read_bytes()),'Tile receipt drift')
    verify_receipt(data,review)
    manifest=dict(public=False,accepted=False,size=SIZE,step=STEP,areas={},tiles={},receipt=digest(receipt))
    for item in data['tiles']:
        f=tiles/item['path']
        check(f.resolve().is_relative_to(tiles.resolve()),'Unsafe path')
        raw=f.read_bytes()
        check(digest(raw)==item['sha256'] and len(raw)==item['bytes'],'Tile substitution')
        check(tuple(validate(raw))==tuple(item['luma']),'Changed decoded tile')
        manifest['tiles'][f"{item['year']}/{item['x']}/{item['y']}"]=payload(raw)
    for slug,title in LABELS.items():
        area=data['areas'][slug]
        x,y,right,bottom=area['xyz18_inclusive']
        w,h=256*(right-x+1),256*(bottom-y+1)
        topo=sheet(archives/('CENTRAL' if slug in ('charlotte_st','astoria_33_31') else 'BROOKLYN'),area['wsen'])
        record=dict(title=title,origin=[x,y],size=[w,h],columns=offsets(w),rows=offsets(h),
                    gaps=review['bands'][slug]['1924'],topo=topo)
        manifest['areas'][slug]=record
        print(slug,w,h,len(record['columns'])*len(record['rows'])*len(YEARS),'views, map',topo['size'])
    file.write_text(json.dumps(manifest,separators=(',',':'),allow_nan=False))
    check(file.stat().st_size<64_000_000,'Private package must be split')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('tiles','archives','file'):
        cli.add_argument(name,type=Path)
    stage(**vars(cli.parse_args()))

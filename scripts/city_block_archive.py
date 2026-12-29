"""Check and reduce the 27 separately reviewed census and naval sources."""
import argparse
from pathlib import Path
from PIL import Image
from city_frames import REG, read, private_root, digest
from city_model import encode, wire

CROPS={'bronx/d.jpg':(5240,3390,5860,4010),'bronx/ed275.jpg':(1100,740,2760,1550),
       'brooklyn/view1918.jpg':(350,665,1920,1385),'brooklyn/dec1.jpg':(4060,2350,5714,4492)}
FIRST=['bronx/ed275.jpg','bronx/d.jpg','brooklyn/view1918.jpg','brooklyn/dec1.jpg','brooklyn/wall2.jpg']
MANIFEST=digest((REG/'block-archive.json').read_bytes())


def build(root):
    root=private_root(root)
    doc=read(REG/'block-archive.json')
    if doc['public_export'] is not False or doc['historical_approval'] is not False:
        raise ValueError('Private use only')
    media={}
    for r in doc['records']:
        name=r['file']
        p=root/name
        if (p.is_symlink() or not p.resolve().is_relative_to(root.resolve()) or not r['rights']
                or digest(p.read_bytes())!=r['sha256'] or name in media):
            raise ValueError('Source changed '+name)
        with Image.open(p) as base:
            if list(base.size)!=r['size']:
                raise ValueError('Unexpected dimensions')
            if name in CROPS:
                box=CROPS[name]
                if box[2]>base.width or box[3]>base.height:
                    raise ValueError('Crop outside scan')
                im=base.crop(box)
            else:
                im=base
            im.thumbnail((1280,1050),Image.Resampling.LANCZOS)
            src=encode(im.convert('RGB'),81 if name.startswith('bronx') else 73)
            media[name]=src
    write=wire(dict(manifest=MANIFEST,records={k:digest(v.encode()) for k,v in media.items()}))
    pin=REG/'block-previews.json'
    if len(media)!=27 or (pin.exists() and pin.read_text()!=write):
        raise ValueError('Review archive set')
    (root/'block-previews.json').write_text(write)
    (root/'references.json').write_text(wire(media))
    print(len(media),len(wire(media)))


def sources(root):
    doc=read(REG/'block-archive.json')
    pin=read(REG/'block-previews.json')
    media=read(private_root(root)/'references.json')
    if (pin['manifest']!=MANIFEST or len(media)!=len(doc['records']) or
            doc['public_export'] is not False or doc['historical_approval'] is not False):
        raise ValueError('Unverified source permissions or index')
    out=[]
    for r in sorted(doc['records'],key=lambda r:FIRST.index(r['file']) if r['file'] in FIRST else 100):
        name=r['file']
        src=media[name]
        if digest(src.encode())!=pin['records'][name]:
            raise ValueError('Unreviewed scan')
        out.append(dict(**r,src=src,crop=CROPS.get(name)))
    return out


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    build(**vars(cli.parse_args()))

"""Audit chronological receipts and arrange comparison and model panels."""
import json
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image, ImageDraw, ImageFont
from r1n_windows import YEARS, DESIGN, digest, read


def inspect(folder):
    a=read(folder/'audit.json')
    assert not a['public'] and not a['accepted'] and not a['errors']
    assert set(a['cases'])=={n for group in DESIGN['targets'].values() for n in group}
    for k,v in a['files'].items():assert digest(folder/k)==v
    for n,t in a['cases'].items():
        assert [i['year'] for i in t['images']]==YEARS
        assert t['composite']['year']==2002 and t['composite']['match']==2001
        assert t['overlay']['pinned']==2024 and t['overlay']['match']==2012
        assert len(t['dates'])==32
        for row in t['images']+[t['composite'],t['overlay']]:
            assert n==row['bin'] and all(k in a['files'] for k in row['panels'])
    return a


def build(folder,out,prior=None):
    a=inspect(folder)
    old=inspect(prior) if prior else None
    out.mkdir(exist_ok=True,parents=True)
    font=ImageFont.truetype('DejaVuSans.ttf',16)
    index=dict(accepted=False,public=False,app=a['app'],sheets={},previous=old and old['app'],changed={},plan=[])
    size=256
    for bn,t in a['cases'].items():
        rows=t['images']+[t['composite'],t['overlay']]
        page=Image.new('RGB',(size*8,4*(size+32)),'#0e1b27')
        draw=ImageDraw.Draw(page)
        if old:
            before=old['cases'][bn]
            index['changed'][bn]=[int(y) for y,v in t['dates'].items() if v!=before['dates'][y]]
            assert [r['panels'][:2] for r in rows]==[r['panels'][:2] for r in before['images']+[before['composite'],before['overlay']]]
        for i,r in enumerate(rows):
            x=i%4*size*2
            y=i//4*(size+32)
            for j,k in enumerate(r['panels'][1:]):
                with Image.open(folder/k) as im:page.paste(im.convert('RGB').resize((size,size),Image.Resampling.LANCZOS),(x+j*size,y+32))
            if old and i<14 and r['panels'][2]!=before['images'][i]['panels'][2]:index['plan'].append([bn,r['match']])
            epoch='2001–02' if r['match']==2001 else str(r['match'])
            if i==15:epoch+=' + trace'
            draw.text((x+5,y+7),f"{bn}  /  {epoch}",font=font,fill='#92e3d4')
            draw.text((x+size,y+7),f"{r['year']}  /  {r['phase']}",font=font,fill='#ffc18a')
        sheet=out/f'{bn}.jpg'
        page.save(sheet,quality=94,subsampling=0)
        index['sheets'][bn]=digest(sheet)
    (out/'index.json').write_text(json.dumps(index,indent=2)+'\n')
    print(index['changed'],len(index['plan']))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for k in ('folder','out'):parser.add_argument(k,type=Path)
    parser.add_argument('--prior',type=Path)
    build(**vars(parser.parse_args()))

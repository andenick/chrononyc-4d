"""Pair verified private browser buffers. No spatial adjustment between panels."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def read(folder):
    data=json.loads((folder/'audit.json').read_bytes())
    assert not data['errors'] and data['accepted'] is data['public'] is False
    for name,sha in data['files'].items():
        assert sha256((folder/name).read_bytes()).hexdigest()==sha
    return data['records']


def compare(previous,folder,out):
    out.mkdir(parents=True,exist_ok=True)
    files=read(folder)
    prior={r['id']:r for r in read(previous)}
    assert len(prior)==len(files)==85
    groups=defaultdict(list)
    change={}
    for record in files:
        name=record['id']
        slug=record['area']
        assert prior[name]['source']==record['source']
        p=Path(slug)/(name+'.png')
        if (previous/p).read_bytes()!=(folder/p).read_bytes():
            change[name]=[sha256((f/p).read_bytes()).hexdigest() for f in [previous,folder]]
        groups[record['pose']['bin']].append(record)
    index={}
    font=ImageFont.truetype('DejaVuSans.ttf',19)
    for b,rows in groups.items():
        for n in range(0,len(rows),8):
            batch=rows[n:n+8]
            col=818
            paper=Image.new('RGB',(2*col,356*((len(batch)+1)//2)),'#091926')
            draw=ImageDraw.Draw(paper)
            for j,r in enumerate(batch):
                x,y=col*(j%2),356*(j//2)
                p=r['pose']
                label=p['date']+'   '+p['view']+('   revised' if p['revised'] else '')+('   withheld' if not p['present'] else '')
                draw.text((x+6,y+4),label,font=font,fill='#ffcc86')
                draw.text((x+500,y+4),r['source'][:22],font=font,fill='#a4eee6')
                for start,w,name in [(6,474,r['id']+'.png'),(488,316,r['ref'])]:
                    with Image.open(folder/r['area']/name) as im:
                        im.thumbnail((w,316),Image.Resampling.LANCZOS)
                        paper.paste(im,(x+start+(w-im.width)//2,y+32+(316-im.height)//2))
            file=f'{b}-{n//8+1}.jpg'
            paper.save(out/file,quality=94)
            index[file]=[r['id'] for r in batch]
    (out/'index.json').write_text(json.dumps(dict(sheets=index,changed=change),indent=2)+'\n')
    print(len(index),'sheets;',len(change),'changed color buffers')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ['previous','folder','out']:
        cli.add_argument(k,type=Path)
    compare(**vars(cli.parse_args()))

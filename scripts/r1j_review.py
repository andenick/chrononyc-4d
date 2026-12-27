"""Inspect full-resolution screenshots and compare builds before and after the count fix."""
from argparse import ArgumentParser
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageChops
from r1h_light import digest,require,ROOT


def sheet(paths,target,cols,w,h):
    n=(len(paths)+cols-1)//cols
    panel=Image.new('RGB',(cols*(w+4),n*(h+31)),'#0e1f2c')
    draw=ImageDraw.Draw(panel)
    for i,p in enumerate(paths):
        x=i%cols*(w+4)
        y=i//cols*(h+31)
        im=Image.open(p)
        im.thumbnail((w,h))
        panel.paste(im,(x+(w-im.width)//2,y))
        draw.text((x+4,y+h+2),p.stem,font=ImageFont.truetype('DejaVuSans.ttf',16),fill='#c3ebe4')
    panel.save(target,quality=94)


def compare(before,after,where):
    require(not where.resolve().is_relative_to(ROOT),'Use private directory')
    where.mkdir(exist_ok=True,parents=True)
    checks={}
    for slug in ('charlotte_st','eastern_pkwy','union_square','astoria_33_31'):
        a=before/slug
        b=after/slug
        blobs=[(folder/'result.json').read_bytes() for folder in [a,b]]
        old,new=map(json.loads,blobs)
        require(old['maps']==new['maps'] and old['traces']==new['traces'],'Plan or state drift')
        for folder in (a,b):
            for name,sha in new['maps'].items():
                require(digest((folder/name).read_bytes())==sha,'Map drift')
        require(new['images'].keys()==old['images'].keys(),'Capture inventory')
        changes={}
        for name in new['images']:
            first=a/name
            second=b/name
            require(digest(first.read_bytes())==old['images'][name] and digest(second.read_bytes())==new['images'][name],'Image drift')
            if new['images'][name]==old['images'][name]:
                continue
            diff=ImageChops.difference(Image.open(first),Image.open(second))
            bounds=diff.getbbox()
            if bounds:
                x,y,right,bottom=bounds
                # JPEG blocks around the singular label, or the previous-date focus ring.
                label=(slug=='eastern_pkwy' and name.endswith(('-time-1892-10-21.jpg','-time-1898-12-31.jpg'))
                       and x>=1232 and y>=656 and right<=1336 and bottom<=680)
                focus=(diff.size==(390,844) and name.endswith(('-touch.jpg','-key.jpg'))
                       and x>=15 and y>=671 and right<=65 and bottom<=753)
                require(label or focus,'Unexpected visual drift: '+name)
            changes[name]=bounds
        files=sorted(b.glob('*.jpg'))
        sheet(files,where/(slug+'-views.jpg'),4,444,284)
        sheet([x for x in files if any(s in x.stem for s in ['css-320','css-390','touch','key'])],
              where/(slug+'-phone.jpg'),4,365,806)
        sheet(sorted(b.glob('date-*.png')),where/(slug+'-dates.jpg'),4,368,245)
        checks[slug]=dict(public=False,accepted=False,prior=old['index'],app=new['index'],before=digest(blobs[0]),
            after=digest(blobs[1]),frames=len(files),identical_maps=len(new['maps']),changes=changes)
        print(slug,len(files),len(new['maps']),len(changes),list(changes.values())[:2])
    (where/'delta.json').write_text(json.dumps(checks,indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('before','after','where'):
        p.add_argument(name,type=Path)
    compare(**vars(p.parse_args()))

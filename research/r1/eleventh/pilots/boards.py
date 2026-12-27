"""Reconstruct private unmarked 2x study panels from verified R1J mosaics."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw
from replay import data, digest, HERE, ROOT, YEARS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('review',type=Path)
    p.add_argument('scratch',type=Path)
    args = p.parse_args()
    output = args.scratch.resolve()
    if output.is_relative_to(ROOT):
        raise ValueError('Keep aerial images outside the repository.')
    output.mkdir(exist_ok=False)
    src=data(HERE/'sources.json')
    study=data(HERE/'grids.json')
    for prefix,rows in data(HERE/'next.json').items():
        slug=next(z['slug'] for z in study if z['id'].startswith(prefix))
        for n,(x,y,label,feature) in enumerate(rows,13):
            study.append(dict(slug=slug,id=f'{prefix}{n}',label=label,feature=feature,
                              pixels={yr:[x-80,y-80] for yr in YEARS}))
    for slug,sc in src.items():
        inputs={}
        for yr in YEARS:
            path=args.review/slug/(yr+'.webp')
            assert digest(path)==sc['images'][yr]['sha256']
            inputs[yr]=Image.open(path).convert('RGB')
        for row in sorted((r for r in study if r['slug']==slug),key=lambda r:r['id']):
            tag=row['id']
            page,n=divmod(int(tag[2:])-1,4)
            if n==0:
                out=Image.new('RGB',(1280,1344),'#151515')
                draw=ImageDraw.Draw(out)
            for j,yr in enumerate(YEARS):
                x0,y0=row['pixels'][yr]
                x,y=j*320,n*336
                patch=inputs[yr].crop((x0,y0,x0+160,y0+160)).resize((320,320))
                out.paste(patch,(x,y))
                caption=row['feature']
                if page<3:
                    caption=f'{x0},{y0}   {caption[:25]}'
                draw.text((x,y+319),f'{tag} {yr}   {caption}',fill='white')
                for t in range(0,320,20):
                    size=12 if t%100==0 else 6
                    draw.line((x+t,y,x+t,y+size),fill='yellow')
                    draw.line((x+t,y+319-size,x+t,y+319),fill='yellow')
                    draw.line((x,y+t,x+size,y+t),fill='cyan')
                    draw.line((x+319-size,y+t,x+319,y+t),fill='cyan')
            if n==3:
                out.save(output/f'{tag[:2]}{page}.png')


if __name__=='__main__':
    main()

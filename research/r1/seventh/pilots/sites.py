"""Make private unregistered site comparisons with unchanged NYC OTI z18 tiles."""
import argparse
import csv
from hashlib import sha256
from math import atan, asinh, floor, pi, radians, tan
from pathlib import Path

from PIL import Image, ImageDraw
from shapely.geometry import shape
from replay import read, load, HERE


def xy(ll):
    return ((ll[0]+180)/360*2**26,(1-asinh(tan(radians(ll[1])))/pi)/2*2**26)


def main():
    ap=argparse.ArgumentParser()
    for k in ['raw','tiles','private_output']:
        ap.add_argument(k,type=Path)
    args=ap.parse_args()
    if args.private_output.resolve().is_relative_to(HERE.parents[3]):
        raise ValueError('Output must be a new directory outside the checkout')
    data=load(args.raw)
    known={r['path']:r['sha256'] for r in read(HERE.parents[1]/'second/tiles/receipts.json')['tiles']}
    field=next(v for v in data['AF'] if v['system']=='X010-ZN07-BASEBALL-1')
    pts=[v['location']['coordinates'] for v in data['BKTP'] if v['genusspecies'].startswith('Malus')
         and v.get('planteddate','').startswith('2023-06-15')]
    assert len(pts)==15
    sites=[('ball',shape(field['multipolygon']).centroid.coords[0],[field['multipolygon']['coordinates'][0][0]]),
           ('apple',[sum(p[k] for p in pts)/len(pts) for k in [0,1]],[pts])]
    with (HERE/'conflicts.csv').open() as stream:
        rows={r['tree_id']:r for r in csv.DictReader(stream)}
    for key in ['194647','16542']:
        ll=float(rows[key]['lon']),float(rows[key]['lat'])
        sites.append((key,ll,[[ll]]))
    sheet=Image.new('RGB',(1280,1280),'#333333')
    for i,(key,c,features) in enumerate(sites):
        x,y=[floor(n)-160 for n in xy(c)]
        for j,year in enumerate([1996,2024]):
            tile=Image.new('RGB',(320,320),'#222222')
            for a in range(x//256,(x+319)//256+1):
                for b in range(y//256,(y+319)//256+1):
                    path=f'{year}/{a}_{b}.tile'
                    if path not in known:
                        continue
                    f=args.tiles/path
                    assert sha256(f.read_bytes()).hexdigest()==known[path]
                    tile.paste(Image.open(f),(a*256-x,b*256-y))
            sheet.paste(tile,(j*320,i*320))
            dr=ImageDraw.Draw(tile)
            for feature in features:
                coords=[(a-x,b-y) for a,b in map(xy,feature)]
                if key=='ball':
                    dr.line(coords,fill='orange',width=1)
                else:
                    for a,b in coords:
                        dr.ellipse((a-4,b-4,a+4,b+4),outline='orange')
            sheet.paste(tile,((j+2)*320,i*320))
    args.private_output.mkdir(parents=True,exist_ok=False)
    sheet.save(args.private_output/'sites.png')


if __name__=='__main__':
    main()

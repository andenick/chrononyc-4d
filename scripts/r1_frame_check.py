"""Check source-to-screen transport independently of the renderer.

These comparisons detect flipped, substituted and mis-scaled textures. They
cannot certify historical ground registration or date individual features.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import cv2
import numpy as np

SIZES = {1440:(0,67,1092,833),390:(0,286,780,810)}
SLUGS = ['charlotte_st','eastern_pkwy','union_square','astoria_33_31']


def measure(frame, width, box, original):
    left,top,width_px,height_px=SIZES[width]
    # On the narrow layout the sticky canvas moves to the screen edge
    # when an inspector control scrolls into view. Read the fixed gutter,
    # independent of the aerial texture. Never search for an image match.
    if width==390:
        gutter=np.flatnonzero(np.all(frame[:,0]==[43,32,18],axis=1))
        if not len(gutter) or gutter[-1]-gutter[0]+1 != height_px:
            raise ValueError("Unexpected mobile stage")
        top=int(gutter[0])
    stage=frame[top:top+height_px,left:left+width_px]
    if stage.shape[:2]!=(height_px,width_px):
        raise ValueError('Unexpected screenshot dimensions')
    west,south,east,north=box
    dx,dy=east-west,north-south
    scale=1.06*max(dx/width_px,dy/height_px)
    w,h=dx/scale,dy/scale
    j,i=np.indices((height_px,width_px),dtype='float32')
    u=(i+.5-width_px/2)/w+.5
    v=(j+.5-height_px/2)/h+.5
    # Ignore overlay labels and controls. Compute source pixel centers at
    # exactly the expected position, never optimize pose against the screenshot.
    inside=(u>.04)&(u<.96)&(v>.26)&(v<.80)
    ref=cv2.remap(original,u*original.shape[1]-.5,v*original.shape[0]-.5,cv2.INTER_LINEAR)
    def compare(test):
        return round(float(np.corrcoef(stage[inside].ravel(),test[inside].ravel())[0,1]),5)
    return dict(pixels=int(inside.sum()),correlation=compare(ref),flipped=compare(ref[::-1]),
                shift_24px=compare(np.roll(ref,24,axis=1)))


def replay(root,frames):
    for slug in SLUGS:
        area=json.loads((root/'review'/slug/'scene.json').read_text())
        for year,source in area['images'].items():
            raw=(root/source['path']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=source['sha256']:
                raise ValueError('Source mismatch')
            original=cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_COLOR)
            for width in SIZES:
                name=f'{width}-{slug}-{year}.png'
                frame=cv2.imread(str(frames/name))
                metrics=measure(frame,width,area['box'],original)
                passed=(metrics['correlation']>.95 and
                        metrics['correlation']>max(metrics['flipped'],metrics['shift_24px'])+.05)
                yield dict(file=name,source_sha256=source['sha256'],**metrics,
                           transport='match' if passed else 'inspect',historical_review='open')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('build',type=Path)
    cli.add_argument('frames',type=Path)
    cli.add_argument('report',type=Path)
    args=cli.parse_args()
    rows=list(replay(args.build,args.frames))
    with args.report.open('w',newline='') as out:
        table=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        table.writeheader()
        table.writerows(rows)
    print(len(rows),'checks. Minimum original score',min(r['correlation'] for r in rows))
    for r in rows:
        if r['transport']!='match':
            print(r['file'],r['correlation'],r['shift_24px'],r['flipped'])
    if any(r['transport']!='match' for r in rows):
        raise SystemExit('Inspect mismatched frames')

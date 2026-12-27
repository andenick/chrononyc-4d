"""Measure the new linked map against the archived source rasters. Never register to it."""
from argparse import ArgumentParser
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
from r1h_light import require,ROOT,digest

PLAN=ROOT/'research/r1/tenth/link/design.json'


def measure(original,actual,box,frame):
    width=frame['width']
    cx,cy=frame['cx'],frame['cy']
    x0,y0,x1,y1=box
    rgb=np.asarray(Image.open(original).convert('RGB'))
    h,w=rgb.shape[:2]
    y,x=np.indices((480,720),dtype=np.float64)
    u=((cx+(x+.5-360)*width/720-x0)*w/(x1-x0)-.5).astype('float32')
    v=((y1-cy+(y+.5-240)*width/720)*h/(y1-y0)-.5).astype('float32')
    require(u.min()>=0 and v.min()>=0 and u.max()<=w-1 and v.max()<=h-1,'Crop crosses source boundary')
    ref=cv2.remap(rgb,u,v,cv2.INTER_LINEAR)
    got=np.asarray(Image.open(actual).convert('RGB'))
    require(got.shape==ref.shape,'Unexpected map size')
    gray=[cv2.cvtColor(img,cv2.COLOR_RGB2GRAY) for img in (ref,got)]
    # Use one common interior for every shift and mask no ambiguous features.
    a,b=gray
    grid=cv2.matchTemplate(b,a[24:-24,24:-24],cv2.TM_CCOEFF_NORMED)
    y,x=np.unravel_index(grid.argmax(),grid.shape)
    shift=[int(x-24),int(y-24)]
    offsets=[round(float(grid[24+i,24+j]),6) for i,j in [(0,-20),(0,20),(-20,0),(20,0)]]
    score=round(float(grid[24,24]),6)
    error=cv2.absdiff(ref,got)
    stats=dict(peak=shift,correlation=score,control=offsets,
               mae=round(float(error.mean()),4),p99=int(np.percentile(error,99)),
               accepted=False,transfer=bool(np.isfinite(grid).all() and max(map(abs,shift))<=1 and
                                            score>=.98 and score>max(offsets)+.02))
    return stats,[ref,got,np.minimum(255,8*error.astype(int)).astype('uint8')]


def verify(web,shots,out,slugs):
    require(not out.resolve().is_relative_to(ROOT),'Keep derivatives private')
    out.mkdir(exist_ok=True,parents=True)
    spec=json.loads(PLAN.read_bytes())
    total={}
    app=digest((web/'index.html').read_bytes())
    for slug in slugs or spec['sites']:
        d=shots/slug
        manifest=(d/'result.json').read_bytes()
        result=json.loads(manifest)
        require(result['index']==app and not result['accepted'] and not result['errors'],'Bad result')
        for k,v in (result['maps']|result['images']).items():
            require(digest((d/k).read_bytes())==v,'Capture drift')
        scene=json.loads((web/'review'/slug/'scene.json').read_bytes())
        info=dict(result=digest(manifest),observations={},screens=len(result['images']),
                  maps=len(result['maps']),draws=max(r['calls'] for r in result['traces']))
        guide=Image.new('RGB',(4*500,5*377),'#10222f')
        ink=ImageDraw.Draw(guide)
        for n,y in enumerate(spec['photo']):
            rel=scene['images'][str(y)]['path']
            require(digest((web/rel).read_bytes())==spec['source'][rel],'Changed photograph')
            frames=[r['frame'] for r in result['traces'] if r['frame']['only'] and r['frame']['year']==y]
            require(len(frames)==1,'Source control')
            stats,images=measure(web/rel,d/f'source-{y}.png',scene['box'],frames[0])
            images.append(np.asarray(Image.open(d/f'map-{y}.png').convert('RGB')))
            for col,(picture,title) in enumerate(zip(images,['R1H source crop','Browser · image only','8× absolute RGB difference','Linked plan · 2026 records'])):
                pos=col*500
                ink.text((pos+6,n*377+6),str(y)+'    '+title,font=ImageFont.truetype('DejaVuSans.ttf',19),fill='#b4ecd9')
                guide.paste(Image.fromarray(picture).resize((496,331)),(pos,n*377+36))
            info['observations'][str(y)]=stats
        guide.save(out/(slug+'.jpg'),quality=95)
        total[slug]=info
        print(slug,info['draws'],[(k,v['peak'],v['correlation'],max(v['control']),v['transfer']) for k,v in info['observations'].items()])
    (out/'transfer.json').write_text(json.dumps(dict(app=app,accepted=False,public=False,areas=total),indent=2)+'\n')
    require(all(v['transfer'] for s in total.values() for v in s['observations'].values()),'Transfer failure')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ['web','shots','out']:
        cli.add_argument(name,type=Path)
    cli.add_argument('slugs',nargs='*')
    verify(**vars(cli.parse_args()))

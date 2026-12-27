"""Compare camera panel crops against independently sampled source images."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json

import numpy as np
from PIL import Image,ImageFilter


def check(folder):
    def load(path):
        return json.loads(path.read_bytes())
    def require_hash(path,pin):
        if sha256(path.read_bytes()).hexdigest()!=pin:
            raise ValueError('Unexpected image')
    def score(image):
        return np.array(image.filter(ImageFilter.GaussianBlur(2)),dtype=float)
    report={}
    pins=load(folder/'run.json')['sources']
    for key,pin in pins.items():
        output=folder/(key+'.png')
        require_hash(output,pin)
        if key.endswith('-trace'):
            continue
        prefix,year=key.split('-')
        cam=load(next((folder/'frames').glob(prefix+'-*-plan.json')))
        scene=load(folder/'pack/review'/cam['area']/'scene.json')
        ref=scene['bankPhoto'] if year=='plate' else scene['images'][year]
        path=folder/'pack'/ref['path']
        require_hash(path,ref['sha256'])
        img=Image.open(path).convert('RGB')
        screen=Image.open(output).convert('RGB')
        assert screen.size==(720,480)
        if year=='plate':
            w=round(480*img.width/img.height)
            crop=img.resize((w,480),Image.Resampling.LANCZOS)
            screen=screen.crop(((720-w)//2,0,(720-w)//2+w,480))
        else:
            xmin,ymin,xmax,ymax=scene['box']
            x,y,_=cam['target']
            pixel=cam['width']/720
            sx,sy=img.width/(xmax-xmin),img.height/(ymax-ymin)
            transform=(sx*pixel,0,(x-360*pixel-xmin)*sx,0,sy*pixel,(ymax-y-240*pixel)*sy)
            crop=img.transform((720,480),Image.Transform.AFFINE,transform,Image.Resampling.BILINEAR)
        a,b=score(screen)[4:-4,4:-4],score(crop)[4:-4,4:-4]
        observed=float(np.mean(np.abs(a-b)))
        wrong=float(np.mean(np.abs(a-b[:,::-1])))
        assert observed<wrong*.25 and observed<3,(key,observed,wrong)
        report[key]=dict(sha256=ref['sha256'],mae=round(observed,3),reversed=round(wrong,3))
    assert len(report)==14
    return report


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('result',type=Path)
    a=cli.parse_args()
    a.result.write_text(json.dumps(check(a.folder),indent=2)+'\n')

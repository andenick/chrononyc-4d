"""Post hoc, check whether projected edges moved when changing the engaged columns."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
from r1ae_field import sha

def report(root):
    frames=json.loads((root/'report.json').read_bytes())['frames']
    result={}
    for width in (1280,390):
        for plate,angle in [(5,30),(3,-30),(4,0)]:
            prefix=f'{width}-{plate}-'
            states=[frames[prefix+key] for key in ('base','detail','back')]
            if len({r['state']['camera'] for r in states})!=1 or states[0]['canvas']!=states[-1]['canvas']:
                raise ValueError('Pose changed or control failed')
            def load(label):
                file=root/(prefix+label+'.png')
                if sha(file)!=frames[prefix+label]['canvas']:
                    raise ValueError('Canvas mismatch')
                with Image.open(file) as im:
                    return np.array(im.convert('RGB'),int)
            a,b=load('base'),load('detail')
            # Exclude viewport caption and toolbar. Report three thresholds because
            # relief shadows can be close in colour to monochrome backgrounds.
            top,bottom=len(a)//4,len(a)*3//4
            first,second=a[top:bottom],b[top:bottom]
            y,x=np.where((first!=second).any(axis=2))
            counts={}
            for level in (8,16,24):
                def mass(f):
                    return f[:,:,0]-f[:,:,2]>level
                delta=mass(first)!=mass(second)
                counts[level]=int(delta.sum())
            result[prefix[:-1]]=dict(angle=angle,rows=[top,bottom],changed=len(y),
                bounds=list(map(int,[x.min(),y.min()+top,x.max(),y.max()+top])),edgeOrShade=counts)
    return result

if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))

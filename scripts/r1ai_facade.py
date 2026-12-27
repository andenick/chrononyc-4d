"""Compare a frontal orthographic diagnostic with two independent readings of a plate."""
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from r1ae_field import sha

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtyfifth'


def band(xs,error):
    a,b,c,d=xs
    if error<0 or min(b-a,c-b,d-c)<=2*error:
        raise ValueError('Unresolved edges')
    return [round(r,7) for r in ((c-b-2*error)/(d-a+2*error),(c-b)/(d-a),(c-b+2*error)/(d-a-2*error))]


def readout(site,folder):
    plan=json.loads((DATA/'facade.json').read_bytes())
    report=json.loads((folder/'report.json').read_bytes())
    scan=site/'review/archive'/(plan['plate']+'.jpg')
    if (sha(scan)!=plan['plate'] or report['index']!=sha(site/'index.html') or
            not report['passed'] or report['errors'] or len(report['frames'])!=6):
        raise ValueError('Wrong frame set')
    out=dict(approved=False,plate={str(e):band(plan['x'],e) for e in plan['precision_px']},
             reviewer=band([1396,1577,1842,2025],3),geometry=35*.3048/24,scans={})
    for key,record in report['frames'].items():
        path=folder/(key+'.png')
        if sha(path)!=record['canvas']:
            raise ValueError('Changed canvas')
        cam=json.loads(record['state']['camera'])
        x,y,z=np.subtract(cam['xyz'],cam['target'])
        el=math.atan2(z,math.hypot(x,y))
        if abs(math.atan2(x,-y)-.125)>1e-5 or abs(el-.04*math.pi)>1e-5:
            raise ValueError('Off the model normal')
        with Image.open(path) as im:
            w,h=im.size
            a=np.asarray(im.convert('RGB'),np.int16)
        px=w*cam['projection'][0]/2
        samples=[]
        # Heights are on the mid-plane through the orbit target. The nearer
        # face is observed slightly higher at this finite elevation.
        for height in range(5,10):
            row=math.floor(h/2+(cam['target'][2]-height)*px*math.cos(el))
            for cut in [16,8,24]:
                # Diagnostic tan mass on monochrome 1924. Retain extra runs.
                edges=(np.flatnonzero(np.diff(a[row,:,0]-a[row,:,2]>cut))+1).tolist()
                entry=dict(height=height,row=row,cut=cut,edges=edges)
                if len(edges)==4:
                    entry['range']=band(edges,1)
                    entry['opening']=edges[2]-edges[1]
                    entry['outside']=edges[3]-edges[0]
                samples.append(entry)
        out['scans'][key]=dict(pixelsPerMetre=round(px,6),samples=samples)
    for width in (1280,390):
        rows=report['frames']
        if rows[f'{width}-1892-0']['canvas']!=rows[f'{width}-1892-2']['canvas']:
            raise ValueError('Changed on return')
    return out


if __name__=='__main__':
    print(json.dumps(readout(*map(Path,sys.argv[1:])),indent=2))

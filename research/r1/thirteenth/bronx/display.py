"""Private comparison on all decoded display dots. No new roof fitting."""
import base64
from pathlib import Path
import sys
import numpy as np
from audit import read

doc=read(Path(sys.argv[1])/'review/charlotte_st/scene.json')
items=doc['sections']['cases']
for i in ('2010282','2010285'):
    p,=[case for case in items if case['bin']==i]
    current,=[row for row in doc['records'] if row['bin']==i]
    model=p['pitch']
    xyz=np.array(model['xyz']).reshape(-1,3)
    z=xyz[:,2]
    ridge=xyz[z==z.max(),:2].mean(axis=0)
    u=np.asarray(model['axis'])
    eave=z[z>0].min()
    width=max(abs((xyz[:,:2]-ridge)@u))
    for layer in ['4920','9306']:
        f=p['flights'][layer]
        raw=base64.b64decode(f['roof'])
        q=np.frombuffer(raw,dtype='<i2').reshape(-1,3)*.01+np.asarray(f['base'])
        assert len(q)==f['nDisplay']
        pred=z.max()-(z.max()-eave)*abs((q[:,:2]-ridge)@u)/width
        error=q[:,2]-pred
        print(i,layer,len(q),*map(lambda a:round(float(a),3),
               [eave,z.max(),np.median(abs(q[:,2]-current['height'])),np.median(abs(error))]),
              int((error>1).sum()),int((error < -1).sum()))

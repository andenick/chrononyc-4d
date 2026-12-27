"""Compare the display packets with independently decoded R1J survey returns."""
from cloud import *
from collections import Counter
import base64


def unpack(raw,base):
    return np.frombuffer(base64.b64decode(raw,validate=True),dtype='<i2').reshape(-1,3)/100+base


def verify(scene,inv,ends,meshes,cache,packet):
    buildings=dict(ends=ends,study=group(sections(meshes['study'],.1)),released=group(sections(meshes['released'],.1)))
    q={}
    for layer in ['9306','4920']:
        acq=packet[layer]
        base=acq['base']
        p=np.load(cache/(layer+'.npy'))
        gt=p[p[:,3]==2]
        grade=np.median(gt[inside(inv.buffer(8),gt)&~inside(inv,gt),2])
        assert abs(grade-acq['grade'])<.0001
        p[:,2]-=grade
        ground=p[(p[:,3]==2)&inside(inv.buffer(10),p)]
        roof=p[((p[:,3]==1)|(p[:,3]==6))&(p[:,4]==1)&inside(inv,p)]
        z=roof[inside(inv.buffer(-1.5),roof),2]
        levels=np.percentile(z,[10,50,90])
        assert np.allclose(levels,acq['percentiles'],atol=.00051)
        assert len(roof)==acq['nFirst'] and len(z)==acq['nInside']
        raw_ground=unpack(acq['ground'],base)
        raw_roof=unpack(acq['roof'],base)
        assert len(raw_ground)==acq['nPlaza'] and len(raw_roof)==acq['nDisplay']
        def pairs(points):return Counter(tuple(v) for v in np.rint((points[:,:3]-base)*100).astype(int))
        cells={}
        for row in roof:
            u=tuple(np.floor(row[:2]*4).astype(int))
            if u not in cells or cells[u][2]<row[2]:cells[u]=row
        for raw,source in [(raw_ground,ground),(raw_roof,np.array(list(cells.values())))]:
            same=(pairs(raw)&pairs(source)).total()
            assert same==len(raw)==len(source),(layer,same,len(raw),len(source))
        counts={}
        for name,models in buildings.items():
            counts[name]={side:[int(inside(v.buffer(-m),raw_ground).sum()) for m in [0,.5]] for side,v in models.items()}
        q[layer]=dict(grade=float(grade),n=len(raw_ground),roof=len(raw_roof),counts=counts)
    return q

if __name__=='__main__':
    root,cache,folder=map(Path,sys.argv[1:])
    acq=read(folder/'readings.json')['targets']['3347227']
    samples=read(folder/'cloud.json')['3347227']
    print(verify(*load(root),cache,{l:{**v,**samples[l]} for l,v in acq.items()}))

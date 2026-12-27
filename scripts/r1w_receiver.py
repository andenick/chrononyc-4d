"""Compare fixed-camera receiver pixels with an independent triangle projection."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from PIL import Image
from shapely import MultiPoint, contains_xy, polygons, union_all
from r1_pilots_bounds import arrays

ARCH='tilesets/pilot_zone_b_eastern_pkwy/meshes/bldg_bk_gap_arch_1892.glb'
CENTER=np.array([-118.79,0,55.941])
U=(np.arange(640)+.5)*.25-80
X,Z=np.meshgrid(U+CENTER[0],U+CENTER[2]-12)


def project(points,direction):
    x,y,z=direction
    if y<=0:
        raise ValueError('Below horizon')
    return points[:,[0,2]]-(points[:,1:2]+.18)*np.array([x/y,z/y])


def prediction(data,direction,kind):
    if kind=='box':
        pts=CENTER+np.array([[x,y,z] for x in (-5,5) for z in (-5,5) for y in (0,20)])
        return MultiPoint(project(pts,direction)).convex_hull
    assert kind=='arch'
    faces=[]
    for pos,index,color in arrays(data):
        assert not color[:,3].any()
        faces.append(project(pos,direction)[index])
    return union_all(polygons(np.concatenate(faces)),grid_size=.00001)


def score(shape,observed):
    core=contains_xy(shape.buffer(-1.5),X,Z)
    outside=~contains_xy(shape.buffer(1.5),X,Z)
    false=observed&outside
    shift=contains_xy(shape.buffer(-1.5),X-20,Z)
    assert core.any() and shift.any()
    return dict(pixels=int(observed.sum()),core=int(core.sum()),miss=int((core&~observed).sum()),
                recall=round(float(observed[core].mean()),6),outside=int(false.sum()),
                shifted=round(float(observed[shift].mean()),6),
                xor=int((observed^contains_xy(shape,X,Z)).sum()))


def evaluate(site,frames):
    data=(site/ARCH).read_bytes()
    receipt=json.loads((frames/'report.json').read_bytes())
    assert np.array_equal(receipt['context']['center'],CENTER)
    assert not receipt['errors'] and receipt['context']['implemented']
    report={'arch':sha256(data).hexdigest(),'scores':{}}
    for key,trial in receipt['captures'].items():
        row=trial['plane']
        assert trial['stress']==row and trial['aerial']==trial['return']
        def read(field):
            path=frames/(row[field]+'.png')
            assert sha256(path.read_bytes()).hexdigest()==row[field]
            return np.array(Image.open(path).convert('RGB'))
        for name in ['box','arch']:
            mask=(read(name)!=read('empty')).any(axis=2)
            assert mask.sum()==row[name+'Pixels'] and trial['aerial'][name+'Pixels']==0
            if row['dir'][1]<=0:
                assert not mask.any()
                continue
            scorecard=score(prediction(data,row['dir'],name),mask)
            report['scores'][key+'/'+name]=scorecard
    assert len(report['scores'])==10
    report['passed']=all(r['recall']>=.94 and r['outside']==0 and r['shifted']<.94 for r in report['scores'].values())
    return report


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('site','frames'):
        cli.add_argument(name,type=Path)
    out=evaluate(**vars(cli.parse_args()))
    print(json.dumps(out,indent=2))
    assert out['passed']

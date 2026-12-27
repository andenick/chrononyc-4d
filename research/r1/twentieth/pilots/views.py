"""Offline shared-ground versus R1S strip imagery and school axis comparison."""
from pathlib import Path
import json
import hashlib
import sys
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
read=lambda path:json.loads(path.read_bytes())
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
keys=['bxWalk','bxFront','bxCorner','bkFront','bkWing']


def packed(p):
    return np.array(Image.open(p).convert('RGB'),np.int32)@[65536,256,1]


def groups(grid):
    cells={tuple(row[:2]):n+10000 for n,row in enumerate(grid)}
    parts=[]
    while cells:
        q=[next(iter(cells))]
        ids=[]
        while q:
            i,j=q.pop()
            ident=cells.pop((i,j),None)
            if ident is not None:
                ids.append(ident)
                q.extend([(i-2,j),(i,j-2),(i+2,j),(i,j+2)])
        parts.append(ids)
    return parts


def parts_ids(tiles,left):
    dist=np.linalg.norm(np.array(tiles)[:,:2]-left,axis=1)
    connected=sorted(groups(tiles),key=lambda g:dist[np.array(g)-10000].min())
    return connected[-1]


def check(path, key, grid):
    stem=key[:2]+'-2024-07-01-'+key
    source=path/(stem+'.json')
    r=read(source)
    tiles=grid[r['area']]
    assert len(tiles)==r['terrain']
    files={k:path/(stem+'-'+k+'.png') for k in r['sha256']}
    for k,p in files.items():
        assert sha(p)==r['sha256'][k]
    image=packed(files['id'])
    subject=image==r['focus']
    y=np.arange(image.shape[0])[:,None]
    below=subject.any(0) & (y>np.where(subject,y,-1).max(0))
    ground=image>=10000
    below_building=(image>0)&(image<10000)&below
    left=np.array(r['eye'][:2])
    dist=np.linalg.norm(np.array(tiles)[:,:2]-left,axis=1)
    parts=[]
    for part in groups(tiles):
        weight=np.isin(image,part)
        parts.append(dict(cells=len(part),px=int(weight.sum()),below=int((weight&below).sum()),
                          nearest_center_m=round(float(dist[np.array(part)-10000].min()),2)))
    parts.sort(key=lambda p:p['nearest_center_m'])
    out=dict(sidecar=sha(source),grid_sha=sha(path/(key+'-grid.png')),parts=parts,
             subject_px=int(subject.sum()),ground_px=int(ground.sum()),other_below_px=int(below_building.sum()),
             empty_between_ground_px=int(((image==0)&np.maximum.accumulate(ground,0)&np.maximum.accumulate(ground[::-1],0)[::-1]).sum()))
    old=scratch/'r1s/b/terrain'/path.name
    previous=old/(stem+'-id.png')
    prior=read(old/(stem+'.json'))
    assert sha(previous)==prior['sha256']['id']
    assert all(prior[k]==r[k] for k in ['projection','eye','target','focus'])
    prev=packed(previous)
    prev_subject=prev==r['focus']
    old_below=prev_subject.any(0)&(y>np.where(prev_subject,y,-1).max(0))
    old_other=(prev>0)&(prev<10000)&old_below
    replaced=np.isin(image,parts_ids(tiles,left))
    out['old_below_px']=int(old_other.sum())
    out['old_below_to_far_grid_px']=int((old_other&replaced).sum())
    if key.startswith('bx'):
        mid=np.array(read(here/'entrance.json')['wall_center_xy'])
        eye=np.array(r['eye'])
        target=np.array(r['target'])
        direction=target-eye
        direction=direction/np.linalg.norm(direction)
        lateral=np.cross(direction,[0,0,1])
        lateral/=np.linalg.norm(lateral)
        up=np.cross(lateral,direction)
        ray=np.array([*mid,3])-eye
        u,v,w=np.array([lateral,up,direction])@ray
        f=360/np.tan(np.radians(27.5))
        px,py=360+f*u/w,240-f*v/w
        out['hypothesis_z3']=dict(xy_px=[round(px,2),round(py,2)],center_plane_m=round(w,3))
        if 0<=px<720 and 0<=py<480:
            depth=packed(files['depth'])[int(py),int(px)]/1000
            out['hypothesis_z3'].update(depth_m=depth,visible_subject=bool(subject[int(py),int(px)]))
    return out


def run(stage):
    pack=scratch/'r1t'/stage
    grid=read(here.parent/'grid'/(stage+'.json'))
    result={'app':sha(pack/'pack/index.html')}
    for key in keys:
        for mode in ('survey','survey-study'):
            result[key+'_'+mode]=check(pack/'terrain'/mode,key,grid)
    return json.dumps(result,indent=2)+'\n'


if __name__=='__main__':
    for stage in sys.argv[2:]:
        if stage=='--write':
            continue
        body=run(stage)
        output=here/(stage+'-views.json')
        if '--write' in sys.argv:
            output.write_text(body)
        else:
            assert body==output.read_text()
            print(stage,'pilot frames matched.')

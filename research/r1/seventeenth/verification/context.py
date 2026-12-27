"""R1Q reference geometry in local metres. Diagnostic cameras are specified outside the browser."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import sys,json,math
import numpy as np
from shapely.geometry import Point,LineString,Polygon
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'sixteenth/verification'))
from rays import read,sha,render,basis,extrude,normalized,W,H
from compare import get_rgb,edge,stats,overlap,offset
SPEC=read(HERE/'design.json')
SHORT=dict(zip(SPEC['pins'],('bx','bk','mn','qn'),strict=True))
SUBJECTS=dict(zip(SHORT,[['2009865'],['3029665'],['1017788'],['4009053','4008898']],strict=True))
# Subset of TimelineHolds that overlaps any of the four annual test dates.
HOLDS={'bldg_bk_b1179_3029639':2019,'5zhs-2jue-922813-0':2004,'5zhs-2jue-989383-0':2006}


def eligible(r,date):
    if date not in SPEC['dates']:raise ValueError('No eligible rule frozen for this date')
    if not r.get('parts') or (r.get('height') or 0)<=0:return False
    if r['id'] in SPEC['excluded'] or r['kind'] in ('monument','context'):return False
    yr=int(date[:4])
    if yr<=HOLDS.get(r['id'],0):return False
    bn=r.get('bin')
    if bn=='2127567' or bn=='2010282' and yr<1986:return False
    if bn=='1017788' and r['kind']=='building' and yr<1956:return False
    if r.get('start') and r.get('stop'):return r['start']<=date<=r['stop']
    return bool(r.get('built') and r['built']<yr and (r['kind']=='building' or (r.get('end') or 0)>yr))


@lru_cache(None)
def records(root,area):
    f=root/'review'/area/'scene.json'
    if sha(f.read_bytes())!=SPEC['pins'][area]:raise ValueError('Scene hash changed')
    doc=read(f)
    if doc['slug']!=area or doc['public'] or doc['registration_accepted']:raise ValueError('Scope changed')
    assert len(set(r['id'] for r in doc['records']))==len(doc['records'])
    return dict(enumerate(doc['records'],1))


@lru_cache(None)
def solids(raw):
    return [Polygon(outer,holes) for outer,*holes in json.loads(raw)]


def polygons(r):
    return solids(json.dumps(r['parts'],separators=(',',':')))


@lru_cache(None)
def triangles(raw,height):
    return extrude(dict(parts=json.loads(raw),height=height))


def shapes(rows):
    return [(k,triangles(json.dumps(r['parts'],separators=(',',':')),r['height'])) for k,r in rows.items()]


def clearance(q,rows):
    eye=Point(q['eye'][:2])
    nearest=None
    inside=[]
    for code,r in rows.items():
        for p in polygons(r):
            if 0<=q['eye'][2]<=r['height']:
                d=-p.boundary.distance(eye) if p.contains(eye) else p.distance(eye)
                if d<=0:inside.append(code)
                if nearest is None or d<nearest[0]:nearest=d,code
    if nearest is None:return None
    return dict(signed_m=round(nearest[0],6),code=nearest[1],inside=inside)


def intervals(hit,eye,step):
    if hit.is_empty:return
    if hasattr(hit,'geoms'):
        for part in hit.geoms:yield from intervals(part,eye,step)
    else:
        t=(np.asarray(hit.coords)-eye)@step/(step@step)
        yield t.min(),t.max()


def axis(q,rows):
    """Analytic horizontal footprint intervals intersected with finite vertical slabs."""
    eye,rot=basis(q)
    step=rot[:2,2]
    dz=rot[2,2]
    assert np.linalg.norm(step)>1e-9
    segment=LineString([eye[:2],eye[:2]+2000*step])
    hits=[]
    for k,r in rows.items():
        if abs(dz)<1e-12 and not 0<=eye[2]<=r['height']:continue
        lo,hi=sorted([-eye[2]/dz,(r['height']-eye[2])/dz]) if abs(dz)>=1e-12 else (0.,2000.)
        if hi<0:continue
        entries=[max(a,lo,0.) for p in polygons(r) if p.intersects(segment)
                 for a,b in intervals(p.intersection(segment),eye[:2],step) if max(a,lo,0.)<=min(b,hi)]
        if entries:hits.append((round(float(min(entries)),6),k))
    return sorted(hits)


def target_view(q,rows,code,ids):
    isolated=render(q,shapes({code:rows[code]}))[0]==code
    blocked=Counter(str(k) for k in ids[isolated&(ids!=code)])
    count=int(isolated.sum())
    kept=int((isolated&(ids==code)).sum())
    border=isolated&((np.arange(W)% (W-1)==0)|(np.arange(H)[:,None]%(H-1)==0))
    return dict(alone=count,retained=kept,blocked=dict(blocked),fraction=round(kept/count,7) if count else None,
                frame=round(kept/ids.size,7),clipped=int(border.sum()))


def predict(q,all_rows):
    day=q['date']
    rows={k:r for k,r in all_rows.items() if eligible(r,day)}
    unused={k:r for k,r in all_rows.items() if k not in rows and r.get('parts') and (r.get('height') or 0)>0}
    ids,mm=render(q,shapes(rows))
    ray=axis(q,rows)
    chosen={k:r for k,r in rows.items() if r.get('bin') in SUBJECTS[q['area']]}
    targets={str(k):dict(bin=r['bin'],id=r['id'],**target_view(q,rows,k,ids)) for k,r in chosen.items()}
    details=dict(clearance=clearance(q,rows),other_epoch_or_withheld=clearance(q,unused),axis=ray[:5],
                 targets=targets,admitted=len(rows),front=int((ids>0).sum()),seen=int(np.unique(ids[ids>0]).size),
                 axis_first=rows[ray[0][1]]['id'] if ray else None)
    return details,rows,ids,mm


def agenda(root):
    original=read(HERE.parent/'street/design.json')['controls']
    poses=[]
    for name,record in original.items():
        f=root.parent/'frames'/(name+'.json')
        if sha(f.read_bytes())!=record['frame']:raise ValueError('Changed R1P control')
        q=read(f)
        assert record['scene']==SPEC['pins'][q['area']]
        assert all(record[k]==q[k] for k in ('eye','target'))
        poses.append({k:q[k] for k in ('area','key','eye','target')})
    for group in ('pilots','atlas'):
        for q in read(HERE.parent/group/'poses.json'):
            poses.append({k:q[k] for k in ('area','key','eye','target','bin')})
    assert len(poses)==13
    return {SHORT[q['area']]+'-'+date+'-'+q['key']:dict(q,date=date,hfov=55,up=[0,0,1])
            for date in SPEC['dates'] for q in poses}


def preflight(root,out):
    out.mkdir(exist_ok=True,parents=True)
    result=dict(public=False,accepted=False,design=sha((HERE/'design.json').read_bytes()),frames={})
    for name,q in agenda(root).items():
        data=records(root,q['area'])
        details,rows,ids,mm=predict(q,data)
        frame=dict(input=q,prediction=details,ids=sha(ids.tobytes()),depth=sha(mm.tobytes()))
        np.savez_compressed(out/(name+'.npz'),ids=ids,mm=mm)
        result['frames'][name]=frame
        print(name,details['admitted'],details['seen'],details['clearance'],details['axis_first'],
              [(t['bin'],t['alone'],t['retained'],t['blocked']) for t in details['targets'].values()],flush=True)
    (out/'predictions.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':preflight(*map(Path,sys.argv[1:]))

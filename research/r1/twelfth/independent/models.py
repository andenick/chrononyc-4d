"""Independent dated model subsets on exactly the prescribed date list."""
from project import *
from geometry import shapes, HELD
import cv2
import hashlib

BOOK=read(HERE.parent/'street/design.json')
NOW='2026-12-26'
cv2.setNumThreads(1)


def available(r,date):
    year=int(date[:4])
    if r['id'] in HELD or r['kind'] in ['proxy','monument'] or not r.get('parts'):return False
    if not (r.get('mesh') or r.get('height')):return False
    if r.get('bin')=='2010282' and year<1986:return False
    if r.get('bin')=='3347227' and date<'1892-10-21':return False
    if r.get('bin')=='1017788' and year<1956:return False
    if r['id']=='bldg_bk_b1179_3029639' and year<=2019:return False
    if r['id']=='5zhs-2jue-922813-0' and year<=2004:return False
    if r['id']=='5zhs-2jue-989383-0' and year<=2006:return False
    if 'start' in r:return r['start']<=date<=r['stop']
    if date==NOW:return r['kind']=='building'
    if not r.get('built') or year<=r['built']:return False
    return r['kind']=='building' or year<r.get('end',0)


def model(root,d,date,cache):
    g=Geometry.__new__(Geometry)
    g.ids=[]
    meshes=[]
    for r in d['records']:
        if not available(r,date):continue
        label=None
        if r.get('studies'):
            phases=[v for v in r['studies'] if v['year']<=int(date[:4])]
            label=phases[-1]['year']
            r={**r,'studies':phases}
        key=(r['id'],label)
        if key not in cache:cache[key]=np.concatenate(list(shapes(root,r,True)))
        part=cache[key]
        g.ids.extend([r['id']]*len(part))
        meshes.append(part)
    g.tris=np.concatenate(meshes) if meshes else np.zeros((0,3,3))
    return g


def name(bn,date,view):
    return '-'.join([bn,date,view])


def view_pose(slug,bn,v,version='b'):
    if v in ('archive','reverse'):
        w=read(HERE/'witness.json')[version][bn]
        return dict(eye=w['eye' if v=='archive' else 'reverse'],target=w['target'],bin=bn)
    data='rejected.json' if v.startswith('recipe') else 'poses.json'
    return next(q for q in read(HERE/data)[slug] if q['bin']==bn)


def predict(root,out,version='b'):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    out.mkdir(parents=True,exist_ok=True)
    report={'accepted':False,'plan':digest(HERE/'render-plan.json'),'inputs':BOOK['source'],'trials':{}}
    for slug,subjects in BOOK['targets'].items():
        path=root/'review'/slug/'scene.json'
        assert digest(path)==BOOK['source'][slug]
        d=read(path)
        cache={}
        for bn,dates in subjects.items():
            witness=read(HERE/'witness.json')[version].get(bn,{})
            extra=[witness['year']] if witness else []
            for date in dates+[NOW]+extra:
                context=model(root,d,date,cache)
                views=['eye','study']+(['recipe','recipeTilt'] if date==NOW else [])
                if date in extra:views+=['archive']+(['reverse'] if 'reverse' in witness else [])
                for v in views:
                    q=view_pose(slug,bn,v,version)
                    case=name(bn,date,v)
                    visible=available(uid(d,bn),date)
                    measurement,mask,solo=project(SimpleNamespace(model=context,d=d),q,
                                    v in ('study','recipeTilt'),960,with_solo=True)
                    assert bool(solo.any())==visible,(bn,date,v,visible)
                    for mode,raster in [('all',mask),('solo',solo)]:
                        fp=out/(case+'-'+mode+'.png')
                        assert cv2.imwrite(str(fp),np.uint8(raster)*255)
                        measurement[mode]=dict(pixels=int(raster.sum()),sha256=digest(fp))
                    report['trials'][case]=dict(slug=slug,bin=bn,date=date,view=v,available=visible,
                                                active=len(set(context.ids)),**measurement)
            print(slug,bn,'predicted',len(report['trials']),flush=True)
    (out/'predictions.json').write_text(json.dumps(report,indent=2,default=float)+'\n')


if __name__=='__main__':
    predict(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])

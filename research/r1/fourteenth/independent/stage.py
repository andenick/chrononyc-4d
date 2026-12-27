"""Independent stage and drawing-buffer checks for crop-space data transfer."""
from identity import *
from shapely.geometry import box
from collections import Counter

def inspect(root,old,out):
    out.mkdir(exist_ok=True)
    cases=read(HERE/'identity.json')['sites']
    data=read(HERE.parent/'change/dates.json')
    report=dict(public=False,accepted=False,sites={})
    bounds=box(0,0,256,256)
    for bn in BINS:
        s=cases[bn]
        path=Path('review')/s['area']/'scene.json'
        raw=read(old/path)
        assert digest(old/path)==s['scene']
        scene=read(root/path)
        emitted=scene.pop('dates')
        assert emitted['years']==LAYERS and not emitted['public'] and not emitted['accepted']
        assert raw==scene
        frame,=[q for q in emitted['cases'] if q['bin']==bn]
        assert frame['uid']==s['source']['id']
        assert digest(root/frame['path'])==frame['sha256']==data[bn]['sha256']
        subject,=[r for r in raw['records'] if r['id']==frame['uid']]
        left,top,project=local(raw,subject)
        neighbors={r['uid']:r for r in frame['neighbors']}
        assert len(neighbors)==len(frame['neighbors'])
        kinds=Counter()
        seen=set()
        errors=[]
        for r in raw['records']:
            if not r.get('parts'):continue
            p=pixel(polygon(r),project)
            if not p.intersects(bounds):continue
            row=neighbors[r['id']]
            kinds[r['kind']]+=1
            seen.add(r['id'])
            for a,b in zip(r['parts'],row['parts'],strict=True):
                for u,v in zip(a,b,strict=True):
                    x,y=project(*np.array(u).T)
                    errors.extend(np.linalg.norm(np.column_stack((x,y))-np.array(v),axis=1))
        assert seen==set(neighbors)
        damage=[]
        main=pixel(polygon(subject),project)
        assert frame['masks'].keys()==raw.get('masks',{}).keys()
        for y,rings in frame['masks'].items():
            for a,b in zip(raw['masks'][y]['rings'],rings,strict=True):
                x,y1=project(*np.array(a).T)
                errors.extend(np.linalg.norm(np.column_stack((x,y1))-np.array(b),axis=1))
                part=Polygon(b).intersection(bounds)
                if part.area:damage.append(dict(year=int(y),bounds=list(part.bounds),area=part.area,overlap=part.intersection(main).area))
        assert max(errors)<1
        report['sites'][bn]=dict(scene=digest(root/path),kinds=dict(kinds),vertices=len(errors),
            max_error_px=round(float(max(errors)),8),damage=damage)
        print(bn,report['sites'][bn])
    save(out/'stage.json',report)

if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))

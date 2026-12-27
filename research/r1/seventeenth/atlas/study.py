"""Independent context/isolation checks and descriptive image-plane span ratios, never calibration."""
import json
from PIL import Image
from render import check
from poses import ROOT, read, sha, Path, sys, np, values, FOCAL


def readpass(root, mode):
    rgb = np.array(Image.open(str(root)+'-'+mode+'.png').convert('RGB'),int)
    return rgb if mode=='color' else rgb@np.array([65536,256,1])


def scan(scene,folder,tag,y):
    prefix=folder/'studies'/tag
    f=read(prefix.with_suffix('.json'))
    eye=np.array(f['eye'])
    forward=f['target']-eye
    forward/=np.linalg.norm(forward)
    horizontal=np.cross(forward,[0,0,1])
    horizontal/=np.linalg.norm(horizontal)
    vertical=np.cross(horizontal,forward)
    direction=forward+(np.arange(720)[:,None]-359.5)*horizontal/FOCAL+(239.5-y)*vertical/FOCAL
    depth=readpass(prefix,'depth')[y]/1000.
    xyz=eye+depth[:,None]*direction
    r=scene['records'][f['focus']-1]
    ring=np.array(r['parts'][0][0])
    tangent=ring[14]-ring[13]
    span=np.linalg.norm(tangent)
    tangent/=span
    inward=np.array([tangent[1],-tangent[0]])
    local=xyz[:,:2]-ring[13]
    u,v=local@inward,local@tangent
    shaft_height=xyz[:,2]-1.26
    radius=.76+(.61-.76)*shaft_height/10.67
    columns=[]
    for j in [7,5,3,1]:
        # Reconstruct visible shaft pixels from their independent camera-space depths.
        distance=np.hypot(u-1.11,v-span*j/8)
        xs=np.flatnonzero((abs(distance-radius)<.015)&(shaft_height>=0)&(shaft_height<=10.67))
        assert len(xs)
        columns.append([int(xs.min()),int(xs.max())])
    signal=readpass(prefix,'color')[y]
    dark=(signal[:,0]<120)&(readpass(prefix,'id')[y]==f['focus'])
    runs=np.where(np.diff(np.r_[0,dark,0]))[0].reshape(-1,2)
    apertures=[[int(a),int(b-1)] for a,b in runs if f["key"]=="bankcorner" and a>360 and b-a>3]
    return dict(y=y,columns=columns,openings=apertures)


def inspect(base):
    result=check(base)
    index=read(base/'run.json')
    score=result['studies']={}
    widths={}
    for name,obs in result['frames'].items():
        doc=read(base/'frames'/(name+'.json'))
        assert doc['box'][2]==widths.setdefault(doc['key'],doc['box'][2])
        assert min(obs.get('margins_xy',[3]))>=3
    result['widths']=widths
    for name,pin in index['studies'].items():
        if name[:2] not in ('mn','qn'):
            continue
        path=base/'studies'/(name+'.json')
        assert sha(path)==pin
        sample=read(path)
        context=read(base/'frames'/path.name)
        for mode,digest in sample['sha256'].items():
            assert sha(path.with_name(name+'-'+mode+'.png'))==digest
        assert all(sample[k]==context[k] for k in ('date','eye','target','box','focus'))
        assert all(sample['sha256'][k]==context['sha256'][k] for k in ('trace','map'))
        code=sample['focus']
        assert sample['date']=='2024-07-01' and code>0
        a,b=[readpass(base/t/name,'id')for t in ['frames','studies']]
        gained=(b==code)&(a!=code)
        lost=(a==code)&(b!=code)
        counts=np.unique(a[gained],return_counts=True)
        codes={row['code']:row['bin'] for row in context['rows']}
        same=(a==code)&(b==code)
        delta=np.abs(readpass(base/'frames'/name,'depth')-readpass(base/'studies'/name,'depth'))
        score[name]=dict(pin=pin,status=sample['status'],context=context['status'],lost=int(lost.sum()),
                         gained=int(gained.sum()),replaced={codes.get(c,'none'):int(n)for c,n in zip(*counts)},
                         changed_over50mm=int((same&(delta>50)).sum()),focus=int((b==code).sum()))
    assert len(score)==7
    scene=read(base/'pack/review/union_square/scene.json')
    photo=base/'pack/review/union_square/Wurts-XLI.jpg'
    assert sha(photo)==read(ROOT/'results.json')['results']['bankcorner']['photo_sha']
    assert sha(base/'studies/Wurts.png')==index['plate']
    result['photo']=index['plate']
    anchor=read(ROOT/'plate_design.json')
    a,b=anchor['columns'],anchor['openings']
    u,v=anchor['column_uncertainty'],anchor['opening_uncertainty']
    result['photo_ratio_range']=values([(np.ptp(a)+j*u)/(np.ptp(b)-j*v) for j in [-2,0,2]])
    sections={}
    for pose in ['bankfront','bankcorner']:
        sections[pose]=[]
        for y in [290,300,310]:
            m=scan(scene,base,'mn-2024-07-01-'+pose,y)
            if pose=='bankcorner':
                assert len(m['openings'])==5
                m['ratio']=round(float(np.ptp(np.mean(m['columns'],axis=1))/np.ptp(np.mean(m['openings'],axis=1))),4)
            sections[pose].append(m)
    result['sections']=sections
    # Pose sensitivity only. These axes are drawn from BankStudy.ts in candidate B,
    # after viewing the plate. They do not measure the historic building.
    rec,=[r for r in scene['records'] if r.get('bin')=='1017788']
    verts=np.array(rec['parts'][0][0])
    side=verts[14]-verts[13]
    span=np.linalg.norm(side)
    side/=span
    u=np.array([side[1],-side[0]])
    cols=verts[13]+np.array([7,5,3,1])[:,None]*side*span/8+1.11*u
    bays=verts[13]+(3.069+(np.arange(5)[:,None]+.5)*(37-3.069)/5)*u-.886*side
    result['hypothetical']=[]
    for xy in [[24,-62],[29,-55]]:
        front=verts[9]-xy
        front/=np.linalg.norm(front)
        def coord(a):
            return 360+FOCAL*((a-xy)@np.array([front[1],-front[0]]))/((a-xy)@front)
        result['hypothetical'].append(dict(eye=xy,shaft_axis=values(coord(cols)),bay_axis=values(coord(bays)),
                                             level_ratio=values(np.ptp(coord(cols))/np.ptp(coord(bays)))))
    return result


if __name__=='__main__':
    d=inspect(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(d, indent=2))
    else:
        assert d==read(ROOT/'study.json')
        print('Street elevation and isolation checks reproduced.')

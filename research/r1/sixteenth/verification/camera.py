"""Re-create stations from the agenda, source geometry and the older street camera book."""
from rays import *
from pyproj import Proj,Transformer
from scipy.spatial.transform import Rotation
import re

AGENDA=read(HERE.parent/'camera/design.json')
SLUGS=list(PLAN['subjects'])
WIDTH=dict(zip(SLUGS,[132,240,112,90]))
ORBIT={SLUGS[0]:(70,15), SLUGS[1]:(105,22)}
DATES={area:re.findall(r'\d{4}-\d{2}-\d{2}',' '.join(family))
       for area,family in zip(SLUGS,AGENDA['controls'].values(),strict=True)}
NEAR,FAR=.1,2000
COLORS=[0xf7ab56,0x4fd5ce]


def station(root,area,wide=False,correction='subject'):
    doc=read(root/'review'/area/'scene.json')
    points=[]
    for bn,r in source(root,area).items():
        info,tri=load(root,area,bn)
        if area==SLUGS[-1]:
            outer,*holes=r['parts'][0]
            c=Polygon(outer,holes).centroid
            points.append([c.x,c.y,0])
        else:points.append(np.mean(info['bounds'],axis=0))
    center=np.mean(points,axis=0)
    x,y,z=center
    f=doc['box']
    b=doc['extent']
    xg=b[0]+(x-f[0])*(b[2]-b[0])/(f[2]-f[0])
    yg=b[1]+(y-f[1])*(b[3]-b[1])/(f[3]-f[1])
    if correction=='origin':
        xg=b[0]-f[0]*(b[2]-b[0])/(f[2]-f[0])
        yg=b[1]-f[1]*(b[3]-b[1])/(f[3]-f[1])
    lng,lat=Transformer.from_crs(doc['crs'],4326,always_xy=True).transform(xg,yg)
    convergence=Proj(doc['crs']).get_factors(lng,lat).meridian_convergence
    def radial(bearing,radius,tilt,aim):
        a=math.radians(bearing-convergence)
        eye=[x+radius*math.sin(a),y+radius*math.cos(a),aim+radius*math.tan(math.radians(tilt))]
        return eye,[x,y,aim]
    poses={'plan':([x,y,300.],[x,y,0.])}
    if area in ORBIT:
        for i in range(0,360,30):
            poses['orbit'+str(i)]=radial(i,*ORBIT[area],z)
    if area==SLUGS[-1]:
        for i in (45,225):poses['eye'+str(i)]=radial(i,18,0,1.65)
    for bn in PLAN['subjects'][area]:
        s,=[v for v in doc['street']['cases'] if v['bin']==bn]
        poses['street'+bn]=(s['pose']['eye'],s['pose']['target'])
        if area!=SLUGS[-1]:
            v=s['rejected'][0]
            poses['eye']=v['eye'],v['target']
    if wide:
        ext=read(HERE/'wide.json')
        radius,tilt,angles=ext['wide'][area]
        for i in angles:poses['wide'+str(i)]=radial(i,radius,tilt,z)
        if area in ext['extra_plan']:
            poses['plan126']=poses['plan']
    return poses,center.tolist(),convergence


@lru_cache(None)
def agenda(root,wide=False,correction='subject'):
    standard={}
    for area in SLUGS:
        poses,center,conv=station(root,area,wide,correction)
        extra=['2017-07-01'] if wide and area in ORBIT else []
        for day in DATES[area]+extra:
            for key,(eye,target) in poses.items():
                ortho=key.startswith('plan')
                rows=[]
                for i,(bn,start) in enumerate(PLAN['subjects'][area].items()):
                    if day<start:continue
                    info,_=load(root,area,bn)
                    rows.append(dict(id=info['uid'],bin=bn,code=COLORS[i],path=info['path']))
                standard[area,day,key]=dict(area=area,date=day,key=key,eye=list(eye),
                    target=list(target),up=[0,1,0] if ortho else [0,0,1],hfov=0 if ortho else 55,
                    width=126 if key=='plan126' else WIDTH[area] if ortho else 0,rows=rows)
    return standard


def camera_check(root,q):
    key=q['area'],q['date'],q['key']
    a=agenda(root,True)[key]
    origin=agenda(root,True,'origin')[key]
    standard={r['id']:r['code'] for r in a['rows']}
    if standard!={r['id']:r['code'] for r in q['rows']}:raise ValueError('Wrong subject codes for date')
    if any(q[k]!=a[k] for k in ('up','hfov','width')):raise ValueError('Incorrect optics')
    delta=max(math.dist(q[k],a[k]) for k in ('eye','target'))
    p,rot=basis(q)
    cw=rot*[1,1,-1]
    view=np.eye(4)
    view[:3,:3]=cw.T
    view[:3,-1]=-cw.T@p
    n,f=NEAR,FAR
    if q['hfov']:
        t=1/math.tan(math.radians(q['hfov']/2))
        proj=np.array([[t,0,0,0],[0,t*W/H,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
    else:
        t=2/q['width']
        proj=np.array([[t,0,0,0],[0,t*W/H,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])
    errors={}
    for key,m in [('matrix',view),('projection',proj)]:
        if key in q:errors[key]=float(np.max(np.abs(np.array(q[key]).reshape(4,4).T-m)))
    if 'quaternion' in q:
        errors['quaternion']=float(np.max(np.abs(Rotation.from_quat(q['quaternion']).as_matrix()-cw)))
    return delta,max(errors.values(),default=None),max(math.dist(q[k],origin[k]) for k in ('eye','target'))


def preflight(root,out):
    data={'accepted':False,'public':False,'areas':{},'predicted':{}}
    for area in SLUGS:
        poses,center,conv=station(root,area)
        data['areas'][area]=dict(center=center,grid_north_offset_degrees=conv,subjects={
            bn:load(root,area,bn)[0] for bn in PLAN['subjects'][area]})
    for (area,day,key),q in agenda(root).items():
        if day!=DATES[area][-1]:continue
        objects0,colors,_=objects(root,q)
        ids,z=render(q,objects0)
        stats={}
        for code,bn in colors.items():
            points=z[ids==code]
            n=len(points)
            solo=render(q,[pair for pair in objects0 if pair[0]==code])[0] if len(colors)>1 else ids
            stats[bn]=dict(pixels=n,isolated=int((solo==code).sum()),
                           depth_range_mm=[int(points.min()),int(points.max())] if n else None)
        data['predicted'][area+'-'+key]=dict(eye=q['eye'],target=q['target'],stats=stats)
    print(len(agenda(root)),len(data['predicted']))
    (out/'preflight.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':preflight(*map(Path,sys.argv[1:]))

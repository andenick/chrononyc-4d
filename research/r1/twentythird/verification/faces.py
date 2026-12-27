"""Post-B mechanism check. Rasterize two candidate ray families at exact ground pixel centers."""
from solar_check import Path, read, np, sys, mesh, project, dec, json, pin
from pixels import actual


def box(center):
    from scipy.spatial import ConvexHull
    pts=np.array([center+[x,y,z] for x in [-5,5] for y in [-5,5] for z in [0.,20.]])
    faces=pts[ConvexHull(pts).simplices]
    norm=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    inward=(norm*(faces.mean(axis=1)-pts.mean(axis=0))).sum(axis=1)<0
    faces[inward]=faces[inward,::-1]
    return faces


def cast(faces,sun,center):
    # Ray from planar receiver toward sun. Project triangles, interpolate heights,
    # retaining furthest distance on the ray for each face orientation.
    local=project(faces,sun,(-.18,0,0))
    grid=(local-(center[:2]+[0,12]))*[4,-4]+319.5
    depths=np.zeros((2,640,640))
    for tri,q in zip(faces,grid):
        x0,y0=np.maximum(0,np.ceil(q.min(axis=0)).astype(int))
        x1,y1=np.minimum(640,np.floor(q.max(axis=0)).astype(int)+1)
        if x0>=x1 or y0>=y1:
            continue
        j,i=np.mgrid[y0:y1,x0:x1]
        a,b=q[1]-q[0]
        c,d=q[2]-q[0]
        denominator=a*d-c*b
        if abs(denominator)<1.e-10:
            continue
        x,y=i-q[0,0],j-q[0,1]
        u=(x*d-y*c)/denominator
        v=(a*y-b*x)/denominator
        hit=(u>=-1.e-9)&(v>=-1.e-9)&(u+v<=1+1.e-9)
        z=tri[0,2]*(1-u-v)+tri[1,2]*u+tri[2,2]*v
        dist=(z+.18)/sun[2]
        side=int(np.cross(tri[1]-tri[0],tri[2]-tri[0])@sun>0)
        arr=depths[side,y0:y1,x0:x1]
        np.maximum(arr,dist,out=arr,where=hit)
    return depths


def challenge(full,folder):
    report=read(folder/'report.json')
    out=dict(public=False,accepted=False,source=pin(folder/'report.json'),cases={})
    center=np.array(report['context']['center'])[[0,2,1]]*[1,-1,1]
    items={'arch':mesh(full/'tilesets/pilot_zone_b_eastern_pkwy/meshes/bldg_bk_gap_arch_1892.glb'),
           'box':box(center)}
    for key,views in report['captures'].items():
        sun=np.array(views['plane']['dir'])[[0,2,1]]*[1,-1,1]
        if sun[2]<=0:
            continue
        capture=actual(folder,views)
        r=out['cases'][key]={}
        for kind,faces in items.items():
            back,front=cast(faces,sun,center)
            all_depth=np.maximum(back,front)
            dark=capture[kind].max(axis=2)>=72
            def compare(prediction):
                return dict(count=int(prediction.sum()),half_dark_iou=dec((prediction&dark).sum()/(prediction|dark).sum()))
            r[kind]=dict(all=compare(all_depth>0),back=compare(back>0),legacy=compare(back>.44),
                         double_sided=compare(all_depth>.44),captured_half_dark=int(dark.sum()))
    return out


if __name__=='__main__':
    print(json.dumps(challenge(*map(Path,sys.argv[1:])),indent=2))

"""Check B and A terrain pixel correspondence in recorded desktop captures."""
import colorsys
from PIL import Image
from verify_grid import *


def decode(prefix,kind,digests):
    path=prefix.with_name(prefix.stem+'-'+kind+'.png')
    assert pin(path)==digests[kind]
    return np.asarray(Image.open(path).convert('RGB'),dtype=np.int64)@[65536,256,1]


def inspect(path,cells,base):
    view=read(path)
    assert view['terrain']==len(cells)
    assert view['up']==[0,0,1] and view['hfov']==55 and view['date']=='2024-07-01'
    eye=np.array(view['eye'])
    forward=view['target']-eye
    forward=forward/np.linalg.norm(forward)
    east=np.cross(forward,[0,0,1])
    east/=np.linalg.norm(east)
    up=np.cross(east,forward)
    codes,depth=[decode(path,name,view['sha256']) for name in ('id','depth')]
    assert codes.shape==(480,720)
    row,col=np.where(codes>=10000)
    idx=codes[row,col]-10000
    rays=forward+((col-359.5)[:,None]*east+(239.5-row)[:,None]*up)*np.tan(np.deg2rad(27.5))/360
    x,y,h=(eye+rays*(depth[row,col]/1000)[:,None]).T
    cx,cy,a,b,c,d,_=np.asarray(cells)[idx].T
    u,v=(x-cx+1)/2,(y-cy+1)/2
    expected=np.where(u>=v,a+(b-a)*u+(c-b)*v,a+(d-a)*v+(c-d)*u)
    gap=np.hypot(np.maximum(0,np.abs(x-cx)-1),np.maximum(0,np.abs(y-cy)-1))*1000
    dz=abs(1000*(h+base)-expected)
    def stats(vals):
        return dict(p95=rounded(np.percentile(vals,95)),maximum=rounded(max(vals)),over20mm=int(sum(vals>20)))
    failures=[]
    for j in np.flatnonzero((gap>20)|(dz>20)):
        # Secondary check after an outlying screen-space sample. The same plane
        # can project into an extremely narrow triangle at grazing incidence.
        i=int(idx[j])
        ex,ny,*zz,_=cells[i]
        corners=np.array([[ex+dx,ny+dy,h0/1000-base] for (dx,dy),h0 in
                          zip([(-1,-1),(1,-1),(1,1),(-1,1)],zz,strict=True)])
        delta=corners-eye
        uv=((delta@np.array([east,-up]).T)/(delta@forward)[:,None])*360/np.tan(np.deg2rad(27.5))+[359.5,239.5]
        point=Point(col[j],row[j])
        tri=[Polygon(uv[ids]) for ids in ([0,1,2],[0,2,3])]
        faces=[]
        for vertices in ([0,1,2],[0,2,3]):
            xy=uv[vertices]
            snap=np.rint(xy*256)/256
            def details(poly_xy):
                poly=Polygon(poly_xy)
                matrix=np.vstack((poly_xy.T,np.ones(3)))
                raw=np.linalg.solve(matrix,[col[j],row[j],1])
                z=1/(raw@(1/(delta[vertices]@forward)))
                return dict(distance=rounded(poly.distance(point)),area=rounded(poly.area),
                     inside=poly.covers(point),vertices=poly_xy.tolist(),depth_mm=rounded(1000*z))
            # Diagnostic only. Test original snapped interpolation positions and
            # screen coverage after clipping the left side, independently.
            clipped=[]
            for t,endpoint in enumerate(xy):
                start=xy[t-1]
                if (start[0]>=-.5)!=(endpoint[0]>=-.5):
                    clipped.append(start+(-.5-start[0])*(endpoint-start)/(endpoint[0]-start[0]))
                if endpoint[0]>=-.5:
                    clipped.append(endpoint)
            poly=Polygon(np.rint(np.array(clipped)*16)/16)
            faces.append(dict(original=details(xy),snap_256=details(snap),snap_16=details(np.rint(xy*16)/16),
                              clipped_snap_16=poly.covers(point)))
        failures.append(dict(col=int(col[j]),row=int(row[j]),id=i+10000,
             faces=faces,outside_mm=rounded(gap[j]),plane_mm=rounded(dz[j]),
             forward_depth_mm=int(depth[row[j],col[j]]),
             min_screen_distance_px=rounded(min(t.distance(point) for t in tri)),
             triangle_area_px2=[rounded(t.area) for t in tri]))
    return dict(source=pin(path),failures=failures,visible=len(idx),ids=len(set(idx)),outside_mm=stats(gap),vertical_mm=stats(dz))


def plan(path,cells,omitted):
    view=read(path)
    target=path.with_name(view['key']+'-grid.png')
    img=np.asarray(Image.open(target).convert('RGB'),dtype=int)
    assert img.shape[1]==1344
    eye,aim=[row[:2] for row in (view['eye'],view['target'])]
    line=LineString([eye,aim])
    xy=np.array([eye,aim]+[row[:2] for row in cells+omitted])
    center=(xy.min(0)+xy.max(0))/2
    scale=min(np.array([900,320])/(np.ptp(xy,axis=0)+8))
    heights=np.asarray(cells)[:,2:6]
    palette=dict(edge=[79,97,120],building=[151,99,170],spread=[242,135,112],sparse=[149,92,50])
    counts=Counter()
    errors=[]
    for x,y,*values in cells+omitted:
        if line.distance(Point(x,y))<=2:
            counts['obscured']+=1
            continue
        if len(values)==1:
            key=values[0]
            rgb=palette[key]
        else:
            key='ground'
            fraction=(np.mean(values[:4])-heights.min())/np.ptp(heights)
            rgb=np.rint(np.array(colorsys.hls_to_rgb((205-53*fraction)/360,.37+.40*fraction,.54))*255)
        counts[key]+=1
        i,j=np.floor(([x,y]-center)*[scale,-scale]+[672,194]).astype(int)
        if not (np.abs(img[j-1:j+2,i-1:i+2]-rgb)<=3).all(2).any():
            errors.append([x,y,key])
    return dict(pin=pin(target),counts=dict(counts),errors=errors)


def verify(directory,version,out):
    grid=HERE.parent/'grid'
    geometry='c' if version=='d' else version
    terrain=read(grid/(geometry+'.json'))
    gaps=read(grid/('limitsC.json' if geometry=='c' else 'limits.json')) if version!='a' else {}
    prior=read(EYES.parent/'section/profile.json')
    run=read(directory/'run.json')
    result=dict(approved=False,public=False,design=pin(HERE/'screen_design.json'),app=run['app'],screens={})
    for key in run['captures']:
        path=directory/(key+'.json')
        data=read(path)
        slug=data['area']
        cells=terrain[slug]
        info=inspect(path,cells,prior[data['key']]['base'])
        info['plan']=plan(path,cells,gaps.get(slug,[]))
        result['screens'][key]=info
        print(key,info['visible'],info['outside_mm'],info['vertical_mm'],len(info['plan']['errors']))
    out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    verify(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))

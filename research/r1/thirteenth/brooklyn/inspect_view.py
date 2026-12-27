"""Independent native-pixel replay. Loopback only. Never inject scene transforms."""
from packet import *
from harness import browser
import cv2

def grab(p,out,k,case):
    uri=p.locator('#m-'+k).evaluate('c=>c.toDataURL()')
    image=cv2.imdecode(np.frombuffer(base64.b64decode(uri.split(',')[1]),np.uint8),cv2.IMREAD_COLOR)
    assert image.shape==(800,800,3)
    cv2.imwrite(str(out/(case+'-'+k+'.png')),image)
    return image


def select(p,selector,value):
    s='#m-'+selector
    if p.input_value(s)!=value:p.select_option(s,value)
    p.wait_for_selector('#sections[data-state=ready]')
    p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')


def sample(mask,uv):
    coords=np.floor(uv).astype(int)
    good=np.all((coords>=0)&(coords<800),axis=1)
    x,y=coords[good].T
    return [int(mask[y,x].sum()),len(x)]


def plan(img,bases,g,frame):
    b,k,r=img.astype(int).transpose(2,0,1)
    lime=(k>220)&(b<200)&(r>125)&(r<205)
    dot=(k>190)&(b>215)&(r>111)&(b-r>48)
    out={}
    for key,v in bases.items():
        pts=frame(np.array([v.boundary.interpolate(d).coords[0] for d in np.arange(0,v.length,.03)]))
        out[key]=dict(line=sample(lime,pts),near=sample(cv2.dilate(lime.astype('uint8'),np.ones((5,5),np.uint8)),pts),shift=sample(lime,pts+[800*4/72,0]))
    uv=frame(g[:,:2])
    clear=np.ones(len(g),bool)
    for poly in bases.values():clear&=(shp.distance(shp.points(g[:,:2]),poly.boundary)>.27)
    clear&=(uv[:,1]<745)
    out['points']=dict(all=sample(dot,uv),uncovered=sample(dot,uv[clear]),shift=sample(dot,uv[clear]+[800*4/72,0]))
    return out


def profile(img,t,inv,height,axis,pts):
    up=np.array(axis)
    cloud=pts[:,:2]@up
    fp=np.array(inv.exterior.coords)@up
    zmax=max(height,pts[:,2].max(),t[:,:,2].max())
    zmin=min(0,pts[:,2].min())
    # The final build fits inventory and projected mesh together.
    scope=np.r_[fp,t[:,:,:2].reshape(-1,2)@up]
    k=min(628/np.ptp(scope),560/(zmax-zmin))
    x=lambda v:420+(v-(scope.min()+scope.max())/2)*k
    z=lambda v:690-(v-zmin)*k
    pixels=np.column_stack([x(cloud),z(pts[:,2])])
    tri=np.dstack([x(t[:,:,:2]@up),z(t[:,:,2])])
    poly=union_all([p for a in tri if (p:=Polygon(a)).area>0])
    rows,cols=np.indices((800,800))
    truth=shp.contains_xy(poly,cols+.5,rows+.5)
    b,g,r=img.astype(int).transpose(2,0,1)
    # Distinct evidence by color family. Remove dot and inventory occlusion.
    aqua=(b>185)&(g>175)&(b-r>44)
    orange=(r>190)&(r-b>55)
    stone=(rows>100)&(r>83)&(r<145)&(r-g>14)&(r-b>20)
    visible=(rows>100)&~cv2.dilate((aqua|orange).astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
    def overlap(shift):
        predicted=np.roll(truth,shift,axis=1)
        return float((stone&predicted&visible).sum() / ((stone|predicted)&visible).sum())
    dash=np.column_stack((np.arange(89,772,16),np.repeat(z(height),len(np.arange(89,772,16)))))
    return dict(iou=overlap(0),wrong=overlap(round(4*k)),top=float(t[:,:,2].max()),datum=height,
           samples=sample(aqua,pixels),dash=sample(orange,dash),span=float(np.ptp(fp)),model_span=float(np.ptp(t[:,:,:2]@up)),
           visible_top_px=int(np.min(np.where(stone)[0])),height_px=float(z(t[:,:,2].max())))


def photo(scene,path,yr,center,inv,built):
    a,b,r,t=scene['box']
    item=scene['images'][yr]
    source=path/item['path']
    assert digest(source)==item['sha256']
    im=cv2.imread(str(source))
    iy,ix=np.indices((800,800))
    x=(ix+.5-400)*72/800+center[0]
    y=(400-iy-.5)*72/800+center[1]
    rows=(t-y)*im.shape[0]/(t-b)-.5
    cols=(x-a)*im.shape[1]/(r-a)-.5
    ref=cv2.remap(im,cols.astype('f'),rows.astype('f'),cv2.INTER_LINEAR)
    clean=~shp.contains_xy(inv.boundary.buffer(.50),x,y)
    clean[:,0:4]=False;clean[:,-4:]=False
    def err(dx):return float(np.abs(np.roll(ref,dx,axis=1).astype(int)-built)[clean].mean())
    return [err(i) for i in [0,-4,4]]

def test(root,source,cache,out):
    scene,inv,ends,meshes=load(source)
    src=root/'review/eastern_pkwy/scene.json'
    delivered=read(src)
    data=delivered['sections']
    assert not data['accepted'] and not data['public']
    assert delivered['records']==scene['records'] and delivered['images']==scene['images']
    center=np.array(inv.envelope.centroid.coords[0])
    frame=lambda pts:(pts-center)*[800/72,-800/72]+400
    groups={'ends':ends,'study':group(sections(meshes['study'],.1)),'released':group(sections(meshes['released'],.1))}
    arch=next(t for t in data['cases'] if t['bin']=='3347227')
    flights=arch['flights']
    match=verify(scene,inv,ends,meshes,cache,flights)
    with browser(root,out) as (p,url,q):
        q.update(scene=digest(src),design=digest(HERE/'view-plan.json'),packet=match,plan={},profiles={},photos={})
        p.goto(url+'eastern_pkwy&section=1')
        p.wait_for_selector('#sections[data-state=ready]')
        select(p,'case','3347227')
        assert '72 m' in p.inner_text('#m-scale')
        q['message']=p.inner_text('#m-message')
        def bounds():
            return p.evaluate('''()=>Object.fromEntries(['plan','profile','photo'].map(id=>{
              const el=document.querySelector('#m-'+id),r=el.getBoundingClientRect();
              const u=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
              return [id,[r.left,r.top,r.width,r.height,u?.id]]
            }))''')
        q['rects']=bounds()
        for l,s in flights.items():
            select(p,'flight',l)
            g=unpack(s['ground'],s['base'])
            roof=unpack(s['roof'],s['base'])
            for key,bases in groups.items():
                select(p,'base',key)
                img=grab(p,out,'plan',l+'-'+key)
                q['plan'][l+'-'+key]=plan(img,bases,g,frame)
            for axis,vec in [('east',[1,0]),('north',[0,1])]:
                select(p,'axis',axis)
                img=grab(p,out,'profile',l+'-'+axis)
                q['profiles'][l+'-'+axis]=profile(img,meshes['study'],inv,27.8,vec,roof)
            mb=grab(p,out,'profile',l+'-before')
            def toggle(want):
                el=p.locator('#m-cloud')
                blocker=el.evaluate('''e=>{let r=e.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return [t?.id,r.left,r.top]}''')
                q.setdefault('blockers',[]).append(blocker)
                if blocker[0]=='m-cloud':el.set_checked(want,timeout=3000)
                else:el.press('Space')
                assert el.is_checked()==want
            p.screenshot(path=out/(l+'-ui.png'))
            toggle(False)
            p.wait_for_selector('#sections[data-state=ready]')
            clean=grab(p,out,'plan',l+'-clean')
            assert not plan(clean,ends,g,frame)['points']['all'][0]
            toggle(True)
            p.wait_for_selector('#sections[data-state=ready]')
            assert np.array_equal(mb,grab(p,out,'profile',l+'-after'))
            save(out/'browser.json',q)
        for year in ['1924','1951','1996','2024']:
            select(p,'epoch',year)
            img=grab(p,out,'photo',year)
            q['photos'][year]=photo(scene,source,year,center,inv,img)
        p.screenshot(path=out/'after.png')
        select(p,'case','3029665')
        assert p.is_disabled('#m-base')
        library=uid(scene,'3029665')
        study=library['studies'][-1]
        model=np.concatenate(list(glb(source/study['path'],study['sha256'])))
        # The drum test was added after visually inspecting B. Only the displayed points enter.
        t=model.reshape(-1,3)
        drum=shp.MultiPoint(t[t[:,2]>29.29,:2]).convex_hull
        q['drum']=dict(area=drum.area,position=list(drum.centroid.coords[0]))
        for layer,s in next(t for t in data['cases'] if t['bin']=='3029665')['flights'].items():
            a=unpack(s['roof'],s['base'])
            q['drum'][layer]={}
            for inset in [0,1.5]:
                values=a[inside(drum.buffer(-inset),a),2]
                q['drum'][layer][str(inset)]=dict(n=len(values),median=float(np.median(values)),max=float(values.max()))
            select(p,'flight',layer)
            for axis,vec in [('east',[1,0]),('north',[0,1])]:
                select(p,'axis',axis)
                img=grab(p,out,'profile',layer+'-lib-'+axis)
                q['profiles'][layer+'-lib-'+axis]=profile(img,model,footprint(library),library['height'],vec,unpack(s['roof'],s['base']))
        select(p,'case','3347227')
        assert p.input_value('#m-base')=='study'
        p.set_viewport_size({'width':390,'height':844})
        p.wait_for_timeout(200)
        q['narrow']={}
        for name in ['photo','plan','profile','cloud','axis']:
            el=p.locator('#m-'+name)
            el.evaluate("el=>el.scrollIntoView({block:'center'})")
            p.wait_for_timeout(120)
            q['narrow'][name]=el.evaluate('''el=>{let r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height,document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.id]}''')
            if name in ('photo','plan','profile'):p.screenshot(path=out/('narrow-'+name+'.png'))
        q['frames']={f.name:digest(f) for f in sorted(out.glob('*.png'))}
        save(out/'browser.json',q)
if __name__=='__main__':test(*map(Path,sys.argv[1:]))

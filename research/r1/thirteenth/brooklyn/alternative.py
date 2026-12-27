"""Two diagnostic sections with the published passage width. No geometry write-back."""
from cloud import *
import cv2

def cases(ends):
    west,east=ends.values()
    a,b=[np.array(v.centroid.coords[0]) for v in ends.values()]
    x=(b-a)/np.linalg.norm(b-a)
    y=np.array([-x[1],x[0]])
    center=(a+b)*.5
    d=np.mean([np.linalg.norm(np.diff(np.array(v.exterior.coords),axis=0),axis=1).max() for v in ends.values()])
    span=float(np.ptp(np.vstack([np.array(v.exterior.coords) for v in ends.values()])@x))
    def pair(width):
        return {k:Polygon([center+x*s*i+y*d*j for i,j in [(5.334,-.5),(width/2,-.5),(width/2,.5),(5.334,.5)]])
                for k,s in [('west',-1),('east',1)]}
    return dict(short=pair(span),wide=pair(26.4)),d,span

def analyze(root,out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    scene,inv,ends,meshes=load(root)
    models,d,span=cases(ends)
    models.update(study=group(sections(meshes['study'],.1)),ends=ends)
    q=dict(plan=digest(HERE/'alternative-plan.json'),depth=d,span=span,models={},approved=False)
    def pt(xy):return np.int32((np.array(xy[:2])-[-118.806,-55.941])*[20,-20]+[425,320])
    for layer in ('9306','4920'):
        cloud=np.load(out/(layer+'.npy'))
        z,local=parts(cloud,inv)
        g=local['ground']
        rows=q['models'][layer]={}
        for key,plan in models.items():
            rows[key]={}
            img=np.zeros((640,850,3),np.uint8)+28
            for side,geo in plan.items():
                inset=geo.buffer(-.5)
                rows[key][side]=dict(area=round(geo.area,3),
                                raw=int(inside(geo,g).sum()),core=int(inside(inset,g).sum()),
                                shifted=[int(inside(translate(inset,0,k),g).sum()) for k in [4,-4]])
                cv2.fillPoly(img,[np.array([pt(x) for x in inset.exterior.coords])],(76,50,64))
                cv2.polylines(img,[np.array([pt(x) for x in geo.exterior.coords])],True,(45,255,205),1)
            both=union_all([g.buffer(-.5) for g in plan.values()])
            mask=inside(both,g)
            for row,m in zip(g,mask):
                cv2.circle(img,pt(row),3 if m else 1,(50,65,250) if m else (150,150,150),-1 if row[4]==1 else 1)
            for row in local['low']:cv2.circle(img,pt(row),2,(255,202,35),-1)
            cv2.putText(img,layer+' '+key,(7,25),0,.65,(250,250,250),2)
            cv2.imwrite(str(out/(layer+'-'+key+'.png')),img)
    save(out/'alternative.json',q)

if __name__=='__main__':analyze(*map(Path,sys.argv[1:]))

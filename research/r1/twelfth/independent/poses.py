"""Reproduce unshifted recipes and stencil plans on the private geometry only."""
from pathlib import Path
import sys, json, math
import numpy as np
from pyproj import Geod, Transformer
from shapely import transform
from shapely.geometry import Point, shape
from shapely.ops import unary_union

HERE=Path(__file__).resolve().parent
R1=HERE.parents[1]
sys.path.insert(0,str(R1/'tenth/independent'))
sys.path.insert(0,str(R1/'eleventh/independent'))
from harness import digest,footprint,uid
from geometry import usable
from occlusion import ordinary

def read(path):return json.loads(path.read_bytes())
C=read(HERE/'design.json')['recipes']
geod=Geod(ellps='WGS84')


class Site:
    def __init__(self,root,curbs,slug):
        self.slug=slug
        self.root=root
        path=root/'review'/slug/'scene.json'
        self.d=read(path)
        self.hashes={'scene':digest(path)}
        assert self.hashes['scene']==read(R1/'eleventh/independent/desktop.json')['areas'][slug]['scene']
        self.model=ordinary(root,self.d)
        self.model.tris[:,: ,2]-=.08
        self.bins={r['id']:r.get('bin') or r['id'] for r in self.d['records']}
        self.buildings={r['id']:footprint(r) for r in self.d['records'] if usable(r) and not r.get('point')}
        self.masses=unary_union(list(self.buildings.values()))
        self.center={bn:np.asarray(self.buildings[uid(self.d,bn)['id']].envelope.centroid.coords[0]) for bn in C[slug]}
        self.crs=self.d['crs']
        self.to=Transformer.from_crs(4326,self.crs,always_xy=True)
        self.back=Transformer.from_crs(self.crs,4326,always_xy=True)
        self.off=np.array(self.d['box'][:2])
        self.origin=np.array(self.d['extent'][:2])
        self.k=(np.array(self.d['box'][2:])-self.off)/(np.array(self.d['extent'][2:])-self.origin)
        self.surfaces={}
        for suffix,record in [('', 'outputs'),('-plazas','details')]:
            path=curbs/(slug+suffix+'.geojson')
            self.hashes[path.name]=digest(path)
            assert self.hashes[path.name] in json.dumps(read(R1/'ninth/streets'/(record+'.json'))[slug])
            for f in read(path)['features']:
                if f['geometry']['type']!='Polygon':continue
                k='plaza' if suffix else ('sidewalk' if f['id'].startswith('52n9') else 'roadbed')
                self.surfaces.setdefault(k,[]).append(transform(shape(f['geometry']),self.xy,interleaved=False))
        self.surfaces={k:unary_union(v) for k,v in self.surfaces.items()}

    def xy(self,x,y):
        a,b=self.to.transform(x,y)
        return (np.asarray(a)-self.origin[0])*self.k[0]+self.off[0],(np.asarray(b)-self.origin[1])*self.k[1]+self.off[1]

    def geo(self,p):
        return self.back.transform(*((np.array(p[:2])-self.off)/self.k+self.origin))

    def surface(self,p):
        pt=Point(p[:2])
        hosts=[self.bins[key] for key,poly in self.buildings.items() if poly.covers(pt)]
        if hosts:return 'inside '+','.join(hosts)
        return '+'.join(k for k,v in self.surfaces.items() if v.covers(pt)) or 'unverified'

    def pose(self,bn,p,t,ref,kind,note=''):
        arr=self.model.tris[np.array(self.model.ids)==uid(self.d,bn)['id']]
        z=(arr[:,:,2].max()+arr[:,:,2].min())/2
        return dict(bin=bn,eye=[*np.round(p,5),1.65],target=[*np.round(t,5),1.65],studyZ=round(float(z),4),
                    reference=ref,kind=kind,surface=self.surface(p),note=note)

    def controls(self):
        out=[]
        for bn,(ref,angle,radius) in C[self.slug].items():
            anchors=[(self.center[bn],'Envelope center')]
            if self.slug=='astoria_33_31':
                anchors.append((np.mean(list(self.center.values()),axis=0),'Shared midpoint'))
            for t,label in anchors:
                p=self.xy(*geod.fwd(*self.geo(t),angle,radius)[:2])
                key=ref+' · EYE %03d %d'%(angle,radius)
                out.append(self.pose(bn,p,t,key,'recipe',label))
        return out


def plan(site,out):
    import cv2
    for bn,anchor in site.center.items():
        k=5;h=440
        def pt(p):return tuple(np.int32((np.asarray(p[:2])-anchor)*[k,-k]+h))
        img=np.zeros((2*h,2*h,3),np.uint8)
        img[:]=[40,40,40]
        for layer,color in [('roadbed',(65,58,95)),('plaza',(60,100,120)),('sidewalk',(75,132,56))]:
            if layer not in site.surfaces:continue
            obj=site.surfaces[layer]
            for g in getattr(obj,'geoms',[obj]):
                cv2.fillPoly(img,[np.array([pt(x) for x in ring.coords]) for ring in (g.exterior,*g.interiors)],color)
        for rid,obj in site.buildings.items():
            for g in getattr(obj,'geoms',[obj]):
                color=(90,168,206) if site.bins[rid]==bn else (80,80,80)
                cv2.fillPoly(img,[np.array([pt(x) for x in ring.coords]) for ring in (g.exterior,*g.interiors)],color)
        for n in range(-300,300,10):
            x,y=pt([n,n])
            if 0<x<2*h:
                cv2.line(img,(x,0),(x,h*2),(100,100,100),1)
                cv2.putText(img,str(n),(x,24),0,.4,(220,220,220))
            if 0<y<2*h:
                cv2.line(img,(0,y),(h*2,y),(100,100,100),1)
                cv2.putText(img,str(n),(3,y),0,.4,(220,220,220))
        for q in site.controls():
            if q['bin']==bn:
                cv2.line(img,pt(q['eye']),pt(q['target']),(0,0,255),2)
                cv2.circle(img,pt(q['eye']),5,(255,255,255),-1)
        cv2.imwrite(str(out/(bn+'.png')),img)


if __name__=='__main__':
    root,curbs,out=map(Path,sys.argv[1:])
    assert not out.resolve().is_relative_to(HERE.parents[3])
    out.mkdir(parents=True,exist_ok=True)
    recipes={}
    for slug in C:
        site=Site(root,curbs,slug)
        recipes[slug]=site.controls()
        for b in recipes[slug]:print(b)
        plan(site,out)
    (out/'recipes.json').write_text(json.dumps(recipes,indent=2)+'\n')

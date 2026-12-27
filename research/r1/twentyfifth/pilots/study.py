"""Independent held-site checks on local source rasters and public NOAA packets."""
from pathlib import Path
import csv,hashlib,json,sys,math
from collections import Counter
import numpy as np
from pyproj import Transformer
import shapely as sh
from shapely.affinity import translate
from PIL import Image,ImageDraw
from io import BytesIO
import laspy
HERE=Path(__file__).resolve().parent
R1=HERE.parents[1]
ROOT=R1.parents[1]
read=lambda p:json.loads(p.read_bytes())
pin=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert pin(HERE/'design.json')=='06ba942dfa7cc0233e2d23c06470ee73c6063d22451d3f20b866e8cfdac28be2'
CROSS=R1/'twentyfourth/verification'
BOOK={r['uid']:r for r in csv.DictReader((CROSS/'revised.csv').read_text().splitlines())}
PINS=read(CROSS/'revised.json')['inputs']
AREAS={'BX':'charlotte_st','BK':'eastern_pkwy'}
EXTRA={'BX':['2010282','2117978','2010273'],'BK':['3347227','3029665']}
TRAJ=('1924','1951','1996','2024')
def scalar(x):return round(float(x),3)
def geom(r):return sh.union_all([sh.Polygon(p[0],p[1:]) for p in r['parts']])
def label(k):
    if k.startswith('bldg_bx_b') or k.startswith('bldg_bk_b'):return k.rsplit('_',1)[-1]
    return k.replace('bldg_bx_charlotte_', '').replace('bldg_bk_','')
def current(k):return any(x.split('..')[0]<='2026-12-26'<=x.split('..')[1] for x in BOOK[k]['review'].split('|') if x)

class Study:
    def __init__(self,pack,area):
        self.pack,self.area=pack,area
        slug=AREAS[area]
        f=pack/'review'/slug/'scene.json'
        assert pin(f)==PINS['pack/review/'+slug+'/scene.json']
        s=self.s=read(f)
        self.keys=[u for u,r in BOOK.items() if r['area']==slug and r['route']=='primary' and not r['review']]
        assert len(self.keys)==(6 if area=='BX' else 3)
        self.rows={r['id']:r for r in s['records']}
        self.p={k:geom(v) for k,v in self.rows.items()}
        self.shapes={label(k):v for k,v in self.p.items() if k in self.keys or label(k) in EXTRA[area]}
        self.active={u:v for u,v in self.p.items() if current(u)}
        self.origin=np.array(s['box'][:2])
        self.span=np.array(s['box'][2:])-self.origin
        self.web=np.array(s['extent'][:2])
        self.ratio=self.span/(np.array(s['extent'][2:])-self.web)
        self.park={}
        if area=='BK':
            parks=read(R1/'pilots/input/nyc.json')['6rrm-vxj9']['rows']
            for record in parks:
                key=record['number']
                if key in ('70','289'):
                    self.park[key]=sh.Point(self.map(*record['shape']['coordinates'],4326))
            self.shapes['parks70']=self.park['70'].buffer(6)
            self.shapes['parks289']=self.park['289'].buffer(6)
        self.roi=sh.union_all(list(self.shapes.values())).buffer(9)
        self.roi=sh.union_all([self.roi,translate(self.roi,20)])
    def map(self,x,y,crs):
        a,b=Transformer.from_crs(crs,3857,always_xy=True).transform(x,y)
        return (np.stack((a,b),axis=-1)-self.web)*self.ratio+self.origin
    def utm(self):
        def tf(x,y):
            v=(np.stack((x,y),axis=-1)-self.origin)/self.ratio+self.web
            return Transformer.from_crs(3857,6347,always_xy=True).transform(v[:,0],v[:,1])
        return sh.transform(self.roi,tf,interleaved=False)
    def spatial(self):
        rows={}
        for k in self.keys:
            f=self.p[k]
            dist=sorted((f.distance(g),u) for u,g in self.active.items())
            overlap={u:scalar(f.intersection(v).area) for u,v in self.p.items() if u!=k and f.intersection(v).area>.1}
            modern=sh.union_all([self.p[u] for u in overlap if u in self.active])
            rows[k]=dict(area=scalar(f.area),xy=[scalar(x) for x in f.centroid.coords[0]],other_intersections=overlap,
                active_union=scalar(f.intersection(modern).area),nearest=[(u,scalar(d)) for d,u in dist[:3]],
                gaps=[y for y in TRAJ if k in self.s['masks'].get(y,{}).get('affected',[])],
                parks={u:scalar(f.centroid.distance(v)) for u,v in self.park.items()})
        return rows
    def charts(self,dest):
        for year in TRAJ:
            r=self.s['images'][year]
            assert pin(self.pack/r['path'])==r['sha256']
        for k in self.keys+[u for u in self.p if label(u)=='2010282']:
            f=self.p[k]
            n=max(52 if self.area=='BX' else 85,max(np.ptp(np.array(f.bounds).reshape(2,2),0))*1.65)
            mid=np.array(f.centroid.coords[0])
            result=Image.new('RGB',(4*320,2*320))
            for i,y in enumerate(TRAJ):
                r=self.s['images'][y]
                src=Image.open(self.pack/r['path']).convert('RGB')
                xy=(mid-self.origin)/self.span*np.array(src.size)
                l,t=xy[0],src.height-xy[1]
                a,b=np.array(src.size)*n/self.span/2
                crop=src.transform((320,320),Image.Transform.EXTENT,(l-a,t-b,l+a,t+b),resample=Image.Resampling.BILINEAR)
                result.paste(crop,(i*320,0))
                draw=ImageDraw.Draw(crop)
                def screen(v):return tuple((v-mid)*np.array([320/n,-320/n])+160)
                for u,v in list(self.active.items())+[(k,f)]:
                    if v.distance(f)>n:continue
                    for g in sh.get_parts(v):
                        draw.line([screen(q) for q in g.exterior.coords],fill='#ff9730' if u==k else '#5deaff',width=2 if u==k else 1)
                if 'mckim' in k:
                    for u,g in self.shapes.items():
                        if u.startswith('base'):draw.line([screen(q) for q in g.exterior.coords],fill='#ff00ff',width=2)
                for p in self.park.values():
                    x,z=screen(p.coords[0]);draw.ellipse((x-4,z-4,x+4,z+4),outline='#ff00ff',width=2)
                result.paste(crop,(i*320,320))
            result.save(dest/(label(k)+'.jpg'),quality=94)

def sources(scratch):
    src={}
    for file,folder in [('ninth/height','r1i-height'),('tenth/pilots','r1j-pilots'),('seventeenth/pilots','r1q-pilots'),('twentythird/brooklyn','r1w-bk')]:
        for row in read(R1/file/'receipts.json'):
            key=row['key']
            if not key.startswith(('EPT','H9306','H4920','L9306_','L4920_')):continue
            p=scratch/folder/key
            if not p.is_file():continue
            assert pin(p)==row.get('local_sha256',row['sha256']),key
            src[key]=p
    return src

def plan(area,src,dataset):
    roi=area.utm()
    hdr=read(src['EPT'+dataset]); b=hdr['bounds']
    assert int(hdr['srs']['horizontal'])==6347
    todo=['0-0-0-0']
    for idx in todo:
        key='H'+dataset+('_'+idx if idx!='0-0-0-0' else '')
        if key not in src:
            yield key,-1
            continue
        for block,n in read(src[key]).items():
            z,i,j,h=map(int,block.split('-'))
            r=(b[3]-b[0])/2**z
            x,y,a=b[0]+i*r,b[1]+j*r,b[2]+h*r
            if a>115 or a+r<=-3 or not roi.intersects(sh.box(x,y,x+r,y+r)):continue
            if n==-1:todo.append(block)
            elif n>0:yield 'L'+dataset+'_'+block,n

def summarize(g,points):
    interior=g.buffer(-.5)
    if interior.is_empty:interior=g
    x,y,z,c,r=points.T
    mask=sh.contains_xy(interior,x,y)
    first=mask&(r==1)
    base=sh.contains_xy(g.buffer(8).difference(g),x,y)&(c==2)
    cells=lambda i:len(np.unique(np.floor(points[i,:2]),axis=0))
    unit,ring=cells(first),cells(base)
    stats=dict(first_cells=unit,ground_cells=ring,first_classes=dict(Counter(map(int,c[first]))))
    if min(unit,ring)>=10:
        stats['first_over_4m']=int(np.sum(z[first]-np.median(z[base])>4))
        stats['ground_p90_p10']=scalar(np.ptp(np.percentile(z[base],[10,90])))
        stats['first_p50_p95_relative']=list(map(scalar,np.percentile(z[first],[50,95])-np.median(z[base])))
    return stats

def compare(a,src,flight):
    chunks=[]
    packets={}
    for key,n in plan(a,src,flight):
        if key not in src:
            packets[key]=None
            continue
        d=laspy.read(BytesIO(src[key].read_bytes()))
        assert len(d.points)==n
        packets[key]=pin(src[key])
        valid=(np.asarray(d.withheld)==0)&(np.asarray(d.z)>=-3)&(np.asarray(d.z)<=115)
        xy=a.map(np.asarray(d.x)[valid],np.asarray(d.y)[valid],6347)
        keep=sh.contains_xy(a.roi,xy[:,0],xy[:,1])
        chunks.append(np.column_stack((xy,np.asarray(d.z)[valid],np.asarray(d.classification)[valid],np.asarray(d.return_number)[valid]))[keep])
    points=np.vstack(chunks)
    roi=a.roi
    stats={}
    for key,g in a.shapes.items():
        b={}
        for dist in [0,20]:
            f=translate(g,dist)
            a.roi=f.buffer(8)
            b[dist]=summarize(f,points)
            b[dist]['missing']=[u for u,n in plan(a,src,flight) if u not in src]
        stats[key]=b
    a.roi=roi
    return dict(packets=packets,observations=stats)

def bases(f):
    sys.path.insert(0,str(ROOT/'scripts'))
    from r1_pilots_bounds import arrays
    edges=[]
    for vertices,tri,color in arrays(f.read_bytes()):
        assert np.all(color[:,3]==0)
        x,z,y=vertices.T
        xy=np.stack((x,-y),axis=1)
        for t in tri:
            corners=t[z[t]==0]
            if len(corners)==2:edges.append(sh.LineString(xy[corners]))
    parts=sorted(sh.polygonize(edges).geoms,key=lambda g:g.centroid.x)
    assert len(parts)==6
    return {f'base{i+1}':g for i,g in enumerate(parts)}

def main(pack,scratch,dest):
    src=sources(scratch)
    for row in read(HERE/'receipts.json')+read(HERE/'earlier.json'):
        key=row['key']
        assert pin(dest/key)==row['sha256']
        src[key]=dest/key
    municipal=ROOT/'data/processed/tier_green_pd_cc/charlotte_st_buildings.geojson'
    output={'design':pin(HERE/'design.json'),'municipal_bx':pin(municipal)}
    for area in AREAS:
        a=Study(pack,area)

        record=output[area]=dict(geometries=a.spatial(),scene=PINS['pack/review/'+AREAS[area]+'/scene.json'],images=a.s['images'])
        if area=='BX':
            for row in read(municipal)['features']:
                key=str(row['properties']['bin'])
                if key in ['2010268','2010273','2088010','2088012']:
                    a.shapes[key]=sh.transform(sh.geometry.shape(row['geometry']),lambda v:a.map(v[:,0],v[:,1],4326))
            ref=a.shapes['2010282']
            record['centroid_distance_live_1565']={k:scalar(g.centroid.distance(ref.centroid)) for k,g in a.shapes.items() if k.startswith('1565')}
            record['bristow_school_clearance']=scalar(a.shapes['2010273'].distance(a.shapes['2117970']))
            assert min(record['centroid_distance_live_1565'].values())>100
        else:
            f=ROOT/'viewer/public/tilesets/pilot_zone_b_eastern_pkwy/meshes/bldg_bk_gap_mckim_columns_1901.glb'
            cols=bases(f)
            a.shapes.update(cols)
            record['columns']=dict(glb=pin(f),intervals={k:list(map(scalar,g.bounds)) for k,g in cols.items()})
            a.shapes['fountain6']=a.shapes['gap_bailey_fountain_1932'].centroid.buffer(6)
            record['parks70_to_proxy_edge']=scalar(a.shapes['gap_bailey_fountain_1932'].distance(a.park['70']))
            assert record['parks70_to_proxy_edge']>0
        a.roi=sh.union_all(list(a.shapes.values())).buffer(9)
        a.roi=sh.union_all([a.roi,translate(a.roi,20)])
        a.charts(dest)
        for flight in ('9306','4920'):
            record[flight]=compare(a,src,flight)
    print(json.dumps(output,indent=2,allow_nan=False))
if __name__=='__main__':main(*(Path(s) for s in sys.argv[1:]))

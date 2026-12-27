"""Replay from private scratch parent. No layer fitting or accepted solar controls."""
from pathlib import Path
import json,sys,hashlib
from math import atan2,degrees,radians,sin,cos,tan,asin,hypot
from PIL import Image,ImageDraw
from pyproj import Transformer,Proj
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
root=Path(__file__).resolve().parent
cache=Path(sys.argv[1])
pack=cache/'r1v/d/replay'
areas={'BX':'charlotte_st','MN':'union_square','QN':'astoria_33_31'}
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for receipt in read(root/'receipts.json'):
    if receipt.get('sha256'):
        assert sha(cache/receipt['file'])==receipt['sha256'],receipt['file']
rows=read(cache/'r1w-areas/NOW')
jobs={}
for r in rows:
    if r.get('existing_height'):
        tag=(r['bin'],r['existing_height'],r['existing_stories'])
        if tag not in jobs or r.get('filing_date','Z')<jobs[tag].get('filing_date','Z'):
            jobs[tag]=r
picks=read(root/'picks.json')
samples=read(root/'windows.json')
result={'modern_only_jobs':[jobs[t] for t in sorted(jobs)],'eligible':False,'sites':{}}
# Match the picked roof against alternate modern inventory IDs, never accept by proximity.
test={'BX1':'2009865','BX2':'2009865','MN1':'1016065','MN2':'1016063','MN3':'1016074','MN4':'1016074',
      'QN1':'4009803','QN2':'4009860','QN3':'4008898'}
round2=lambda *v:[round(x,2)for x in v]
for area,slug in areas.items():
    scene=pack/'review'/slug/'scene.json'
    s=read(scene)
    assert not s['registration_accepted'] and not s['public']
    left,bottom,right,top=s['box']
    west,south,east,north=s['extent']
    epsg=int(s['crs'])
    assert epsg in (3857,32618)
    e0=west-left*(east-west)/(right-left)
    n0=south-bottom*(north-south)/(top-bottom)
    lon,lat=Transformer.from_crs(epsg,4326,always_xy=True).transform(e0,n0)
    assert -74.1<lon<-73.8 and 40.6<lat<40.9
    convergence=Proj('epsg:'+str(epsg)).get_factors(lon,lat).meridian_convergence
    phi=radians(lat)
    imgs={}
    for y in ('1924','1951','2024'):
        path=pack/s['images'][y]['path']
        assert sha(path)==s['images'][y]['sha256']
        imgs[y]=Image.open(path).convert('RGB')
    w,h=imgs['1924'].size
    sx,sy=(right-left)/w,(top-bottom)/h
    site=result['sites'][area]=dict(scene=sha(scene),images={y:s['images'][y]['sha256'] for y in imgs},
                                   m_per_px=[sx,sy],latitude=lat,epsg=epsg,convergence_deg=convergence,picks=[])
    xy=lambda p:(left+p[0]*sx,top-p[1]*sy)
    polys=[(unary_union([Polygon(part[0],part[1:])for part in r['parts']]),r)
           for r in s['records'] if r.get('parts') and r.get('bin')]
    for i,subject,p,q in picks:
        if i[:2]!=area: continue
        point=Point(xy(p))
        candidates=sorted(polys,key=lambda tup:tup[0].distance(point))[:3]
        case=dict(id=i,origin_m=round2(*xy(p)),nearest_bins_m=[[r['bin'],round(poly.distance(point),2)] for poly,r in candidates])
        site['picks'].append(case)
        if not q:continue
        x,y=sx*(q[0]-p[0]),sy*(p[1]-q[1])
        length=hypot(x,y)
        case.update(delta_en_m=round2(x,y),length_m=round(length,2),bearing_deg=round(degrees(atan2(x,y)),2),
                    length_range=round2(hypot(x-6*sx,y-6*sy),hypot(x+6*sx,y+6*sy)),
                    bearing_range=round2(degrees(atan2(x-6*sx,y+6*sy)),degrees(atan2(x+6*sx,y-6*sy))))
        if i not in test: continue
        poly,r=next(t for t in polys if t[1]['bin']==test[i])
        height=r['height']
        case.update(proxy=r['bin'],start=r.get('built',r.get('start')),height_m=height,
                    ref_noon_m=round(height*tan(radians(41-23.3)),2))
        # Infer declination from a hypothetical vector from vertical foot to tip,
        # after turning grid to geographic north. Bound numerator and denominator independently.
        c=radians(convergence)
        N=y*cos(c)-x*sin(c)
        dN=6*(sy*abs(cos(c))+sx*abs(sin(c)))
        den=height*sin(phi)-N*cos(phi)
        lo,hi=den-dN*cos(phi),den+dN*cos(phi)
        near,far=hypot(height,x-6*sx,y-6*sy),hypot(height,x+6*sx,y+6*sy)
        angle=lambda v:degrees(asin(max(-1,min(1,v))))
        decl=angle(den/hypot(height,x,y))
        bounds=[angle(a/b)for a in (lo,hi) for b in (near,far)]
        # Conservative cap from the seasonal upper bound on the northward axis projection.
        # If the minimum possible numerator exceeds sin(24 deg) * the largest norm, reject.
        low,high=0.0,300.0
        for _ in range(50):
            z=(low+high)/2
            if z*sin(phi)-(N+dN)*cos(phi)>sin(radians(24))*hypot(z,x+6*sx,y+6*sy):
                high=z
            else:
                low=z
        case.update(max_conditional_height_m=round(high,3))
        case.update(conditional_declination_deg=round(decl,2),
                    conditional_bounds_deg=round2(min(bounds),max(bounds)),
                    inconsistent_at_24deg=min(bounds)>24 or max(bounds)<-24)
    if len(sys.argv)>2:
        for idx,(x,y,r,b) in enumerate(samples[area]):
            dst=Image.new('RGB',((r-x)*3,b-y))
            for j,v in enumerate(imgs.values()):
                canvas=v.resize((w,h))
                if not j:
                    draw=ImageDraw.Draw(canvas)
                    for i,subject,p,q in picks:
                        if i[:2]!=area:continue
                        if q:draw.line((tuple(p),tuple(q)),fill=(242,131,77),width=1)
                        draw.text((p[0]-18,p[1]+4),i,fill=(250,230,40))
                dst.paste(canvas.crop((x,y,r,b)),((r-x)*j,0))
            dst.save(Path(sys.argv[2])/(area.lower()+'_'+str(idx)+'.jpg'),quality=95)
assert result['sites']['MN']['picks'][0]['inconsistent_at_24deg']
print(json.dumps(result,indent=2))

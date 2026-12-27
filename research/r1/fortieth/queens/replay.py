"""Offline. Run from the repo with the scene path, JPEG folder and optionally QA and raw cache folders."""
import csv,io,hashlib,json,math,sys
from pathlib import Path
from shapely.geometry import Polygon,box
from shapely.affinity import translate
D=Path(__file__).resolve().parent
R=D.parents[1]
scene,cache=map(Path,sys.argv[1:3])
info=json.loads((D/'receipts.json').read_bytes())
def check(path,h):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==h,path
def rows(path):
    return list(csv.DictReader(path.read_text().splitlines()))
check(D/'design.json',info['design'])
check(scene,info['scene'])
if len(sys.argv)>3:
    for k,v in info['frames'].items():
        check(Path(sys.argv[3])/k,v)
if len(sys.argv)>4:
    for k,v in info['sources'].items():
        if v['sha256']:check(Path(sys.argv[4])/k,v['sha256'])
def output(name,headers,values):
    dest=D/(name+'.csv')
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(headers.split());w.writerows(values)
    if not dest.exists():dest.write_text(stream.getvalue())
    assert dest.read_text()==stream.getvalue()
notes=[
('QN/E06/T07','Trow in 1898 places a Fourth Avenue listing near Broadway in Long Island City','district','Nearby street control with no distance along Fourth','Near does not give the side or a shared corner','Seek a block face roll for both sides of Fourth',{'p0n66':'Trow 1898 Queens business p51 n66 Gardeners left K entries 4th av n Bway','abbr16':'Trow 1898 Queens n16 abbreviations Bway and n near'}),
('QN/E06/T11','A grocery listing in the 1898 Queens directory places Fourth at Washington Avenue in Long Island City','district','Advertising context on a different cross street','No quadrant or proof of activity','Seek dated business records with a street number',{'p0n69':'Trow 1898 Queens business p54 n69 Grocers right J entries 4th av c Washn av','abbr16':'Trow 1898 Queens n16 abbreviations c corner and Washn Washington'}),
('QN/E06/T07','The 1904 Trow business volume also prints Fourth Avenue at Washington in Long Island City','district','Cross street control from a later edition of the same series','Retain Washington separately from the Jamaica Avenue intersection','Compare the source street survey for both crossings',{'p1n256':'Trow printed 1904 volume VI Queens business p112 n256 right column F entries after 15th c 5th av College Pt','title':'Trow n6 title page 1904 volume VI with 1904 copyright despite 1898 catalog date'})]
review=[];scope=[];trace=[]
for k,o,s,reason,lim,n,refs in notes:
    review.append([k,o,'R1AN_QUEENS.md',lim,n,'open'])
    scope.append([k,o,s,reason])
    for m,l in refs.items():
        a=info['sources'][m];h=a['sha256']
        check(cache/(h+'.jpg'),h)
        trace.append([k,o,a['url'],l,h])
output('review','id observation report limit next_check status',review)
output('scope','id observation scope reason',scope)
output('trace','id observation url locator sha256',trace)
# Rebuild the independent shape computation in a signed orthonormal basis.
plan=json.loads((R/'thirteenth/atlas/plan.json').read_bytes())
seg=next(x['line'] for x in plan['segments'] if x['id']=='24511')
south=complex(*seg[1]);south/=abs(south)
def project(x,y):
    uv=complex(x,y)/(south*1j)
    return uv.real,-uv.imag
near=R/'thirtieth/queens'
marks=rows(near/'marks.csv')[:5]
band=Polygon([(float(m[a]),int(m['station'])) for a,seq in [('west',marks),('east',marks[::-1])] for m in seq])
obs={r['id']:float(r['toward34']) for r in rows(R/'thirtysecond/queens/checks.csv') if r['year']=='1924'}
# Hold out the central and Broadway junctions. Use only the median of five other prior offsets.
pool=sorted(v for k,v in obs.items() if k not in ('QN00','QN10'))
assert len(pool)==5
shift=pool[2]
print('median displacement',shift,'residuals QN00 / QN10',obs['QN00']-shift,obs['QN10']-shift)
results=[]
for b in ['4008898','4008899','4008438']:
    record=next(r for r in json.loads(scene.read_bytes())['records'] if r.get('bin')==b and r['kind']=='building')
    poly=Polygon([project(*p) for p in record['parts'][0][0]])
    c=poly.centroid
    print(b,'centroid offset interval',c.x-15,c.x-band.intersection(box(-40,c.y,40,c.y+1e-6)).bounds[0])
    for e in [-shift,-2,0,2,shift]:
        z=translate(band,xoff=e)
        a=round(z.intersection(poly).area,3); hit=z.contains(c)
        if abs(e)<=2:
            old=next(v for v in rows(near/'challenge.csv') if v['bin']==b and float(v['shift'])==e)
            assert float(old['in_band'])==a and str(hit)==old['centroid_inside']
        results.append([b,round(c.x,3),round(c.y,3),e,a,hit])
output('test','bin center_toward34_m center_towardBroadway_m shift_toward34_m overlap_m2 center_inside',results)
print('18 checks against previous geometry,',len(results),'scenarios')

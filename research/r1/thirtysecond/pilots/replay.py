"""Offline cross-check of saved controls. No fitting."""
import json, hashlib, sys, math, itertools
from pathlib import Path
D=Path(__file__).resolve().parent
S=Path(sys.argv[1]).resolve()
def read(p):return json.loads(p.read_text())
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert pin(D/'design.json')=='19dbcc9cf30206713ee7e4c913c85e4722abc0e747bc807f8e36d3ad4d23ecd5'
design=read(D/'design.json')
q=Path(design['source_root'])
for file,sha in design['qa'].items():assert pin(q/file)==sha
n={}
for k,subkey,prefix in [('areas-c','items',('charlotte_st','eastern_pkwy')),('field-d','frames',('1280-BK','1280-BX','320-BK','320-BX','390-BK','390-BX'))]:
    frames=read(q/k/'report.json')
    assert not frames['errors']
    n[k]=0
    for name,v in frames[subkey].items():
        if not name.startswith(prefix):continue
        f=name if name.endswith('.jpg') else name+'.jpg'
        assert pin(q/k/f)==v['sha256']
        if k=='areas-c':
            assert v['state']['displayedYear']==f.split('-')[1]
            assert (v['state']['selection']=='visible')==(f.startswith('charlotte_st') and f.endswith('2026.jpg'))
        n[k]+=1
sources=read(D/'receipts.json')
for r in sources:
    if r['sha256'] and not r.get('memory'):
        assert pin(S/r.get('path',r['id']))==r['sha256']
assert '1610' in (S.parent/'r1c-bx/T108').read_text().splitlines()[106860]
a=read(D.parent.parent/'thirtyfirst/pilots/results.json')
def ratio(x):
    a,b,c,d=x
    return (c-a)*(d-b)/((d-a)*(c-b))
def challenge(x,y,w,h,e):
    def radial(X,Y,k):
        dx,dy=X-w/2,Y-h/2
        return X+dx*k*4*(dx*dx+dy*dy)/(w*w+h*h)
    dy=[round(y[i]-y[0]-(x[i]-x[0])*(y[3]-y[0])/(x[3]-x[0]),2) for i in [1,2]]
    tests=[ratio([radial(x[i]+offset[i],y[i],k) for i in range(4)])
        for offset in itertools.product((-e,e),repeat=4) for k in (-.05,0,.05)]
    return dict(x=x,y=y,middle_y_errors=dy,radial_range=[round(min(tests),5),round(max(tests),5)],
                includes_proxy=min(tests)<=a['model']<=max(tests))
checks={}
for key,y,w,h,e in [('1896_cap',[848,791,704,508],3313,2089,6),('1896_pedestal',[1155,1128,1099,1036],3313,2089,12),
        ('1912_cap',[799,814,834,875],1939,2885,6),('1912_base',[963,1011,1069,1202],1939,2885,12)]:
    checks[key]=challenge(a['photo'][key]['centers'],y,w,h,e)
f=S.parent/'r1x/viewer/pack/review/charlotte_st/scene.json'
assert pin(f)=='b58bc53d1ff5f33e3828b396b47b085d756f335bb608b1b075fefefcf5ec0945'
r=next(r for r in read(f)['records'] if r['id']=='bldg_bx_b2966_2010278')
poly=r['parts'][0][0]
area=abs(sum(x*q-u*y for (x,y),(u,q) in zip(poly,poly[1:]))/2)
upper={}
for name,feet in [('Charlotte',[54,107+3/12,54+3/12,111+9/12]),('Wilkins',[43,47+8/12,50,107+3/12,70+2/12])]:
    p=sum(feet)*.3048
    upper[name]=dict(calls_ft=feet,max_area_given_perimeter_m2=round(p*p/(4*math.pi),3),
                     conditional_shortfall_m2=round(area-p*p/(4*math.pi),3))
# Orthogonal Charlotte calls only, assuming three straight sides and one
# curve whose length is no longer than the printed fourth side plus 1 ft.
# Ellipse property contains all possible fourth-side points.
chord=math.hypot(54,111.75-107.25)
max_arc=55.25
minor_radius=.5*math.sqrt(max_arc**2-chord**2)
upper['Charlotte']['conditional_bound_m2']=round((54*111.75+math.pi*minor_radius*max_arc/2)*.3048**2,3)
print(json.dumps(dict(public=False,accepted=False,hash_checks=n,receipts=len(sources),proxy=a['model'],tests=checks,
                       BX=dict(bbl=r['bbl'],start=r['start'],area_m2=round(area,3),tracts=upper)),indent=2))

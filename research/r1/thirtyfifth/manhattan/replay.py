"""R1AI Union Square. Verify private response bytes and recompute open observations offline."""
from pathlib import Path
from math import sin, cos, radians
from hashlib import sha256
from itertools import product
import json, csv, io, gzip, argparse

p=argparse.ArgumentParser()
p.add_argument('--scratch',type=Path,default=Path('/workspace/scratch'))
p.add_argument('--qa',type=Path,default=Path('/workspace/ChronoNYC-R1AH/QA'))
p.add_argument('--write',action='store_true')
args=p.parse_args()
here=Path(__file__).resolve().parent
scratch=args.scratch
d=scratch/'ai-mn'
q=args.qa
def digest(b):
    return sha256(b).hexdigest()
def output(name,data):
    b=data.encode()
    if args.write:
        (here/name).write_bytes(b)
    else:
        assert (here/name).read_bytes()==b,name
def save(name,data):
    output(name+'.json',json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def table(name,head,rows):
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows([head.split(),*rows])
    output(name+'.csv',f.getvalue())

design=json.loads((here/'design.json').read_text())
for path,h in design['hashes'].items():
    assert digest((q/path).read_bytes())==h
frames={}
for mode,k,names in [('areas','items',['1924-1924','1924-2026','1951-2026','1996-2026','2024-2026']),('routes-b','frames',['orbit'])]:
    items=json.loads((q/mode/'report.json').read_text())[k]
    for name in names:
        fn='union_square-'+name+'.jpg'
        frames[fn]=digest((q/mode/fn).read_bytes())
        assert frames[fn]==items[fn if k=='items' else fn[:-4]]['sha256']
receipts={}
def verify(k,path,meta):
    r=json.loads(meta.read_text())
    if r['sha256']:
        assert digest(gzip.decompress(path.read_bytes()))==r['sha256'],k
    receipts[k]=r
for meta in sorted(d.glob('*.json')):
    verify(meta.stem,meta.with_suffix(''),meta)
for k,folder,n in [('jen','af','jenk2.txt'),('brid','af','brid.txt'),('tam','ac','tamm'),('wpa','ac','wpa')]:
    stem=scratch/f'r1{folder}-manhattan'/n
    verify(k,Path(str(stem)+'.gz'),Path(str(stem)+('.log' if folder=='af' else '.gz.log')))
save('receipts',receipts)

def v(angle,length):
    a=radians(angle)
    return complex(sin(a),cos(a))*length*20.1168
def walk(errors):
    pt=0j
    twice=0
    for i,(az,l) in enumerate([(-70.5,26.57),(12,9.31),(112,25.13),(181.5,8.42)]):
        prev=pt
        pt+=v(az+errors[2*i]*.25,l+errors[2*i+1]*.005)
        twice+=(prev.conjugate()*pt).imag
    return pt,abs(twice)/2
pt,area=walk([0]*8)
stress=[abs(walk(e)[0]) for e in product((-1,1),repeat=8)]
opposite=v(-69.5,18.63)+v(-68.75,6.40)+v(112,25.13)
inventory=here.parents[2]/'expansion/union_square.json'
records=json.loads(inventory.read_bytes())['features']
sample,=[r for r in records if str(r.get('bbl','')).startswith('100816')]
parks=[r for r in records if r['kind']=='park' and r['name']=='Union Square Park']
assert sample['id']=='5zhs-2jue-504043-0' and len(parks)==2
gap=min(x for r in parks for x,y in r['geom'][0])-max(x for x,y in sample['geom'][0])
assert gap>0
facts={'modern_easting_gap_m':gap,'misclosure_m':abs(pt),'east_m':pt.real,'north_m':pt.imag,'stated_m2':(22+9/160)*4046.8564224,
       'return_direct_m2':area,'stress_min_m':min(stress),'stress_max_m':max(stress),'opposite_m':abs(opposite)}
assert abs(pt)>1 and abs(opposite)>1
previous=list(csv.DictReader((q/'registry/observations.csv').open()))
new=[]
trace=[]
legacy=[]
def source(k,loc):
    r=receipts[k]
    assert r['sha256']
    return r['url'],loc,r['sha256']
def old(prefix,k,loc):
    r,=[row for row in previous if row['id'].startswith('MN/') and row['observation'].startswith(prefix)]
    legacy.append((r['id'],r['observation'],*source(k,loc)))
def add(cell,note,limit,check,k,loc):
    idx='MN/E'+cell[:2]+'/T'+cell[2:]
    new.append((idx,note,'R1AI_MANHATTAN.md',limit,check,'open'))
    trace.append((idx,note,*source(k,loc)))

old('Jenkins places a 1762','jen','Jenkins 1911 pp221–222, lines 8678–8686')
old('Spingler transfer','jen','Jenkins 1911 p222, lines 8683–8688')
old('Jenkins reports Washington','jen','Jenkins 1911 p224, lines 8767–8771')
old('Tulip tree reference','jen','Jenkins 1911 pp179–180, lines 7307–7322')
old('North morning flower','jen','Jenkins 1911 p226, lines 8827–8828')
old('1811 explanation bounds','brid','1811 explanation p36, lines 1093–1105')
old('Tammany history p102','tam','1936 history p102, lines 5571–5576')
old('Tammany lobby stairs','tam','1936 history p102, lines 5578–5584')
old('Occupation predates','tam','1936 history p104, lines 5642–5644')
old('1939 Guide p202','guide249','NYC Guide 1939 p202, Union Square Park, lines 1–3 of paragraph')
old('Guide attributes grade','guide249','NYC Guide 1939 p202, Union Square Park, lines 2–4 of paragraph')
old('1939 plan shows Washington','guide240','NYC Guide 1939 Middle East Side map, lower left, 6 and 9')
old('1939 plan shows Washington','wpa','NYC Guide 1939 p192, map key lines 10678–10695')
add('0212','A copy of a survey dated 1760 names John Smith on the 22-acre parcel before the cited 1762 transaction','Later copying may mix dates','Collate the original survey and annotation hands','v6p80','Stokes VI p80, Brevoort Farm, Maerschalck copy dated December 1844')
add('0203','The cited 1762 Brevoort transfer to Smith survives here as a recital in a later deed','Stokes reports no recorded original found','Check the cited New York Liber Deeds L p20','leaf244','Stokes VI p141 Spingler Farm, first grant and closing recital')
add('0207','A 1773 deed gives two bearings against the Smith boundary where the 1788 description gives one','Different survey bases possible','Check the underlying Bancker survey','leaf168','Stokes VI p81 Burling Farm, XLI p468, lines following John Smith deceased')
add('0211','A November 1783 notice directed mounted citizens to the Bull’s Head on the Bowery','Does not establish a reception on the future statue site','Locate an eyewitness account naming the meeting point','ce5','1883 centennial history p5, notice of November 24 and narrative immediately below')
add('0303',f'The printed 1788 Spingler bounds miss closure by {abs(pt):.2f} m','Unadjusted local traverse only','Collate original deed and survey bearings','leaf244','Stokes VI p141, Liber Deeds L p20, four numbered lengths in deed description')
add('0304','The 1788 conveyance lists a dwelling house and barns','No building count for the barns or surveyed outline','Locate an improvement inventory','leaf244','Stokes VI p141, Spingler conveyance beginning Certain Lots')
add('0306','The farm description begins on the west side of the highway adjoining Henricus Brevoort','Boundary contact gives no doorway or driveway','Seek a site plan with a gate','leaf244','Stokes VI p141, L p20, first and final highway calls')
add('0312','Stokes indexes a map depiction of the Spingler farmhouse under block 816','The index cannot resolve the footprint or year of the house','Read the underlying farm map at full scale','sa6','Stokes VI index, lines 128483–128484')
add('0308','The 1794 fare list distinguishes the two-mile circuit from a Brevoort destination','Neither label locates a stop at the Smith parcel','Resolve the proprietor and route in a carriage log','d300','1794 New York Register leaf n300, Campbell and Brevoort fare rows')
add('0310','The Broadway index uses the Tulip tree as the 1805 land acquisition endpoint','A named landmark supplies no tree coordinates or survival date','Check the April 22 proceedings and survey','sa6','Stokes VI Broadway index, lines 188163–188171')
add('0307','Henry Spingler is among petitioners in a Broadway assessment dispute between Art Street and the Bowery','Assessment relief cannot date paving','Check executed cessions','co3','Common Council V pp61–62 March 1808, lines 4112–4158')
add('0403','A March 1815 entry approves authentication of a Union Place and Market Place alteration bill','A bill is insufficient evidence of a completed public square','Compare enacted statute and survey','co4','Common Council VIII p156 March 6, lines 10185–10191 and prior request at 10012–10015')
add('0402','Owners reported streets cut down around the Union Place triangle left buildings needing lowering or repair','Petition language gives no elevations','Seek the regulation profile between 14th and 16th','co2','Common Council XIX Street Committee [355], lines 24890–24915')
add('0407','The Union Place opening order includes a connected portion of Fourth Avenue between Bowery and Broadway','The next step was an application for commissioners','Find the award and opening survey','co2','Common Council XIX [355–356], lines 24917–24924 and 48773–48791')
add('0405','A municipal committee considered a duplicate after Houdon rather than the Brown equestrian composition','Reject this acquisition as evidence for Union Square','Find the Brown acceptance instrument','mayor','Report on Hubard proposal, lines 62–90')
add('0701','The Tammany Society describes a commemorative Chief Tammany medallion on Seventeenth Street','Institutional imagery cannot establish local Indigenous land use','Seek community-authored context independently','tam','Tammany history p104, lines 5631–5638 and 5683')
add('0705','The Society distinguishes a polychrome terra cotta Liberty Cap on the Union Square facade from its Seventeenth Street seal','No color calibration or installation date','Compare the two elevations on a signed drawing','tam','Tammany history p104, lines 5631–5639')
add('0710','The 1939 account describes Washington facing Fourteenth Street and reports the earlier southeast position','The account supplies no removal or foundation date','Compare signed Parks orders for each base','guide249','NYC Guide 1939 p202, paragraph beginning A number of monuments')
table('review','id observation report limit next_check status',new)
for fn,r in [('trace',trace),('legacy',legacy)]:
    table(fn,'id observation url locator sha256',r)
ids={r[0] for r in new}
empty=sorted(ids-{r['id'] for r in previous})
summary=dict(inventory_sha256=digest(inventory.read_bytes()),metrics={k:round(val,4) for k,val in facts.items()},frames=frames,previously_empty=empty,new=len(new),
             legacy_notes=len({r[:2] for r in legacy}),legacy_links=len(legacy))
save('summary',summary)
print(summary['metrics'],empty,len(new),len(legacy))

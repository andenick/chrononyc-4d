"""Reproduce the two 150 ft counterexamples and exact links. No app edits."""
from pathlib import Path
import csv, sys, json, hashlib, io, statistics
from pyproj import Transformer
from math import dist

S=Path(sys.argv[1])
D=S/'r1ah-queens'
Q=S.parent/'ChronoNYC-R1AG/QA'
R=Path(__file__).resolve().parent
A=R.parents[1]
design=json.loads((R/'design.json').read_text())
receipts=json.loads((R/'receipts.json').read_text())

def checked(p,h):
    data=p.read_bytes()
    assert hashlib.sha256(data).hexdigest()==h,p
    return data

def read(k):
    return json.loads((D/k).read_bytes())

def save(name,names,rows):
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(names.split(','))
    w.writerows(rows)
    if '--write' in sys.argv:
        (R/name).write_text(out.getvalue())
    assert (R/name).read_bytes()==out.getvalue().encode(),name

def previous(version,key):
    with (A/version/'queens'/key).open() as f:
        return list(csv.DictReader(f))

for k,r in receipts.items():
    if r['sha256']:
        checked(D/k,r['sha256'])
checked(S/'r1d-mn/cp417.pdf','f2df92366ddc25f5910a2a6b070c44a29177da98b68f767f9b7531ea084c3c0e')
for name in ['Street.png','cross.png']:
    checked((Q if name=='Street.png' else Q/'references')/name,design[name])
for folder,attr in [('areas-c','items'),('field-c','frames'),('links-c','frames')]:
    data=json.loads(checked(Q/folder/'report.json',design[folder]))[attr]
    paths=[p for p in data if 'astoria_33_31' in p or '-QN-' in p]
    assert paths
    for p in paths:
        checked((Q/folder/p).with_suffix('.jpg'),data[p]['sha256'])
    print(folder,len(paths))
old=[]
for n,row in enumerate(previous('thirtieth','review.csv')):
    if n in [2,4]:
        locator={2:'Street.png shows the 1924 near strip. See delta against 2022 roadbed at 20–40 m and 45–100 m. Digest of card.',
                 4:'Street.png 1924 band, BIN 4008898 and 4008899 rows at shift 0 and −2 m, in_band and centroid_inside. Digest of card.'}[n]
        key='stations' if n==2 else 'challenge'
        old.append([row['id'],row['observation'],f'research/r1/thirtieth/queens/{key}.csv',locator,design['Street.png']])
stations=previous('thirtieth','stations.csv')
for lo,hi in [(20,40),(45,100)]:
    print('Offsets',lo,hi,statistics.median(float(p['delta']) for p in stations if lo<=int(p['station'])<=hi and p['delta']))
areas=previous('thirtieth','challenge.csv')
assert [r['in_band'] for r in areas if r['shift']=='0' and r['bin']in ('4008898','4008899')]==['78.604','0.0']
assert all(r['centroid_inside']=='False' for r in areas if r['shift']=='-2' and r['bin'] in ('4008898','4008899'))
for yr,row in zip(('1924','1951','1996'),previous('thirtysecond','review.csv')[-3:]):
    values=[r for r in previous('thirtysecond','checks.csv') if r['role']=='held' and r['year']==yr]
    assert [v['id']for v in values]==['QN00','QN10']
    distances=' / '.join(', '.join(format(float(r[k]),'.1f') for k in ('raw_m','mean_m','idw_m'))for r in values)
    old.append([row['id'],row['observation'],'research/r1/thirtysecond/queens/checks.csv',
        f'cross.png {yr} to 2024, held QN00 / QN10, raw, mean, local in m {distances}. Digest of card.',design['cross.png']])
header='id,observation,url,locator,sha256'
save('legacy.csv',header,old)
trace=[]
notes=[]
def add(t,k,at,note,limit,follow):
    q='QN/'+t
    assert receipts[k]['status']==200 and receipts[k]['sha256']
    notes.append([q,note,'R1AH_QUEENS.md',limit,follow,'open'])
    trace.append([q,note,receipts[k]['url'],at,receipts[k]['sha256']])

add('E06/T09','ldpd_7031148_042_00000983','1908 Nov 14 p945 left x18–225 y753–790 List 158 No.8',
    'The First Ward sewer assessment notice explicitly pairs Fourth Avenue with Rapelje Street between Broadway and Graham',
    'A proposed assessment gives neither pipe position nor service to this corner','Check the sewer sheet for List 158')
add('E06/T09','ldpd_7031148_042_00001031','1908 Nov 21 p993 upper left List 149 No.2',
    'List 149 names Briell between Broadway and Graham separately from Fourth',
    'No parcel schedule on this page','Compare First Ward sewer profiles on both streets')
add('E06/T07','record1093','1908 June 6 p1093 middle column List 9956 No.6',
    'The grading and flagging notice identifies Fifth Avenue as Briell Street between Broadway and Graham',
    'Proposed assessment on an adjacent street','Check the final assessment limits')
add('E06/T07','ldpd_7031148_051_00000136','1913 Jan 11 p90 lower middle Hopkins Av etc x225–438 y818–990',
    'The street assessment notice includes both sides of Jamaica Avenue from Boulevard to Steinway and a half block clause at intersections',
    'Scope of the notice cannot certify payment or a continuous curb','Recover the Hopkins group assessment sheet')
add('E06/T07','ldpd_7031148_064_00000829','1919 Sept 6 p301 left column just above Ridgewood x52–548 y706–763',
    'A September 1919 account describes paving Fourth Avenue between Broadway and Jamaica in the future tense',
    'It does not date field completion or specify the surface of Fourth','Match the 1920 record to map 696')
add('E06/T04','record784','1913 Oct 25 p784 middle Queens Apartments Flats and Tenements first item x410–806 y1080–1300',
    'A four story brick and stone proposal on Briell is described as 150 feet north of Jamaica Avenue',
    'Street side is ambiguous and this is contemplated work','Seek the approved plan and original lot frontage')
add('E06/T08','station73','Queens Chamber 1920 p73 Astoria Extension opening paragraph',
    'The Chamber dates completed extension work to January 1915 or earlier but describes an idle interval until February 1917',
    'Retrospective district account with no station dimensions','Compare the construction acceptance certificate')
add('E06/T08','station74','Queens Chamber 1920 p74 lower photograph and caption x100–1125 y1230–1650',
    'The Broadway and Second Avenue view shows a raised platform with a covered section and an opening beneath',
    'Exposure date and camera station are unknown','Check a surveyed station and stair plan')
add('E06/T11','station74','Queens Chamber 1920 p74 Ticket Sales Broadway and Grand Avenue rows January 1920',
    'The January 1920 table lists 156200 tickets at Broadway and 164400 at Grand Avenue',
    'Ticket counts do not locate passenger routes','Check same month operator returns')
add('E10/T03','front','sif6-3bej block_face_flag 1 lots 1,84,82,81 on block 625 facing 34 Street',
    'Four present frontage fields on the west side of 34 Street total 150 feet from 31 Avenue',
    'The opposite side also has a boundary at the same nominal distance','Check a prewar subdivision plat')
add('E10/T04','pluto0','64uk-42ks BBL 4006250079 and 4006260011 numfloors and yearbuilt',
    'The present records at 30-84 and 30-85 34 Street report five and three floors respectively',
    'Neither record identifies the proposed four story apartment','Check permit history before connecting addresses')
save('review.csv','id,observation,report,limit,next_check,status',notes)
save('trace.csv',header,trace)

geo=Transformer.from_crs(4326,32618,always_xy=True)
scene=json.loads(checked(S/'r1ad/c/pack/review/astoria_33_31/scene.json','023f32154577624e40954d51e8458c3dc6a9ec6d061e51de895a3481c62e76a8'))
origin=complex(*scene['extent'][:2])-complex(*scene['box'][:2])
south=complex(-157.872,-262.6572)
north=-south/abs(south)
def xy(p):
    return (complex(*geo.transform(*p))-origin)*1j/north

fronts={}
for r in read('front'):
    line=[xy(p) for p in r['the_geom']['coordinates'][0]]
    if abs((line[-1]-line[0]).imag)<abs((line[-1]-line[0]).real):continue
    assert r['lot_face_length_error']=='0'
    fronts[r['bbl']]=(float(r['lot_face_length']),min(line,key=lambda z:z.imag),max(line,key=lambda z:z.imag))
assert read('pluto0')==read('pluto1')
pluto={i['bbl'].split('.')[0]:i for i in read('pluto0')}
sections=[]
for side,idx,lots in [('west',625,[1,84,82,81,79]),('east',626,[7,9,10,11]),('623 control',623,[38,137,37])]:
    running=0
    start=None
    sign=-1 if idx==623 else 1
    for lot in lots:
        bbl=f'4{idx:05d}{lot:04d}'
        n,lo,hi=fronts[bbl]
        if idx==623:lo,hi=hi,lo
        if start is None:start=lo
        f=pluto[bbl]
        sections.append([side,bbl,f['address'],int(f['yearbuilt']),int(float(f['numfloors'])),n,running,
                         *[round(a,3)for a in [abs(lo-start)/.3048,lo.real,lo.imag,hi.real,hi.imag]]])
        running+=n
save('section.csv','side,bbl,address,pluto_year,floors,nominal_ft,from_corner_ft,grid_chord_ft,startX,startY,endX,endY',sections)
assert [i[1]for i in sections if i[6]==150]==['4006250079','4006260011']
assert [sum(c) for c in zip([58500,53900,45000,67000],[30000,42780,53400,73700],[67740,108600,130100,156200],
                             [65620,96300,131600,164400],[53900,88700,107000,131200],[30358,55220,68700,77500])]==[306118,445500,535800,670000]

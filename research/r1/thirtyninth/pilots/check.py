"""Replay against unmodified IA page responses in directory argv[1], optional R1AL final QA in argv[2]."""
import csv, hashlib, json, sys, io
from pathlib import Path
from PIL import Image

D = Path(__file__).resolve().parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

rows = [
('BX/E06/T03','The February 1920 directory distinguishes a drugs listing at 1500 Boston Road from a stationery listing at 1510','district','Separate commercial listings along the corridor','Neither line gives an intersecting street or doorway','Find dated building fronts and reverse entries from Wilkins and East 170th',{'t376':'February 1920 NY telephone directory n376 p757 far right Drugs x2140–2450 y742–823','t190':'February 1920 NY telephone directory n190 p383 third column of right leaf Statry x1870–2150 y478–533'}),
('BX/E02/T02','The Jessop patent transcription of April 1666 runs to the midst of the river on the eastern side','district','A tract boundary along the river','No bank survey or modern coordinates','Compare original Albany patents book I page 40 and opposite grant',{'j89':'Jesup 1887 p56 eastern call and citation','j92':'Jesup 1887 p57 April 25 and certification'}),
('BX/E02/T03','The 1675 chart in Jesup cannot supply an independent survey of the later West Farms division','rejected','A printed chart predates the later partition and the publisher also points to Bolton','The print lineage remains uncertain','Recover survey original and 1711 return',{'j90':'Jesup 1887 foldout following p56 title and directional sketch','j94':'Jesup 1887 p59 second division and undivided remainder','j95':'Jesup 1887 p60 lower paragraph on the 1675 chart opposite Bolton II p444'}),
('BK/E02/T07','The 1917 Bedford maps distinguish a curving old road network from the later grid and separate the Flatbush and Bedford approaches','district','Retrospective route comparison across Brooklyn','The compilations reuse historical accounts','Compare the original military survey with recorded road bounds',{'f14':'Bedford Corners 1917 map 1 caption and Clove junction','f16':'Bedford Corners 1917 map 2 pass labels and sources'}),
('BK/E05/T07','The 1893 Parks report describes approved gravel roads and turf at the Flatbush entrance Plaza with only $1000 to begin','proposal','The department assigns the start to a successor','Approved design does not date execution','Check successor contracts and acceptance sheets',{'p10':'Brooklyn Parks 1893 report opening dated January 31 1894','p11':'Brooklyn Parks 1893 p6 last paragraph Flatbush avenue entrance'}),
('BK/E05/T09','The six catch basins on the Plaza in the Ocean Parkway account cannot be assigned to the Arch from this passage','rejected','Section and Coney Island avenue drainage point elsewhere','No surveyed drain positions','Check separate north and south entrance drainage plans',{'p25':'Brooklyn Parks 1893 p18 Ocean Parkway heading and final paragraph','p26':'Brooklyn Parks 1893 p19 continuation through drain replacement'}),
('BK/E05/T10','Brooklyn Parks reports 139 replacement trees on Eastern Parkway for 1893','district','Roadwide replacements after storm damage','Neither individual locations nor survival recorded','Seek planting schedule and species register',{'p25':'Brooklyn Parks 1893 p18 Eastern Parkway second paragraph','p10':'Brooklyn Parks 1893 opening report year'})]
files = sorted({k for *_,refs in rows for k in refs})
out = D/'receipts.json'
if sys.argv[1]=='--record':
    raw = Path('/dev/shm/chrononyc-am-pilots')
    qa = Path('/dev/shm/chrononyc-r1am/Evidence/QA/final')
    shown = [f'areas/{slug}-{years}.jpg' for slug in ['charlotte_st','eastern_pkwy'] for years in ['1924-1924','1924-2026','2024-2026']] + ['pier/1280-5-base.jpg','pier/1280-5-detail.jpg']
    out.write_text(json.dumps(dict(design=digest(D/'design.json'),images={k:json.loads((raw/(k+'.json')).read_text()) for k in files},frames={k:digest(qa/k) for k in shown}),indent=2)+'\n')
    sys.argv = [sys.argv[0],'/workspace/scratch/am-pilots',str(qa),'--build']
data=json.loads(out.read_text())
assert data['design']==digest(D/'design.json')
for rec in data['images'].values():
    p=Path(sys.argv[1])/(rec['sha256']+'.jpg')
    assert rec['status']==200 and digest(p)==rec['sha256'] and p.stat().st_size==rec['size']
    with Image.open(p) as im:
        assert im.format=='JPEG'
        im.verify()
if len(sys.argv)>2:
    for k,h in data['frames'].items():
        assert digest(Path(sys.argv[2])/k)==h
headers=['id,observation,report,limit,next_check,status','id,observation,scope,reason','id,observation,url,locator,sha256']
for name,head in zip(['review','scope','trace'],headers):
    buf=io.StringIO()
    wr=csv.writer(buf,lineterminator='\n')
    wr.writerow(head.split(','))
    for i,o,s,r,l,n,refs in rows:
        if name=='trace':
            for k,loc in refs.items():
                x=data['images'][k]
                wr.writerow([i,o,x['url'],loc,x['sha256']])
        elif name=='review':
            wr.writerow([i,o,'R1AM_PILOTS.md',l,n,'open'])
        else:
            wr.writerow([i,o,s,r])
    path=D/(name+'.csv')
    if '--build' in sys.argv:
        path.write_text(buf.getvalue())
    assert path.read_text()==buf.getvalue()
print(len(files),'pages',len(rows),'open',sum(len(r[-1]) for r in rows),'links')

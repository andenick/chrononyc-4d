"""Offline page and camera audit for R1AN. No retrieval or image writes."""
import argparse, csv, io, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image

p=argparse.ArgumentParser()
p.add_argument('--scratch',type=Path,default=Path('/dev/shm/an-pilots'))
p.add_argument('--pages',type=Path,default=Path('/workspace/scratch/an-pilots'))
p.add_argument('--qa',type=Path,default=Path('/dev/shm/chrononyc-r1an/Evidence/QA'))
p.add_argument('--write',action='store_true')
args=p.parse_args()
here=Path(__file__).resolve().parent
def emit(name,b):
    if args.write:(here/name).write_bytes(b)
    assert (here/name).read_bytes()==b,name
def csvout(name,header,rows):
    b=io.StringIO()
    csv.writer(b,lineterminator='\n').writerows([header.split(),*rows])
    emit(name+'.csv',b.getvalue().encode())
def pin(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(p): return json.loads(p.read_bytes())
loc={
'109_56':'Record and Guide, 14 January 1922 p56, right column Bronx apartments, Crotona Park East, above Valentine Ave',
'109_93':'Record and Guide, 21 January 1922 p93, middle column Bronx apartments, Charlotte St, filing 95',
'1895_12':'Brooklyn Parks 1895 p12, Memorial Arch, post changes above bronze lamp illustration, casting and reliefs at right',
'1895_13':'Brooklyn Parks 1895, plate between pp12 and 14, caption Quadriga, to be placed upon the Arch. Rotate 90 degrees counterclockwise.',
'1895_15':'Brooklyn Parks 1895 p15, Quadriga view from the east, illumination below the image and East Side Lands at foot',
'1895_16':'Brooklyn Parks 1895 p16, East Side Lands continuation before Institute of Arts and Sciences',
'1896_69':'Brooklyn Parks 1896 p69, December 22 roofing lines above telephone and December 29 Park Plaza paving lines above Godfrey'
}
sources={}
for key,locator in loc.items():
    k,n=key.split('_')
    base=('realestaterecord'+k+'newy' if k=='109' else 'annualreportofde'+k+'broo')
    r=load(args.scratch/(key+'.meta'))
    f=args.pages/(r['sha256']+'.jpg')
    assert pin(f)==r['sha256'] and f.stat().st_size==r['bytes'] and r['status']==200
    with Image.open(f) as im: size=im.size; im.verify()
    sources[key]=dict(r,origin='https://archive.org/download/'+base+'/page/'+n+'_w630.jpg',locator=locator,size=size,rights='US public domain edition, private review')
assert sum(x['bytes'] for x in sources.values())<=2000000
audit={}
for k in ['110_14','110_511','1896_35','lots','pluto']:
    r=load(args.scratch/(k+'.meta'))
    assert pin(args.scratch/k)==r['sha256']
    audit[k]=r
school=next(a for a in load(args.scratch/'pluto') if a['lot']=='45')
tax=next(a for a in load(args.scratch/'lots') if a['lot']=='45')
assert school['bbl'].split('.')[0]==tax['bbl']=='2029390045'
assert int(school['yearbuilt'])==1921 and float(school['numfloors'])==5
notes=[];scopes=[];links=[]
def note(id,text,scope,reason,limit,check,keys):
    notes.append([id,text,'R1AN_PILOTS.md',limit,check,'open'])
    scopes.append([id,text,scope,reason])
    for k in keys.split():
        r=sources[k]
        links.append([id,text,r['origin'],r['locator'],r['sha256']])
note('BX/E06/T04','A 14 January 1922 proposal at Charlotte and Crotona Park East calls for a five-story apartment on the southeast corner','proposal','The account says plans in progress and calls the project residential.','A later filing differs in side and size','Find the signed corner site plan','109_56')
note('BX/E06/T03','Filing 95 on 21 January 1922 locates a six-story tenement on the southwest corner of Charlotte and Crotona Park East','site','The filing identifies the corner under Bronx apartments.','Printed side conflicts with the earlier project description. Completion unverified.','Recover filing 95 and its amendments','109_93 109_56')
note('BX/E06/T05','The two January 1922 apartment dimensions at Charlotte and Crotona Park East cannot specify the school wings','rejected','Both name apartment projects and disagree on size.','No school elevation or construction return','Check School Buildings contract plans for P.S. 61','109_56 109_93')
note('BK/E05/T05','The 1895 report shows the Quadriga front and east views while describing the group before bronze casting','site','The sculptural study is identified and its status explicit.','The illustrations supply no installed crown date or exposure station','Check casting and hoisting records','1895_12 1895_13 1895_15')
note('BK/E05/T06','The 1895 report distinguishes placing the Lincoln and Grant reliefs inside the Arch from official acceptance','site','The last paragraph identifies both interior reliefs.','No approval day or measured recess depth','Find the acceptance minute and surveyed section','1895_12')
note('BK/E05/T10','Brooklyn Parks reports reshaping granite posts around the Arch in 1895 with the bronze chain still prospective','site','The report changes tense between the posts and chain.','Illustration cannot set post count or height','Compare a dated fixture schedule and the later completion account','1895_12')
note('BK/E05/T12','The 1895 report describes evening illumination of both the Plaza fountain and Arch for the remainder of summer','site','The text distinguishes the offer for the fountain from the evening display.','No demonstrated Arch color or permanent schedule','Locate circuit and lamp returns','1895_15')
note('BK/E05/T02','The 1895 East Side Lands account describes grading clay and large boulders east of the Plaza','district','Block bounds precede the soil and grading account.','The site is separate from Arch footings','Recover as-built grade lines','1895_15 1895_16')
note('BK/E05/T07','The 1896 ledger separates two Arch repairs from two Brooklyn Heights Railroad paving entries for Park Plaza','site','Distinct dates, payees and amounts identify separate works.','Paving payments cannot place a track or date a rail opening','Seek vouchers and a track survey','1896_69')
csvout('review','id observation report limit next_check status',notes)
csvout('trace','id observation url locator sha256',links)
csvout('scope','id observation scope reason',scopes)
frames={};contrast={}
for area,uid in [('eastern_pkwy','1892'),('charlotte_st','2009865'),('charlotte_st','2010282')]:
    dated=args.qa/('dates-'+area)
    for side in ['previous','first']:
        f=dated/(uid+'-'+side+'.jpg')
        frame=load(dated/'report.json')['frames'][uid+'-'+side]
        assert frame['mosaic']==1924 and frame['records']=={'1892':1902,'2009865':1921,'2010282':1986}[uid]-(side=='previous')
        frames[str(f.relative_to(args.qa))]=pin(f)
    for width in [390,1034]:
        for side in ['first','other']+(['control'] if width==1034 else []):
            ctrl=side=='control'
            folder=args.qa/(('prior-' if ctrl else 'focus-')+area+'-'+str(width))
            base=uid+'-'+side
            report=load(folder/'report.json')
            f=folder/(base+('.jpg' if ctrl else '.png'))
            frames[str(f.relative_to(args.qa))]=pin(f)
            assert report['events'][base]['page' if ctrl else 'sha256']==pin(f)
            if ctrl or uid!='1892':continue
            g=folder/(base+'-isolated.png')
            assert report['events'][base+'-isolated']['sha256']==pin(g)
            frames[str(g.relative_to(args.qa))]=pin(g)
            M=np.all(np.array(Image.open(g).convert('RGB'))==[255,0,0],axis=2)
            Y=np.array(Image.open(f).convert('RGB'))@[.2126,.7152,.0722]
            top=M.argmax(axis=0)
            yy=np.where(M)[0]
            for fraction in (.04,.10):
                valid=(M.any(axis=0))&(top<yy.min()+fraction*(yy.max()+1-yy.min()))
                for off in (2,3,4):
                    xx=np.where(valid)[0]
                    xx=xx[M[top[xx]+off,xx]]
                    diff=np.abs(Y[top[xx]+off,xx]-Y[top[xx]-off,xx])
                    contrast[str(width)+'-'+side+'-'+str(off)+'-'+str(fraction)]=[len(xx),round(float(np.median(diff)),2),int((diff<15).sum())]
result=dict(design=pin(here/'design.json'),pages=sources,supplement=audit,school=school,frames=frames,contrast=contrast,public=False)
emit('receipts.json',(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
print(len(notes),len(links),len(frames),contrast)

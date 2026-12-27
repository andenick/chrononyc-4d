"""Private offline replay against archived public documents and actual R1AC captures."""
import argparse, datetime, gzip, hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
parser=argparse.ArgumentParser()
parser.add_argument('workspace',type=Path)
parser.add_argument('--panel',action='store_true')
parser.add_argument('--freeze',action='store_true')
args=parser.parse_args()
root=args.workspace
p=root/'scratch/r1ad-manhattan'
here=Path(__file__).resolve().parent
sha=lambda b: hashlib.sha256(b).hexdigest()
loaded={}
receipts=[]
for f in sorted(p.glob('*.log')):
    r=json.loads(f.read_bytes())
    name=r['id']
    src=p/name
    data=src.read_bytes() if src.exists() else gzip.decompress((p/(name+'.gz')).read_bytes())
    assert sha(data)==r['sha256']
    if name.endswith('.txt'):
        loaded[name[:-4]]=data.decode('utf8').split('\n')
    receipts.append(r)
for f in sorted(p.glob('*.read')):
    r=json.loads(f.read_bytes())
    assert sha((p/r['id']).read_bytes())==r['private_preview_sha256']
    receipts.append(r)
loc=root/'scratch/r1-archives/LPC2490'
lpc=json.loads(loc.with_suffix('.receipt').read_bytes())
lpc['extracted_text_sha256']=sha(loc.read_bytes())
assert 'By January 2, 1929' in loc.read_text()
receipts.append(lpc)
trials=[
('nyt01-02',34156,34218,['Furniture','only floor','second','2 Park Avenue']),
('nyt01-03',10160,10192,['first executive','one floor','front room']),
('wed',1858,1899,['northwest','cornerstone','white marble']),
('wed',2076,2090,['second floor','April']),
('jul0',55,121,['JULY 5','DEDICATION','new home']),
('jul0',6167,6169,['Formally Dedicated Yesterday']),
('nyt07-05',1,5,['JULY 7']),
('hobb',517,539,['south-east','south-west','Hotel Hungaria','Hotel Dam']),
('hobb',3318,3320,['Hungaria','Union Square']),
('hobb',4203,4215,['University Place','Union Square']),
('ap',1823,1835,['Washington','Fifteenth Street','Tiffany']),
('shep',2734,2755,['Washington Statue','Union Square','Broadway'])]
for k,a,b,needles in trials:
    text=' '.join(' '.join(loaded[k][a-1:b]).split())
    assert all(n in text for n in needles),(k,a,needles)
mon=datetime.date(1929,1,2)
assert mon.weekday()==2
moved=mon-datetime.timedelta(days=2)
frames={f.name:sha(f.read_bytes()) for f in sorted((root/'ChronoNYC-R1AC/QA/final-areas').glob('union_square*.jpg'))}
assert len(set(frames.values()))==5
crop={'shep.75.jpg':[1010,390,2515,1390],'shep.352.jpg':[1389,455,2510,1850]}
output=dict(design=sha((here/'design.json').read_bytes()),sources=receipts,OCR_checks=trials,private_crops=crop,
            previous_monday=str(moved),R1AC_frames=frames,accepted=False)
manifest=here/'receipts.json'
if args.freeze:
    with manifest.open('x') as f:
        json.dump(output,f,indent=2)
        f.write('\n')
else:
    assert json.loads(json.dumps(output))==json.loads(manifest.read_bytes())
print(len(receipts),'receipts',len(trials),'source checks',len(frames),'browser frames')
if args.panel:
    im=Image.new('RGB',(1440,1040),'#14242e')
    draw=ImageDraw.Draw(im)
    mint='#87ecda'
    ivory='#fff7eb'
    sand='#ffce96'
    def label(x,y,t,size,colour=ivory,bold=False):
        font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
        assert draw.textlength(t,font=font)+x<1430,t
        draw.text((x,y),t,font=font,fill=colour)
    label(36,22,'MANHATTAN     /     UNION SQUARE      •      PRIVATE HISTORICAL REVIEW',18,mint,True)
    label(34,65,'Two corners before the redesign',43,ivory,True)
    label(36,136,'Washington   /   southeast',26,sand,True)
    label(936,136,'Lincoln   /   southwest',26,sand,True)
    for (name,box),x,width in zip(crop.items(),[36,936],[862,462]):
        photo=Image.open(p/name).crop(box)
        photo.thumbnail((width,578),Image.Resampling.LANCZOS)
        im.paste(photo,(x,190))
    label(36,782,'Hotel Dam and Hotel Hungaria signs',23,ivory,True)
    label(936,782,'Spingler House sign',23,ivory,True)
    label(36,834,'The 1889 guide places both hotels on the east side and the standing Lincoln on the opposite corner.',22)
    label(36,869,'The railings differ. Neither view dates the move or fixes a location to survey accuracy.',22)
    label(36,943,'James W. and Daniel B. Shepp, Shepp’s New York City Illustrated (1894), pp. 72 and 352. Internet Archive, sheppsnewyorkcit00shep_0.',18,mint)
    label(36,978,'Charles W. Hobbs, Illustrated New York City and Surroundings (1889), pp. 15–16. Publication dates only. Exposure dates unknown.',18,mint)
    im.save(p/'comparison.jpg',quality=94)

# Independent screen reading at the visually inspected 720 px full-page preview.
# The ground baseline is partly hidden by the fence. This stress band is illustrative.
from itertools import product
def ratio(head,support,ground):
    return (support-head)/(ground-head)
paper_ratio=14.5/29
stress=[ratio(188+a,262+b,359+c) for a,b,c in product((-4,4),(-4,4),(-10,10))]
print('Apparent figure share',round(ratio(188,262,359),3),'corners',
      round(min(stress),3),round(max(stress),3),'published',paper_ratio)

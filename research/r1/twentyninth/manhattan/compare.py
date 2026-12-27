"""Compare directions and ordering in unregistered evidence. No image fit."""
import json,sys,math,gzip
from hashlib import sha256
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
cache=root/'r1ac-manhattan'
old=root/'r1ab-manhattan'
pack=root/'r1ab/b/pack'
mn=pack/'review/union_square'
read=lambda p: json.loads(p.read_bytes())
h=lambda p: sha256(p.read_bytes()).hexdigest()
records=[read(f) for f in sorted(cache.glob('*.log'))]
for r in records:
    p=cache/r['id']
    digest=sha256(gzip.decompress(p.read_bytes())).hexdigest() if p.suffix=='.gz' else h(p)
    assert digest==r['sha256']
for f in sorted(cache.glob('read*.json')):
    records.append(read(f))
for folder,file in [('r1b-mnqn','U1932_TEXT'),('r1b-mnqn','U1976_TEXT'),('r1c-mn','DCPPUBPDF')]:
    p=root/folder/file
    doc=read(p.with_suffix('.json'))
    assert h(p)==doc['sha256']
    records.append(doc)
prev=here.parents[1]/'twentyeighth/manhattan'
oldrun=read(prev/'wide.json')
assert oldrun['index_sha256']==h(pack/'index.html')
check={str(p.relative_to(pack)):h(p) for p in [pack/'index.html',*sorted(mn.glob('*'))]}
for key,val in check.items():
    assert h(root/'r1aa/d/pack'/key)==val
for yr,frame in oldrun['frames'].items():
    assert h(old/'wide'/(yr+'.jpg'))==frame['sha256']
plates=read(prev/'plates.json')
for p in plates:
    assert h(old/p['id'])==p['sha256']
scene=read(mn/'scene.json')
lookup={r['id']:r for r in scene['records']}
ids=[913,766,884,1676]
pts={str(j):lookup['6rrm-vxj9-'+str(i)+'-0']['point'] for j,i in enumerate(ids,6)}
# Manual estimates in original 2444 x 3834 scan. No digitized base map.
paper={'6':[583.5,-3558.5],'7':[583.5,-3603],'8':[612,-3584],'9':[585.5,-3642]}
def along(d):
    w,l=d['9'],d['6']
    dx,dy=l[0]-w[0],l[1]-w[1]
    q=dx*dx+dy*dy
    def test(i):
        x,y=d[i][0]-w[0],d[i][1]-w[1]
        return [round((x*dx+y*dy)/q,3),round((x*dy-y*dx)/q,3)]
    return {i:test(i) for i in ['7','8']}
metrics=[along(paper),along(pts)]
for row in metrics:
    assert 0<row['7'][0]<1 and row['8'][1]>0
# Even with +/- 4px manual y changes, check whether the northern fraction is stable.
from itertools import product
bounds=[]
for shifts in product([-4,4],repeat=6):
    d=dict(paper)
    for j,key in enumerate(['6','7','9']):
        d[key]=[v+shifts[2*j+i] for i,v in enumerate(paper[key])]
    bounds.append(along(d)['7'][0])
edges={}
for bin in ('1017839','1016129'):
    r=next(r for r in scene['records'] if r.get('bin')==bin)
    pts2=r['parts'][0][0]
    pairs=[(6,9),(6,2)] if bin=='1017839' else [(2,4),(4,5)]
    edges[bin]=dict(vals=[round(math.dist(pts2[i],pts2[j]),3) for i,j in pairs],
                    uid=r['id'],built=r['built'],height=r['height'],pairs=pairs)
out=dict(files=check,archive=records,images=plates,prior_screens={y:v['sha256'] for y,v in oldrun['frames'].items()},
         paper_xy_negative_row=paper,local_xy_m=pts,guide_then_scene_along_right=metrics,
         pole_corner_stress=[min(bounds),max(bounds)],edge_checks=edges,approved=False)
print(metrics,out['pole_corner_stress'],edges)
path=here/'receipts.json'
if '--record' in sys.argv:
    path.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
else:
    assert read(path)==json.loads(json.dumps(out))
if '--panel' not in sys.argv:sys.exit()
chart=Image.new('RGB',(1260,994),'#10242c')
draw=ImageDraw.Draw(chart)
def label(x,y,t,size=20,col='#e8f1f0',bold=False):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    assert draw.textlength(t,font=font)+x<1258,t
    draw.text((x,y),t,font=font,fill=col)
mint='#8be0d0'
gold='#ffd292'
label(28,15,'UNION SQUARE   /   PRIVATE EVIDENCE REVIEW',16,mint,True)
label(28,44,'Two monuments, two earlier corners',35,bold=True)
label(28,104,'1923  /  Published views',24,gold,True)
for x,row,title,side in [(28,0,'Washington','Southeast island'),(313,1,'Lincoln','Southwest corner')]:
    im=Image.open(old/plates[row]['id'])
    im.thumbnail((270,455))
    chart.paste(im,(x,154))
    label(x,622,title,21,gold,True)
    label(x,651,side)
label(625,104,'2024  /  Aerial with 2026 records',24,mint,True)
im=Image.open(old/'wide/2024.jpg')
chart.paste(im.crop((347,86,862,674)),(625,146))
c=oldrun['frames']['2024']
r=c['canvas']
cam=c['camera']
for k,(x,y) in pts.items():
    u=625-347+r['x']+r['width']*(1+(x-cam['target'][0])*cam['projection'][0])/2
    v=146-86+r['y']+r['height']*(1-(y-cam['target'][1])*cam['projection'][5])/2
    draw.ellipse((u-19,v-19,u+19,v+19),outline='#13242c',width=5)
    draw.ellipse((u-18,v-18,u+18,v+18),outline=mint,width=3)
    draw.rounded_rectangle((u+21,v-16,u+50,v+16),5,fill='#13242c')
    label(u+28,v-13,k,19,mint,True)
label(28,698,'1939  /  Guide key',23,gold,True)
label(28,738,'6   Lincoln                 7   Liberty Pole')
label(28,769,'8   Lafayette             9   Washington')
label(625,749,'Circles locate modern records only.',19,mint,True)
label(625,777,'7 compares the modern Independence Flagstaff.',18)
label(28,833,'The 1939 guide puts Washington inside the park toward 14th Street. The transfer day is unknown.',20,bold=True)
label(28,867,'Lincoln stays north of Washington. The spacing differs, and the two pole records may have separate histories.',19)
label(28,921,'Saltus and Tisné, Statues of New York (1923), n82, n86 via Internet Archive. Plate exposure dates unknown.',17,mint)
label(28,948,'Federal Writers’ Project (1939), pp. 192–193 and 202, facts only. NYC OTI aerial, Parks inventory, ChronoNYC R1AB plan.',17,mint)
chart.save(cache/'comparison.jpg',quality=93)

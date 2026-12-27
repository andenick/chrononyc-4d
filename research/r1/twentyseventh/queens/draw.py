"""Create original explanatory charts from calculated data, with no basemap."""
from replay import D,Z,cloud,current,old,docs
import csv
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from hashlib import sha256
import numpy as np

fontdir=Path('/usr/share/fonts/truetype/open-sans')
navy='#12314a'
paper='#f5f2e9'
muted='#486273'
teal='#006b64'
gold='#ad531b'
gray='#cad2cf'


def page(tag,title,summary):
    global img,pen
    img=Image.new('RGB',(1440,820),paper)
    pen=ImageDraw.Draw(img)
    pen.rectangle([0,0,1440,9],teal)
    text(52,31,tag,21,teal,True)
    text(52,70,title,41,navy,True)
    text(52,132,summary,24)
    pen.rounded_rectangle([52,185,1388,657],17,fill='white')


def text(x,y,msg,size=22,color=navy,bold=False,anchor='lt'):
    font=ImageFont.truetype(str(fontdir/('OpenSans-Bold.ttf' if bold else 'OpenSans-Regular.ttf')),size)
    box=pen.textbbox((x,y),msg,anchor=anchor,font=font)
    assert box[0]>=0 and box[2]<1425 and box[3]<815,(msg,box)
    pen.text((x,y),msg,color,font=font,anchor=anchor)


def save(filename,summary,credit):
    text(52,691,summary,22,navy,True)
    text(52,748,credit,19,muted)
    text(52,781,'ChronoNYC 4D    /    Astoria study     •     Provisional geometry     •     Private review',18,muted)
    img.save(D/filename,optimize=True)


def section():
    page('QUEENS    /    QN12     •     30 DRIVE AT 31 STREET','One outline, more than one roof height',
         'The two sides differ by about 3.3 m in both surveys. Points are projected across the building’s long axis.')
    for c,x,label in [('4920',118,'2014   /   335 first returns'),('9306',789,'2017   /   2,904 first returns')]:
        obs,_=cloud(c)
        text(x,218,label,25,navy,True)
        def xy(w,h):
            return (x+(w+4.5)*61,559-(h-15)*23)
        for h in (16,18,20,22,24,26):
            y=xy(0,h)[1]
            pen.line((x,y,x+549,y),gray,1)
            text(x-11,y,f'{h}',17,muted,anchor='rm')
        text(x-10,267,'m',17,muted,True,'rm')
        pen.line((*xy(0,15),*xy(0,27)),gray,2)
        for row in obs:
            if 15<=row[2]<=27:
                u,v=xy(row[1],row[2])
                pen.ellipse((u-2,v-2,u+2,v+2),fill='#66ada6' if row[1]<0 else '#dca272')
        for i,c0 in enumerate((teal,gold)):
            part=obs[obs[:,1]<0] if i==0 else obs[obs[:,1]>=0]
            h=np.median(part[:,2])
            a,b=(-4.4,0) if i==0 else (0,4.4)
            pen.line((*xy(a,h),*xy(b,h)),c0,5)
            text(x+137+i*274,584,f'{"SSW" if not i else "NNE"}   {h:.2f} m',22,c0,True,'mt')
        text(x+274,626,'Median height above nearby ground',18,muted,anchor='mt')
        print(label,np.min(obs[:,2]),np.max(obs[:,2]),sum((obs[:,2]<15)|(obs[:,2]>27)))
    save('QN12.png','The city’s 60.81 ft field fits the lower band. Neither the 16 ft record nor the 70 ft proposal describes both sides.',
         'OCM Partners via NOAA · 4920 and 9306 · 1 m inset · Four 2017 observations below 15 m are outside this plot.')


def frontage():
    page('QUEENS    /    QN14 + QN16     •     37 STREET','Where do 31-36 and 31-38 belong?',
         'The same three lots share a billing number. The map index and the registrations give two different sequences.')
    x0,y0=195,-260
    def xy(x,y):
        return (349+11.7*(x-x0),407-11.7*(y-y0))
    for b in ('4538649','4538648','4538650'):
        pen.polygon([xy(a,v) for a,v in current[b].exterior.coords],fill='#c9e2de',outline=teal,width=2)
    for tag in ['Q16','Q14']:
        pen.line([xy(a,v)for a,v in old[tag].exterior.coords],gold,4)
    for b,n in [('4538649','55'),('4538648','56'),('4538650','157')]:
        x,y=xy(*current[b].centroid.coords[0])
        pen.rounded_rectangle([x-30,y-16,x+30,y+16],4,fill='white')
        text(x,y,n,20,teal,True,'mm')
    text(100,232,'N',19,navy,True)
    pen.line((107,265,107,304),navy,3)
    pen.polygon([(107,256),(99,273),(115,273)],navy)
    pen.line((98,560,215,560),navy,4)
    text(98,531,'10 m',18)
    text(95,595,'Teal   Current footprint / base lot',19,teal,True)
    text(95,624,'Rust   Withheld QN16 and QN14 outlines',19,gold,True)
    pen.line((600,225,600,612),gray,2)
    pos=[640,760,960,1150]
    for i,v in enumerate(['Lot','BIN','2011 index','2026 HPD']):
        text(pos[i],256,v,21,muted,True)
    survey={int(v['lot']):v['number'] for v in csv.DictReader(open(Z/'addresses.csv')) if v['type']=='MAPS'}
    hp={a['bin']:a['housenumber'] for a in docs['REGISTER'] if a['lot']=='7501'}
    rows=[]
    for a in csv.DictReader(open(Z/'parcels.csv')):
        if a['geometry'] in hp and float(a['fraction'])>.5:
            lot=int(a['base_bbl'][-4:])
            rows.append((lot,a['geometry'],survey[lot],hp[a['geometry']]))
    assert sorted(rows)==[(55,'4538649','31-34','31-34'),(56,'4538648','31-36','31-38'),(157,'4538650','31-38','31-36')]
    for n,row in enumerate(sorted(rows)):
        row=list(map(str,row))
        y=320+n*66
        pen.line((640,y-19,1331,y-19),gray,2)
        for j,v in enumerate(row):
            text(pos[j],y,v,24,gold if n and j>=2 else navy,True)
    text(640,530,'HPD lists billing lot 7501 on all three registrations.',22)
    text(640,569,'Base lots come from the current city footprints.',22)
    save('QN16.png','The records disagree on how to link the numbers to these lots. Neither establishes a door or a date of renumbering.',
         'NYC OTI · NYC DOF ACRIS MAPS 2010123001046002 · HPD Multiple Dwelling Registrations · Approximate grid north')


if __name__=='__main__':
    section()
    frontage()

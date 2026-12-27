"""Plot measured and predicted residual lengths. No registration is applied."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

data = [r for r in csv.DictReader(open(Path(__file__).with_name('checks.csv'))) if r['role']=='held']
im = Image.new('RGB', (1350,900), '#f8f5ec')
draw = ImageDraw.Draw(im)
ink = '#142e3e'
gray = '#465b65'
orange = '#ab4b1e'
teal = '#08766d'


def label(x,y,text,size,color=ink,bold=False,anchor='lm'):
    face = 'DejaVuSans' + ('-Bold' if bold else '') + '.ttf'
    draw.text((x,y),text,fill=color,font=ImageFont.truetype(face,size),anchor=anchor)


label(53,52,'ASTORIA    /    33 STREET                                      TWO CROSSINGS HELD OUT',26,teal,True)
label(50,120,'One shift does not fit every year',55,ink,True)
label(53,181,'Distance from each road crossing to its 2024 position on the image grid',32,gray)
for i,(name,c) in enumerate([('Original',orange),('Mean shift',ink),('Local estimate',teal)]):
    x = 55+381*i
    draw.rounded_rectangle((x,229,x+51,252),5,c)
    label(x+67,240,name,30,c,True)
for i,name in enumerate(('31 Avenue','Broadway')):
    x = 198+i*595
    label(x,313,name,35,ink,True)
    for m in (0,5,10,15):
        xx = x+m*30
        draw.line((xx,360,xx,731),'#cdcac0',2)
        label(xx,757,str(m)+' m',24,gray,False,'mm')
    for j,year in enumerate(('1924','1951','1996')):
        row = next(r for r in data if r['year']==year and r['id']==('QN00','QN10')[i])
        y = 378+j*129
        if not i:
            label(50,y+35,year,36,ink,True)
        for k,(key,c) in enumerate([('raw_m',orange),('mean_m',ink),('idw_m',teal)]):
            end = x + float(row[key])*30
            yy = y+k*35
            draw.rectangle((x,yy-11,end,yy+11),c)
            label(end+12,yy,format(float(row[key]),'.1f'),26,c,True)
label(53,818,'Approximate road axes. Allow about 6 m for the 31 Avenue reading.',31,ink,True)
label(53,862,'NYC OTI aerials  ·  CC BY 4.0  /  ChronoNYC measurements  ·  No imagery moved',26,gray)
im.save(Path(sys.argv[1])/'r1af-queens/cross.png')

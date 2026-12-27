"""Private explanatory figure, all geometry redrawn in the common station frame."""
from replay import *
from shapely.geometry import box
navy='#132f45'; rust='#9b431e'; teal='#006d68'; gold='#ebbb75'; muted='#40596a'; ivory='#f5f2e9'
img=Image.new('RGB',(1440,820),ivory)
pen=ImageDraw.Draw(img)
def txt(x,y,text,size=21,c=navy,bold=False,anchor='lt'):
 font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold'if bold else 'Regular')+'.ttf',size)
 box1=pen.textbbox((x,y),text,font=font,anchor=anchor)
 assert 0<box1[0] and box1[2]<1438 and box1[3]<818,(text,box1)
 pen.text((x,y),text,c,font=font,anchor=anchor)
txt(54,30,'ASTORIA   /   33 STREET AT 31 AVENUE      •      1924 ALIGNMENT TEST',20,teal,True)
txt(52,75,'The 1924 light band crosses the current outline',40,navy,True)
txt(54,142,'A pale band in the 1924 image lies about 10 m east of the mapped roadbed here. Its physical edges are uncertain.',22,muted)
def xy(a,b):return (335+14*a,236+14*(b-14))
window=box(-19,14,27,43)
def outline(geom,fill,border,width=2):
 g=geom.intersection(window)
 for item in getattr(g,'geoms',[g]):
  if item.geom_type=='Polygon'and not item.is_empty:pen.polygon([xy(*v)for v in item.exterior.coords],fill,border,width)
outline(window,'white','#e4e4dd')
outline(modern,'#bddbd6',teal)
for p in polys.values():outline(p,'#e1e1dd','white')
outline(inner,gold,rust)
for b in ['4008898','4008899','4008438']:outline(polys[b],None,navy,3)
for i in [-15,-10,-5,0,5,10,15,20,25]:
 x,_=xy(i,14)
 txt(x,214,str(i),18,muted,False,'mm')
for s in range(20,41,5):
 _,y=xy(0,s)
 txt(47,y,str(s),18,muted,False,'mm')
 for u in range(-15,26,5):
  x,y=xy(u,s)
  pen.ellipse((x-1,y-1,x+1,y+1),navy)
for i,addr in [('4008898','33-02'),('4008899','33-04')]:
 p=polys[i].centroid;x,y=xy(p.x,p.y)
 pen.ellipse((x-7,y-7,x+7,y+7),navy,'white',2)
 txt(x,y+31,addr,18,navy,True,'mm')
txt(82,677,'Metres south from 31 Ave and east of the 33 St axis',20,muted)
txt(774,218,'2022  /  City roadbed',25,teal,True)
txt(774,266,'At 25 m south, the mapped pavement extends',21)
txt(774,300,'from −5.32 to +5.33 m across 33 Street.',21)
txt(774,366,'1924  /  Apparent light band',25,rust,True)
txt(774,412,'The traced band spans about +5 to +15 m there.',21)
txt(774,446,'It contains the center of 33-02 and misses 33-04.',21)
txt(774,518,'Challenge  /  Move the band 2 m west',24,navy,True)
txt(774,566,'Both building centers now fall outside it.',21)
txt(774,600,'A single shift cannot establish the historical curb.',21)
txt(774,665,'Dark borders   Current outlines     •     Large dots   Centers',20,navy,True)
pen.line((52,718,1384,718),'#bccfcf',2)
txt(52,740,'NYC OTI   1924 orthomosaic, Roadbed 2022 and building footprints   /   CSCL segment 24511   •   Diagram rotated to street grid',18,muted)
txt(52,779,'ChronoNYC 4D     /     Private review     •     The building remains withheld for 1924.',18,muted)
img.save(D/'Street.png',optimize=True)

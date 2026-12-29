"""Build a phone-sized proof book from hash-matched browser captures."""
import argparse
import hashlib
from pathlib import Path
from io import BytesIO

import pymupdf
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from city_books import W, H, INK, RED, MUTED
import city_books as layout
from city_frames import REG,BASE,SOURCES,read,private_root
from city_cases import reviews
from qa_city_compare import PLACES,YEARS


CC = 'https://creativecommons.org/licenses/by/4.0/'
NYC_TERMS = 'https://www.nyc.gov/home/terms-of-use.page'
# These credits follow gap-audit.json and intervening.json, including the
# unusual spelling of NYP DOS in the 2001–02 catalog entry.
CREDITS = {1924:'NYC OTI', 1951:'NYC OTI · NYS DOS', 1996:'NYC OTI · NYC',
           2001:'NYP DOS', 2006:'NYS Orthoimagery Program',
           2008:'NYS Orthoimagery Program', 2024:'NYC OTI'}


def build(html,screens,out):
    private_root(out)
    doc=read(screens/'result.json')
    if (not doc['passed'] or doc['errors'] or
            doc['html']!=hashlib.sha256(html.read_bytes()).hexdigest()):
        raise ValueError('Use only the verified browser output')
    areas={r['code']:r for r in read(REG/'frame-sources.json')['windows']}
    maps={(r['code'],int(r['date'])):r['url'] for r in read(REG/'islands.json')
          if r['source']=='USGS Historical Topographic Map Collection'}
    studies=reviews()
    counts={(p['area'],p['year']):p for p in doc['tests'][1]['pairs']}
    if len(counts)!=56:
        raise ValueError('Need eight windows and seven years')
    buf=BytesIO()
    layout.c=c=Canvas(buf,pagesize=(W,H),invariant=1,pageCompression=1)
    c.setTitle('ChronoNYC 4D · Eight places in seven surveys')
    c.setAuthor('ChronoNYC 4D')
    text,link=layout.text,layout.link
    expected_links=[]
    def button(x,y,w,h,title,subtitle,url):
        c.setFillColor(HexColor('#DFEAE1'))
        c.roundRect(x,H-y-h,w,h,4,stroke=0,fill=1)
        text(title,y+6,11,'bold',INK,x+5,w-10)
        text(subtitle,y+22,10,'body',INK,x+5,w-10)
        link(url,x,y,w,h)

    def page(section,tag):
        c.setFillColor(HexColor('#f8f6ee'))
        c.rect(0,0,W,H,fill=1,stroke=0)
        if c.getPageNumber()==1:
            text('CHRONONYC  4D    /    '+section.upper(),15,10,'bold',RED,w=309)
        else:
            text('‹  All places',11,12,'bold',INK,w=94)
            c.linkRect('','index',(20,H-41,112,H),relative=0,thickness=0)
            text(section.upper(),13,10,'bold',RED,x=121,w=210)
        text(tag,14,11,'bold',RED,x=346,w=61)
        c.setStrokeColor(HexColor('#b5c5bb'))
        c.line(22,H-35,W-22,H-35)
    def img(file,x,top,size):
        raw=(screens/file).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=doc['screens'][file]:
            raise ValueError('Changed capture '+file)
        c.drawImage(ImageReader(BytesIO(raw)),x,H-top-size,width=size,height=size)
    page('Citywide research','R1 open')
    c.bookmarkPage('index')
    text('Eight places in seven surveys',48,27,'title')
    text('Tap a 2024 view to explore the surveys from 1924 onward.',86,13)
    for i,k in enumerate(PLACES[:8]):
        x=22+i%2*192
        top=117+(i//2)*108
        c.setFillColor(HexColor('#DFEAE1'))
        c.rect(x,H-top-100,184,100,stroke=0,fill=1)
        img(k+'-2024-3d.png',x,top,94)
        text(areas[k]['name'].split(' ·')[0],top+12,12,'bold',INK,x+100,81,n=3)
        text('Open  ›',top+74,11,'bold',MUTED,x+100,81)
        c.linkRect('',k,(x,H-top-100,x+184,H-top),relative=0,thickness=0)
    expected_links.append(8)
    text('HOW TO READ THESE PAGES',556,11,'bold',RED)
    text('Teal marks current records (C) and orange marks retired records (R). Numbers refer to saved rows. Live queries may reorder them. Dotted lines mark modern island boundaries. Survey years label mosaics. Shapes and heights may come from later records. Blank imagery cannot establish vacancy.',577,12.5,n=6)
    text('PRIVATE REVIEW    /    NYC OTI 2024 previews · CC BY 4.0 on study pages',691,10,'bold',MUTED)
    c.showPage()
    for k in PLACES[:8]:
        a=areas[k]
        c.bookmarkPage(k);c.addOutlineEntry(a['name'],k)
        for y in YEARS:
            record=counts[k,y]
            year='2001–02' if y==2001 else str(y)
            ident=k+'-'+str(y)
            c.bookmarkPage(ident);c.addOutlineEntry(year,ident,level=1)
            page(a['borough']+'    /    '+str(c.getPageNumber()-1).zfill(2),year)
            text(a['name'],42,21,'title')
            text('AERIAL    /    NORTH UP',78,10,'bold',RED)
            text('RECORDS    /    SAME EXTENT',78,10,'bold',RED,x=215,w=185)
            img(ident+'-aerial.png',22,97,184)
            img(ident+'-dated.png',214,97,184)
            text('3D    /    PROVISIONAL HEIGHTS',294,10,'bold',RED)
            img(ident+'-3d.png',22,314,235)
            text(str(record['count']),317,25,'title',INK,x=274,w=119)
            text('dated outlines',351,12,'body',MUTED,x=274,w=120)
            text(str(record['volumes']),380,25,'title',INK,x=274,w=119)
            text('volumes shown',414,12,'body',MUTED,x=274,w=120)
            f=a['frames'][str(y)]
            issue=('No aerial coverage.' if not f['coverage'] else
                'Partial coverage. Check for gaps.' if f['coverage']<1 else
                'Tilted view. No dated volumes.' if not record['volumes'] else
                'Tilted view. Check heights separately.')
            text(issue,445,12,'body',RED if f['coverage']<1 else MUTED,x=274,w=118,n=3)
            sheet_year={(1924,'SI9591'):1947,(1924,'BX0291'):1947,
                        (1951,'SI9591'):1955,(1951,'BX0291'):1956,
                        (1996,'SI9591'):1998,(1996,'BX0291'):1995}.get((y,k.split('-')[0]))
            if sheet_year:
                button(273,505,125,44,'Compare map',f'USGS · {sheet_year}',maps[k.split('-')[0],sheet_year])
            text(studies[k][str(y)],558,12.5,n=6)
            button(22,659,150,44,'Aerial source',CREDITS[y],BASE+SOURCES[y]+'/MapServer')
            button(176,659,70,44,'Current','Footprints',a['url'])
            button(250,659,70,44,'Retired','Footprints',a['retired_url'])
            terms=y in (2001,2006,2008)
            button(324,659,74,44,'Aerial','NYC terms' if terms else 'CC BY 4.0',NYC_TERMS if terms else CC)
            expected_links.append(5+bool(sheet_year))
            text('PRIVATE STUDY   /   R1 OPEN     ·     Aerials cropped, reduced and annotated',707,9,'bold',MUTED)
            c.showPage()
    c.save()
    with pymupdf.open(stream=buf.getvalue(),filetype='pdf') as pdf:
        pdf.rewrite_images(quality=87,bitonal=False)
        data=pdf.tobytes(deflate=True,garbage=4)
    with pymupdf.open(stream=data,filetype='pdf') as pdf:
        if len(pdf)!=57 or len(pdf.get_toc())!=64:
            raise ValueError('Page or outline count')
        for p in pdf:
            if len(p.get_image_info())!=(3 if p.number else 8):
                raise ValueError('Screenshot count')
            targets=[a['from'] for a in p.get_links()]
            if len(targets)!=expected_links[p.number]:
                raise ValueError('Missing links')
            if any(t.height<40 or any(t.intersects(other) for other in targets[:i])
                   for i,t in enumerate(targets)):
                raise ValueError('Small or overlapping tap target')
            if any(x<0 or y<0 or x2>W or y2>H for x,y,x2,y2,*_ in p.get_text('words')):
                raise ValueError('Page bounds')
            if p.get_pixmap(matrix=pymupdf.Matrix(.35,.35)).is_unicolor:
                raise ValueError('Empty render')
    if len(data)>63_000_000:
        raise ValueError('Split large review')
    out.write_bytes(data)
    print(len(data),hashlib.sha256(data).hexdigest())


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('html','screens','out'):
        ap.add_argument(name,type=Path)
    args=ap.parse_args()
    build(args.html,args.screens,args.out)

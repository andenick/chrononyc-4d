"""Make private mobile reading copies from a verified ChronoNYC atlas."""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
BOROS = {'MN':'Manhattan','BK':'Brooklyn','BX':'Bronx','QN':'Queens','SI':'Staten Island'}
INK, RED, MUTED = '#163B37', '#AC401D', '#425F59'
W, H = 420, 724
for key, face in [('body','Sans'),('bold','Sans-Bold'),('title','Serif')]:
    pdfmetrics.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/DejaVu'+face+'.ttf'))


def link(url,x,y,w,h):
    if not url.startswith('https://'):
        raise ValueError('Invalid source')
    c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)


def text(s,y,size=14,font='body',color=INK,x=22,w=376,n=1):
    lines = simpleSplit(s,font,size,w)
    while (len(lines)>n or any(pdfmetrics.stringWidth(t,font,size)>w+.1 for t in lines)) and size>8:
        size -= .5
        lines = simpleSplit(s,font,size,w)
    if len(lines)>n or any(pdfmetrics.stringWidth(t,font,size)>w+.1 for t in lines):
        raise ValueError('Overflow '+s)
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    for line in lines:
        c.drawString(x,H-y-size,line)
        y += size*1.32
    return y


def panel(x,y,w,h,src,url):
    c.setFillColor(HexColor('#D9E5DC'))
    c.rect(x,H-y-h,w,h,stroke=0,fill=1)
    if src:
        if not src.startswith('data:image/webp;base64,'):
            raise ValueError('Unexpected preview')
        img = ImageReader(BytesIO(b64decode(src.split(',')[1],validate=True)))
        c.drawImage(img,x,H-y-h,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
    link(url,x,y,w,h)


def header(section,title):
    c.setFillColor(HexColor('#F8F6EE'))
    c.rect(0,0,W,H,fill=1,stroke=0)
    text('CHRONONYC  4D     /     '+section.upper(),18,10,'bold',RED,w=320)
    text(str(c.getPageNumber()).zfill(2),18,10,'bold',RED,x=368,w=36)
    c.setStrokeColor(HexColor('#B8C8BC'))
    c.line(22,H-39,W-22,H-39)
    c.line(22,37,W-22,37)
    text('PRIVATE STUDY     /     R1 OPEN',696,9,'bold',MUTED)
    text('Tap an image to open its source',695,9,'body',MUTED,x=247,w=151)
    text(title,47,24,'title',n=2)


def area(r):
    header(r['borough']+'     /     '+r['code'],r['name'])
    for i,(year,a) in enumerate(r['years'].items()):
        x=22+192*(i%2)
        y=112+213*(i//2)
        note = '   MISSING' if not a['opaque'] else '   PARTIAL' if a['opaque']<1 else ''
        text(year+note,y,13,'bold',RED if note else INK,x,180)
        panel(x,y+20,184,184,a.get('src'),a['url'])
        if not a['opaque']:
            text('No image',y+100,14,'body',MUTED,x+55,115)
    text(r['note'],540,14,n=5)
    text(f"About 460 m wide. {r['share']:.1%} inside the modern area. Dates label mosaics.",
         640,10,'body',MUTED)
    text('NYC OTI  /  CC BY 4.0    ·    Reduced previews    ·    NYC Planning NTA 2020',
         660,9.5,'bold',MUTED)
    link('https://creativecommons.org/licenses/by/4.0/',22,656,198,24)
    link('https://data.cityofnewyork.us/d/9nt8-h7nd',256,656,142,24)
    c.showPage()


def item(r):
    date=('Edition ' if r['group']=='photos' else '')+r['date']
    header(BOROS.get(r['borough'],'Regional')+'     /     '+r['id'],r['title'])
    work=r.get('work','')
    if len(work)>58:
        work=work[:55].rsplit(' ',1)[0]+'…'
    text(date+'     /     '+work if work else date,113,11,'bold',RED)
    panel(22,135,376,271,r.get('src'),r['url'])
    if not r.get('src'):
        text('Preview withheld',224,21,'title',x=44)
        text('Source and rights review remains open. Tap for the catalog record.',268,14,x=44,w=318,n=3)
    y=text(r['observation'],417,14,n=4)
    text('LIMITS OF THIS READING',y+8,10,'bold',RED)
    y=text(r['limit'],y+25,13,n=4)
    credit=('' if r['group']=='modern' else r['author']+(' (publication credit, camera unknown)' if r['group']=='photos' else '')+'  ·  ')
    credit+=r['rights']+(' Reduced preview.' if r.get('src') else '')
    y=text(credit,max(598,y+6),10.5,'body',MUTED,n=4)
    if y>659:
        raise ValueError('Credit overflow '+r['id'])
    text('Source record   /   '+r['sha256'][:12],662,10,'bold',INK)
    link(r['url'],22,659,218,24)
    if r.get('license_url'):
        text('License',662,10,'bold',INK,x=352,w=48)
        link(r['license_url'],340,659,58,24)
    c.showPage()


def book(path,title,rows):
    global c
    c=Canvas(str(path),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('ChronoNYC 4D  /  '+title)
    c.setAuthor('ChronoNYC 4D')
    for i,r in enumerate(rows):
        label=r.get('name',r.get('title'))
        key='p'+str(i)
        c.bookmarkPage(key)
        c.addOutlineEntry(label,key)
        if 'years' in r:
            area(r)
        else:
            item(r)
    c.save()
    with pymupdf.open(path) as document:
        document.rewrite_images(quality=91,bitonal=False)
        output=document.tobytes(garbage=4,deflate=True)
    if len(output)>63_000_000:
        raise ValueError('Split large PDF')
    path.write_bytes(output)
    print(path.name,len(rows),path.stat().st_size,flush=True)


def build(html,out):
    out=out.resolve()
    if out.is_relative_to(ROOT):
        raise ValueError('Choose a private directory outside the checkout')
    out.mkdir(exist_ok=True,parents=True)
    raw=html.read_bytes()
    report=json.loads((ROOT/'research/citywide/qa-full.json').read_text())
    if not report['passed'] or sha256(raw).hexdigest()!=report['html_sha256']:
        raise ValueError('Use only the exact fully tested atlas')
    data=json.loads(raw.decode().split('<script id="payload" type="application/json">')[1].split('</script>')[0])
    # Expand file slugs for printed headings. Keep the catalog titles in the source data.
    for row in data['items']:
        row['title']={'mod-23-2':'Astoria, 33rd Street and 31st Avenue',
                      'mod-33-11':'31–41 Union Square West, September 2014'}.get(row['id'],row['title'])
    lookup={r.get('code',r.get('id')):r for r in data['areas']+data['items']}
    guide=['ph-ny46','mid-006','mod-23-2','QN0191','BK1602','BX0101','MN0401','SI0291']
    book(out/'Field-guide.pdf','Five boroughs',[lookup[k] for k in guide])
    for code,name in [('NYC','Regional'),*BOROS.items()]:
        rows=sorted((r for r in data['areas'] if r['borough']==name),key=lambda r:r['name'])
        rows.extend(r for r in data['items'] if r['borough']==code)
        book(out/(name.replace(' ','-')+'.pdf'),name,rows)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.html,args.output)

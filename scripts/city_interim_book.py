"""A mobile comparison book of the intermediate survey dates and the recent reference."""
from pathlib import Path
import argparse
import hashlib
import json
from io import BytesIO

import pymupdf
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

import city_books as layout
from city_books import W,H,RED,INK,MUTED
from city_frames import read,REG,private_root,aerial
from city_review_index import interim
from city_model import wire,digest


def publish(stage,out):
    private_root(out)
    data=read(stage/'payload.json')
    notes=interim()
    records=sorted((r for r in read(REG/'frame-sources.json')['windows'] if r['kind']=='sample'),
                   key=lambda r:(r['borough'],r['name']))
    stream=BytesIO()
    layout.c=c=Canvas(stream,pagesize=(W,H),invariant=1,pageCompression=1)
    c.setTitle('ChronoNYC 4D · 262 neighborhoods and planning areas')
    c.setAuthor('ChronoNYC 4D')
    previous=None
    for rec in records:
        key=rec['code']
        r=data[key]
        if digest(wire([r[k] for k in ('roofs','frames','outline','note')]).encode())!=rec['payload_sha256']:
            raise ValueError('Changed preview '+key)
        c.bookmarkPage(key)
        if rec['borough']!=previous:
            previous=rec['borough']
            c.addOutlineEntry(previous,key)
        c.addOutlineEntry(rec['name'],key,level=1)
        layout.header(previous+'    /    '+key,rec['name'])
        for i,y in enumerate([2001,2006,2008,2024]):
            x=22+(i%2)*192
            top=109+(i//2)*207
            f=r['frames'][str(y)]
            title='2001–02' if y==2001 else str(y)
            if f['white']>=.999:
                title+='   /   BLANK'
            elif f['white']>=.04:
                title+='   /   WHITE AREAS'
            elif f['coverage']<1:
                title+='   /   CHECK GAPS'
            layout.text(title,top,12,'bold',RED if '/' in title else INK,x,182)
            _,url=aerial(stage,stage,16,y,rec['left']//256,rec['top']//256)
            ok=f['white']<.999 and f['coverage']>0
            src='data:image/webp;base64,'+f['src'] if ok else None
            layout.panel(x,top+19,184,184,src,url)
            if not ok:layout.text('No usable image',top+100,13,'bold',MUTED,x+28,145)
        layout.text('READING THE FIRST THREE SURVEYS',532,10,'bold',RED)
        layout.text(notes[key],553,13,n=5)
        layout.text(f"{rec['share']:.1%} inside this modern planning area. The 2024 frame is a later reference.",
                    639,10,'body',MUTED)
        layout.text('NYP DOS and NYS Orthoimagery Program · NYC OTI   /   Reduced images',
                    652,9,'bold',MUTED)
        layout.text('2001–08  /  NYC terms',669,10,'bold',RED,x=22,w=183)
        layout.text('2024  /  CC BY 4.0',669,10,'bold',RED,x=214,w=183)
        layout.link('https://www.nyc.gov/home/terms-of-use.page',22,663,183,23)
        layout.link('https://creativecommons.org/licenses/by/4.0/',214,663,183,23)
        c.showPage()
    c.save()
    with pymupdf.open(stream=stream.getvalue(),filetype='pdf') as doc:
        doc.rewrite_images(quality=85,bitonal=False)
        body=doc.tobytes(garbage=4,deflate=True)
    with pymupdf.open(stream=body,filetype='pdf') as doc:
        if len(doc)!=262 or len(doc.get_toc())!=267:
            raise ValueError('Check page count and outline')
        for page,rec in zip(doc,records,strict=True):
            expected=3 if rec['code']=='MN1191' else 4
            if (len(page.get_image_info())!=expected or len(page.get_links())!=6 or
                    rec['code'] not in page.get_text() or
                    page.get_pixmap(matrix=pymupdf.Matrix(.32,.32)).is_unicolor or
                    any(x<0 or x2>W or y<0 or y2>H for x,y,x2,y2,*_ in page.get_text('words'))):
                raise ValueError('Inspect '+rec['code'])
    if len(body)>63_000_000:
        raise ValueError('Split large book')
    out.write_bytes(body)
    print(len(records),len(body),hashlib.sha256(body).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    publish(args.stage,args.out)

"""Make a private linked survey book and ledger from verified browser captures."""
from pathlib import Path
from io import BytesIO
import argparse
import csv
import json
import pymupdf
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
import city_books as layout
from city_books import INK, MUTED, RED, link, text
from city_frames import REG, YEARS, read, digest, private_root
from city_field_recover import PAYLOAD_SHA256
from city_phase_sources import AREAS, DATES, WHEN, TERMS
from city_phases import comparisons
from city_scene_books import BY, AGENCIES

W,STEP=468,265
H=132+7*STEP+88
PAPER,ACCENT='#F8F6EE','#DDEBDF'
CREDITS={**AGENCIES, **{y:'New York State Orthoimagery Program' for y in DATES}, 2022:'NYC OTI'}
PLATES=[
    ('BK1061',1996,'Ball fields under houses',
     'Nine recent shapes crossed two diamonds and the grass between them. Withholding the blocks reveals the playing surface. This cannot date the surrounding housing.'),
    ('MN0902',2012,'Two wings in progress',
     'Two curved bands have appeared at the former running track. The modern wing traces remain in plan. The low connector and all three heights are withheld.'),
    ('BX0491',2024,'A track above parking',
     'The register puts a garage here. The oval and courts fit inside it. The aerial now covers just the upper surface. The deck elevation remains unknown.'),
    ('QN0707',2012,'Parking on the roof',
     'A building filing describes rooftop parking. The registered shape may include parts removed in phases. The projected rows test its plausibility at a reported height of 1.52 m.'),
    ('QN8081',1951,'Aircraft beneath the arms',
     'The later pair of passenger arms crosses apparent aircraft positions. Both the merged terminal shape and the tower inside the road loop are withheld. Earlier structures remain unresolved.'),
    ('QN8381',2006,'A terminal in stages',
     'The full wedge used to cover irregular ground. A modern reference outline remains, without a raised roof. Work on part of the terminal does not establish the rest.')
]


def jump(c,key,x,y,w,h):
    c.linkRect('',key,(x,layout.H-y-h,x+w,layout.H-y),relative=0,thickness=0)


def page(c, key, title, h):
    layout.c,layout.W,layout.H=c,W,h
    c.setPageSize((W,h))
    c.bookmarkPage(key,fit='FitH',top=h)
    c.addOutlineEntry(title,key)
    c.setFillColor(HexColor(PAPER))
    c.rect(0,0,W,h,fill=1,stroke=0)
    if key.startswith('short'):
        text('1924–2024',18,11,'bold',RED,w=84)
    elif key!='start':
        text('‹   INDEX',18,11,'bold',RED,w=90)
        jump(c,'start',16,6,90,37)
    text('CHRONONYC  4D     /     PRIVATE  STUDY',18,11,'bold',MUTED,x=108,w=275)
    text(f"{c.getPageNumber():02d}",18,11,'bold',RED,x=424,w=32)


def picture(c,data,x,y,w,panel=None):
    c.saveState()
    if panel is not None:
        path=c.beginPath()
        path.rect(x,layout.H-y-w,w,w)
        c.clipPath(path,stroke=0)
    c.drawImage(ImageReader(BytesIO(data)),x-(panel or 0)*w,layout.H-y-w,3*w,w)
    c.restoreState()


def first_page(c,areas,media):
    page(c,'start','New York in fourteen surveys',1088)
    text('New York from above',43,32,'title',INK,w=425)
    text('Fourteen surveys, 1924–2024',89,18,'bold',INK,w=425)
    for i,title in enumerate(('AERIAL','EARLIER MODEL','REVISED MODEL')):
        x=18+i*144
        picture(c,media['BX0491',2024,i==1],x,131,144,0 if not i else 2)
        text(title,282,11,'bold',RED,x=x,w=140)
    text('In the Bronx, a running track disappeared under a solid roof in the model. The field sits over a probable garage deck. See the evidence and five other changes.',314,15,'body',INK,w=426,n=4)
    c.setFillColor(HexColor(INK))
    c.rect(18,layout.H-439,432,44,fill=1,stroke=0)
    text('View six comparisons    ›',406,16,'bold',PAPER,w=400,x=34)
    jump(c,'checks0',18,395,432,44)
    text('Jump to a place and period',460,19,'bold',INK,w=400)
    text('Tap a year range. Each page compares seven surveys.',490,13,'body',MUTED,w=430)
    for j,code in enumerate(AREAS):
        top=524+30*j
        if j%2==0:
            c.setFillColor(HexColor(ACCENT))
            c.rect(18,layout.H-top-30,432,30,fill=1,stroke=0)
        text(areas[code]['name'],top+6,13,'bold',INK,x=23,w=236)
        for k,label in enumerate(('1924–2010','2012–2024')):
            x=268+k*91
            text(label,top+6,12.5,'bold',RED,x=x,w=86)
            jump(c,code+str(k),x-5,top,90,30)
    text('Sample windows across five boroughs. Every historical decision remains open. Use the source links to test the interpretations.',1020,13,'body',MUTED,w=425,n=3)
    c.showPage()


def plates(c,areas,items,media,standalone=False):
    for page_id in range(3):
        page(c,('short' if standalone else 'checks')+str(page_id),'Before and after · '+str(page_id+1),812)
        text('What changed in the model?',44,23,'title',INK,w=420)
        for j in range(2):
            code,date,title,reading=PLATES[2*page_id+j]
            t=88+j*332
            text(title,t,18,'bold',INK,w=416)
            text(f"{date}   /   {areas[code]['name']}"+('' if standalone else '    ›'),t+29,13,'bold',RED,w=427)
            if not standalone:
                jump(c,code+str(int(date>=2012)),16,t+24,435,31)
            for k,label in enumerate(('AERIAL','BEFORE REVIEW','DATED VIEW')):
                x=18+k*144
                picture(c,media[code,date,k==1],x,t+55,144,0 if k==0 else 2)
                text(label,t+204,11,'bold',RED,x=x,w=141)
                link(items[code,date]['sources'][(2,0,1)[k]],x,t+55,144,144)
            text(reading,t+228,14,'body',INK,w=426,n=5)
        footer(c,749)
        c.showPage()


def footer(c,y):
    text('NYC OTI · NYS DOS · NYC · NYP DOS · NYS Orthoimagery Program',y,11.5,'body',MUTED,w=425)
    text('Reduced, annotated comparisons. Tap a credit below for terms.',y+16,11.5,'body',MUTED,w=425)
    text('2001–22   /   NYC terms',y+33,12,'bold',RED,w=186)
    text('Other dates   /   CC BY 4.0',y+33,12,'bold',RED,x=228,w=215)
    link(TERMS,18,y+29,183,26)
    link(BY,220,y+29,222,26)


def survey(c,area,part,items,media):
    code=area['code']
    period=['1924–2010','2012–2024']
    page(c,code+str(part),area['name']+' · '+period[part],H)
    text(area['name'],40,23,'title',INK,w=428)
    text(f"{period[part]}   /   {area['borough']}   /   {round(area['width_m'])} m",77,13,'bold',INK,w=283)
    text('See '+period[1-part]+'   ›',77,13,'bold',RED,x=307,w=146)
    jump(c,code+str(1-part),298,68,155,34)
    for j,title in enumerate(('AERIAL    /    N UP','DATED PLAN','3D    /    CANDIDATES')):
        text(title,105,11,'bold',RED,x=18+144*j,w=141)
    for j,y in enumerate(sorted(YEARS+DATES)[part*7:(part+1)*7]):
        t=132+STEP*j
        row=items[code,y]
        text('2001–02' if y==2001 else str(y),t,14,'bold',INK,x=18,w=74)
        text(f"{row['outlines']} outlines   /   {row['volumes']} volumes",t+1,11,'bold',MUTED,x=99,w=173)
        flag=row['warning'].removesuffix(' · 0 volumes') or ('Revised view' if 'before_sha256' in row else '')
        text(flag,t+1,11,'bold',RED,x=278,w=174)
        picture(c,media[code,y,False],18,t+22,144)
        for k,target in enumerate((2,0,1)):
            link(row['sources'][target],18+144*k,t+22,144,144)
        bottom=text(row['reading'],t+169,13.5,'body',INK,x=18,w=432,n=5)
        if bottom>t+262:
            raise ValueError('Row overflow')
    text('Tap images for the aerial service, current footprints or retired records.',H-83,12,'bold',INK,w=426)
    footer(c,H-63)
    c.showPage()


def build(stage,shots,out):
    out=private_root(out)
    out.mkdir(parents=True,exist_ok=True)
    report=read(shots/'report.json')
    pin=read(REG/'phase-views.json')
    if (report!=pin or not report['passed'] or report['errors'] or report['draft']
            or report['sources']!=digest((REG/'phase-sources.json').read_bytes())
            or report['html']!=read(REG/'phase-sweep.json')['html']
            or digest((stage/'payload.json').read_bytes())!=PAYLOAD_SHA256
            or (stage/'manifest.json').read_bytes()!=(REG/'frame-sources.json').read_bytes()):
        raise ValueError('Require matching captures, reader, sources and QA stage')
    areas=read(stage/'payload.json')
    media,items,rows={},{},[]
    for code in AREAS:
        area=areas[code]
        for y,r in zip(YEARS+DATES,report['captures'][code],strict=True):
            d=comparisons(code,area['roofs'],y)
            if r['year']!=y or (r['outlines'],r['volumes'])!=(d['outlines'],d['volumes']):
                raise ValueError('Check model counts')
            if r['sources'][:2]!=[area['url'],area['retired_url']] or not r['sources'][2].endswith('MapServer'):
                raise ValueError('Check source links')
            items[code,y]=r
            for before in [False,True] if 'before_sha256' in r else [False]:
                strip=(shots/(f'{code}-{y}'+('-before' if before else '')+'.jpg')).read_bytes()
                if digest(strip)!=r['before_sha256' if before else 'sha256']:
                    raise ValueError('Capture changed')
                media[code,y,before]=strip
            rows.append(dict(code=code,area=area['name'],borough=area['borough'],
                edition='2001–02' if y==2001 else str(y),catalog_when=WHEN.get(y,'See source'),
                review=r['reading'],warning=r['warning'],**d,approved=False,
                replay=f'#{code}/{y}/orbit/dated',original=f'#{code}/{y}/orbit/raw',credit=CREDITS[y],
                aerial=r['sources'][2],current=r['sources'][0],retired=r['sources'][1],
                sources=' '.join(r['sources'][3:]),strip=r['sha256'],before=r.get('before_sha256','')))
    if len(items)!=224 or len(media)!=256:
        raise ValueError('Expected 224 comparisons and 32 earlier views')
    rl_config.useA85=0
    buf=BytesIO()
    c=Canvas(buf,pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('New York from above · Fourteen surveys, 1924–2024')
    c.setAuthor('ChronoNYC 4D')
    first_page(c,areas,media)
    plates(c,areas,items,media)
    for code in AREAS:
        for part in range(2):
            survey(c,areas[code],part,items,media)
    c.save()
    raw=buf.getvalue()
    (out/'New-York-from-Above.pdf').write_bytes(raw)
    csv_path=out/'Fourteen-surveys.csv'
    with csv_path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    receipt=dict(html=report['html'],pdf=digest(raw),ledger=digest(csv_path.read_bytes()),
                 approved=False,public_export=False,pages=[])
    with pymupdf.open(stream=raw,filetype='pdf') as pdf:
        if len(pdf)!=36 or len(pdf.get_toc())!=36:
            raise ValueError('Check index')
        for i,p in enumerate(pdf):
            links=p.get_links()
            images=p.get_image_info()
            if len(links)!=(33 if i==0 else 11 if i<4 else 25) or len(images)!=(3 if i==0 else 6 if i<4 else 7):
                raise ValueError((i,len(links),len(images)))
            targets=[]
            for annotation in links:
                if annotation.get('uri','').startswith('https://'):
                    continue
                page_id=annotation['page']
                targets.append(int(page_id) if isinstance(page_id,str) else page_id+1)
            if i==0:
                expected=[2,*range(5,37)]
            elif i<4:
                expected=[1]+[5+2*AREAS.index(k)+int(y>=2012) for k,y,*_ in PLATES[(i-1)*2:i*2]]
            else:
                expected=[1,(i^1)+1]
            if targets!=expected:
                raise ValueError(('Check navigation',i,targets,expected))
            for w in p.get_text('words'):
                if not p.rect.contains(pymupdf.Rect(w[:4])):
                    raise ValueError(('Page overflow',i,w))
            m=p.get_pixmap()
            receipt['pages'].append(dict(page=i+1,images=len(images),links=len(links),pixels=digest(m.samples)))
            if i in (0,1,2,3,4,7,13,27):
                m.save(out/f'page-{i+1}.png')
    short=BytesIO()
    c=Canvas(short,pagesize=(W,812),pageCompression=1,invariant=1)
    c.setTitle('ChronoNYC 4D · Six comparisons')
    c.setAuthor('ChronoNYC 4D')
    plates(c,areas,items,media,standalone=True)
    c.save()
    with pymupdf.open(stream=short.getvalue(),filetype='pdf') as brief:
        if len(brief)!=3 or any(len(p.get_links())!=8 or len(p.get_image_info())!=6 for p in brief):
            raise ValueError('Check mobile excerpt')
        for i,p in enumerate(brief):
            p.get_pixmap().save(out/f'brief-{i+1}.png')
    receipt['short_pdf']=digest(short.getvalue())
    (out/'Six-comparisons.pdf').write_bytes(short.getvalue())
    (out/'book.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(len(raw),receipt['pdf'],flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('stage','shots','out'):
        cli.add_argument(key,type=Path)
    build(**vars(cli.parse_args()))

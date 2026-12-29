"""Build private mobile reading copies from the registered survey browser strips."""
import argparse
import csv
import json
from io import BytesIO
from pathlib import Path

import pymupdf
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

import city_books as layout
from city_books import INK, MUTED, RED, link, text
from city_frames import REG, digest, private_root, read
from city_survey import observations

W,H=432,788
PAPER,TINT='#F8F6EE','#DCEBE1'
PILOTS=('union_square','astoria_33_31','charlotte_st','eastern_pkwy')
BORO=('Manhattan','Queens','Bronx','Brooklyn','Staten Island')


def bar(x,y,w,h,color):
    c=layout.c
    c.setFillColor(HexColor(color))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)


def jump(key,x,y,w,h):
    layout.c.linkRect('',key,(x,H-y-h,x+w,H-y),relative=0,thickness=0)


def tile(pic,panel,x,y,w):
    c=layout.c
    c.saveState()
    path=c.beginPath()
    path.rect(x,H-y-w,w,w)
    c.clipPath(path,stroke=0)
    c.drawImage(pic,x-panel*w,H-y-w,5*w,w)
    c.restoreState()


def page(key,title,label):
    c=layout.c
    c.bookmarkPage(key,fit='FitH',top=H)
    c.addOutlineEntry(title,key)
    bar(0,0,W,H,PAPER)
    text(label,16,11,'bold',RED,x=20,w=354)
    text(f'{c.getPageNumber():03d}',16,11,'bold',MUTED,x=386,w=32)
    bar(20,40,392,1,'#B9CEC3')


def cover(rows,media,short):
    page('home','ChronoNYC 4D','CHRONONYC  4D     /     PRIVATE  STUDY')
    text('New York on the map',52,31,'title',w=398,x=20)
    text('USGS maps of 1891 and 1898 beside the 1924 aerial mosaic',99,13,'bold',MUTED,w=392,x=20)
    pic=media['union_square']
    for j,title in enumerate(('EARLY MAP','1924 AERIAL','3D CANDIDATES')):
        x=20+j*132
        tile(pic,(0,2,4)[j],x,135,128)
        text(title,272,11,'bold',RED,x,126)
    jump('union_square',20,132,392,158)
    text('At Union Square, compare the open space inside the box with the pale oval seen from above. The white stripe cuts across the scan. It cannot locate a street.',302,14,'body',INK,20,392,4)
    text('Open a pilot study',393,19,'bold',INK,20,392)
    for j,code in enumerate(PILOTS):
        y=432+j*39
        bar(20,y,392,36,INK)
        text(rows[code]['place'],y+8,14,'bold',PAPER,31,270)
        text(rows[code]['borough']+'  ›',y+9,12,'bold',TINT,309,99)
        jump(code,20,y,392,36)
    if short:
        text('How to read the panels',607,17,'bold',INK,20,392)
        text('The top pair covers the same ground. The lower row shows twice the map width, register outlines and a tilted model. Tap the source names to inspect the scans. Heights and building dates remain unverified.',645,14,'body',MUTED,20,392,6)
    else:
        text('Explore all 270 study windows',603,17,'bold',INK,20,392)
        for j,b in enumerate(BORO):
            x,y=20+200*(j%2),639+37*(j//2)
            bar(x,y,192,33,TINT)
            text(b+'   /   '+str(sum(r['borough']==b for r in rows.values()))+'   ›',y+8,12,'bold',INK,x+9,174)
            jump('b'+str(j)+'-0',x,y,192,33)
        text('Five boroughs    /    Historical review remains open',759,11,'bold',MUTED,20,392)
    layout.c.showPage()


def contents(j,codes,i,count,rows):
    name=BORO[j]
    page(f'b{j}-{i}',name+f'   {i+1} / {count}','‹   HOME      /      BROWSE THE CITY')
    jump('home',16,2,127,37)
    text(name,52,29,'title',INK,20,295)
    text(f'{i+1}  of  {count}',62,14,'bold',MUTED,338,77)
    text('Tap a place for its map, aerial and model.',99,13,'body',MUTED,20,392)
    for k,code in enumerate(codes):
        y=133+k*32
        if not k%2:
            bar(20,y,392,32,TINT)
        text(rows[code]['place'],y+7,13,'bold',INK,26,301)
        text('Pilot' if code in PILOTS else code,y+9,11,'bold',RED,336,73)
        jump(code,20,y,392,32)
    if i:
        text('‹   Previous places',740,14,'bold',RED,x=20,w=175)
        jump(f'b{j}-{i-1}',20,726,170,48)
    if i+1<count:
        text('More places    ›',740,14,'bold',RED,x=269,w=145)
        jump(f'b{j}-{i+1}',262,726,151,48)
    layout.c.showPage()


def study(code,row,cap,pic,parts,sheets,back):
    name=row['place']
    page(code,name,'‹   HOME     /     '+row['borough'].upper()+'     /     '+code)
    jump('home',15,2,75,37)
    if back:
        jump(back,91,2,280,37)
    text(name,46,23,'title',INK,20,392,2)
    years=sorted({str(sheets[k]['year']) for k in parts if parts[k]['inside']})
    text('USGS    /    '+' + '.join(years),111,12,'bold',RED,20,191)
    missing=row['coverage']=='missing'
    text('1924    /    '+('NO COVERAGE' if missing else 'AERIAL'),111,12,'bold',RED,220,191)
    for panel,x,y,w in [(1,20,133,192),(2,220,133,192),(0,20,356,128),(3,152,356,128),(4,284,356,128)]:
        tile(pic,panel,x,y,w)
    if missing:
        text('No aerial',219,15,'bold',PAPER,271,124)
    else:
        link(row['central_tile'],220,133,192,192)
    for j,label in enumerate(('WIDER MAP',str(cap['plans'])+' OUTLINES',str(cap['volumes'])+' VOLUMES')):
        text(label,334,11,'bold',MUTED,20+j*132,128)
    link(row['current_source'],152,356,128,128)
    link(row['retired_source'],284,356,128,128)
    text(f"{row['width_m']} m across   /   Top pair faces north   /   Tilted 3D below",492,11,'bold',MUTED,20,392)
    text(cap['note'],518,14,'body',INK,20,392,5)
    warn=cap['warning'] or ('Two sheets meet inside the comparison area.' if sum(bool(p['inside']) for p in parts.values())>1 else
                            'Apparent shifts may include survey and registration error.')
    text(warn,616,11.5,'bold',RED,20,392)
    bar(20,644,392,1,'#B9CEC3')
    text('USGS  /  1:62,500  /  Public domain in the US. Tap a sheet.',653,11,'bold',MUTED,20,392)
    for i,key in enumerate(sorted(parts,key=lambda k:not parts[k]['inside'])):
        s=sheets[key]
        label=s['title']+' '+str(s['year'])+'   ·   surveyed '+s['survey']+('' if parts[key]['inside'] else '   ·   wider view only')
        text(label+'  ›',674+16*i,11,'body',RED,20,392)
        link(s['url'],20,672+16*i,392,16)
    text('NYC OTI   /   CC BY 4.0',746,10,'bold',RED,20,142)
    link(row['terms'],20,740,142,20)
    text('Adapted views   /   NYC building registers',746,10,'bold',MUTED,163,247)
    text('Private study   ·   Candidates only   ·   Historical review open',764,10,'body',MUTED,20,392)
    layout.c.showPage()


def book(out,short,rows,media,caps,meta):
    buf=BytesIO()
    layout.W,layout.H=W,H
    c=layout.c=Canvas(buf,pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('ChronoNYC 4D · New York on the map')
    c.setAuthor('ChronoNYC 4D')
    cover(rows,media,short)
    back={}
    if not short:
        for j,b in enumerate(BORO):
            places=sorted((k for k in rows if rows[k]['borough']==b),key=lambda k:rows[k]['place'])
            for start in range(0,len(places),18):
                group=places[start:start+18]
                contents(j,group,start//18,(len(places)+17)//18,rows)
                back.update({code:f'b{j}-{start//18}' for code in group})
    codes=PILOTS if short else list(back)
    pages={}
    for code in codes:
        pages[c.getPageNumber()-1]=code
        study(code,rows[code],caps[code],media[code],meta['frames'][code]['parts'],meta['sheets'],back.get(code))
    c.save()
    raw=buf.getvalue()
    if len(codes)!=(4 if short else 270) or len(raw)>=64_000_000:
        raise ValueError('Check PDF coverage or size')
    receipt=dict(sha256=digest(raw),size=len(raw),pages=[])
    with pymupdf.open(stream=raw,filetype='pdf') as doc:
        reached=set()
        for i,p in enumerate(doc):
            code=pages.get(i)
            links=p.get_links()
            refs=set()
            for l in links:
                if l.get('uri','').startswith('https://'):
                    refs.add(l['uri'])
                else:
                    v=l['page']
                    index=int(v)-1 if isinstance(v,str) else v
                    if not 0<=index<len(doc):
                        raise ValueError('Broken link')
                    reached.add(index)
            if code and (not set(caps[code]['refs'])<=refs or len(p.get_image_info())!=5):
                raise ValueError('Check panels '+code)
            for word in p.get_text('words'):
                if not p.rect.contains(pymupdf.Rect(word[:4])):
                    raise ValueError('Overflow '+str(word))
            pix=p.get_pixmap()
            if short or code in ('QN8492','MN0401','SI9591-2') or (i==1 and not short):
                pix.save(out/('brief' if short else 'long')/f'{code or i}.png')
            receipt['pages'].append(dict(code=code,links=len(links),raster=digest(pix.samples)))
        if reached!=set(range(len(doc))) or len(doc.get_toc())!=len(doc):
            raise ValueError('Check navigation')
    (out/('Four-pilots.pdf' if short else 'New-York-on-the-map.pdf')).write_bytes(raw)
    print(len(receipt['pages']),len(raw),flush=True)
    return receipt


def build(ledger,shots,out):
    rl_config.useA85=0
    out,shots=map(private_root,(out,shots))
    for k in ('brief','long'):
        (out/k).mkdir(exist_ok=True,parents=True)
    with ledger.open(encoding='utf-8-sig') as f:
        rows={r['id'].split('/')[0]:r for r in csv.DictReader(f) if r['aerial']=='1924'}
    meta=read(REG/'early-sources.json')
    frames={r['code']:r for r in read(REG/'frame-sources.json')['windows']}
    rep=read(shots/'report.json')
    if (not rep['passed'] or rep['draft'] or rep['errors'] or rep!=read(REG/'early-views.json')
            or rep['sources']!=digest((REG/'early-sources.json').read_bytes())
            or set(rows)!=set(frames) or set(rep['captures'])!=set(rows)):
        raise ValueError('Unverified inputs')
    caps=rep['captures']
    media={}
    notes=observations()
    for code,r in rows.items():
        cap=caps[code]
        frame=frames[code]
        img=(shots/(code+'.jpg')).read_bytes()
        if (cap['sha256']!=digest(img) or cap['note']!=notes[code] or r['place']!=frame['name']
                or r['current_source']!=frame['url'] or r['retired_source']!=frame['retired_url']
                or cap['plans']!=int(r['outlines']) or cap['volumes']!=int(r['volumes'])):
            raise ValueError('Inconsistent record '+code)
        media[code]=ImageReader(BytesIO(img))
        r['width_m']=round(frame['width_m'])
        parts=meta['frames'][code]['parts']
        focus=[k for k in parts if parts[k]['inside']]
        tile=f"{r['aerial_service']}/tile/{frame['z']}/{(frame['top']+frame['size']//2)//256}/{(frame['left']+frame['size']//2)//256}"
        if tile not in r['tile_sources'].split():
            raise ValueError('Missing central source tile')
        r.update(central_tile=tile,map_reading=notes[code],years=' / '.join(str(meta['sheets'][k]['year']) for k in focus),
                 sheets=' '.join(focus),wider_only=' '.join(k for k in parts if k not in focus),
                 map_sources=' '.join(cap['refs']),capture_sha256=cap['sha256'],
                 survey='#'+code+'/1924/survey/dated',map_credit='USGS · Public domain in the US · cropped and reprojected')
    target=out/'Early-map-review.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        dst=csv.DictWriter(f,fieldnames=list(next(iter(rows.values()))))
        dst.writeheader()
        dst.writerows(rows.values())
    report=dict(html=rep['html'],ledger=digest(target.read_bytes()))
    for short in (True,False):
        report['pilots' if short else 'city']=book(out,short,rows,media,caps,meta)
    (out/'survey-book.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ('ledger','shots','out'):
        cli.add_argument(k,type=Path)
    build(**vars(cli.parse_args()))

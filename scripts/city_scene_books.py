"""Build one privately linked seven-date visual review per planning area, split by borough."""
from pathlib import Path
from io import BytesIO
from base64 import b64decode
from collections import Counter
import argparse
import csv
import json

from PIL import Image, ImageChops, ImageStat
from reportlab import rl_config
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

import city_books as layout
from city_frames import REG, YEARS, SOURCES, BASE, read, digest, private_root
from city_field import observations, check, corrected_counts
from city_review_index import entries

W, H = 528, 1918
PHOTO = 164
STEP = 241
INK, MUTED, RED = layout.INK, layout.MUTED, layout.RED
AGENCIES = {1924:'NYC OTI',1951:'NYC OTI · NYS DOS',1996:'NYC OTI · NYC',2001:'NYP DOS',
            2006:'NYS Orthoimagery Program',2008:'NYS Orthoimagery Program',2024:'NYC OTI'}
TERMS='https://www.nyc.gov/home/terms-of-use.page'
BY='https://creativecommons.org/licenses/by/4.0/'


def dimensions(area, y):
    return f"{BASE}{SOURCES[y]}/MapServer/tile/16/{area['top']//256}/{area['left']//256}"


def image_error(im, frame):
    side = im.height
    raw = Image.new('RGB',(256,256),'#203835')
    if 'src' in frame and frame['white'] < .999:
        with Image.open(BytesIO(b64decode(frame['src'],validate=True))) as src:
            rgba = src.convert('RGBA')
            raw.paste(rgba,(0,0),rgba)
    reference = raw.resize((side,side),Image.Resampling.BILINEAR)
    difference = ImageChops.difference(reference,im.crop((0,0,side,side)))
    return round(sum(ImageStat.Stat(difference).mean)/3,4)


def verify_capture(record, data, entry, frame):
    raw = check(data,record['sha256'])
    if any(entry[k]!=record[k] for k in ('outlines','volumes')):
        raise ValueError('Different ledger count '+entry['id'])
    if record['calls'] != (2 if record['volumes'] else 1) or record['zoom']!=.735:
        raise ValueError('Unexpected view settings')
    with Image.open(BytesIO(raw)) as screen:
        if screen.size != (960,320):
            raise ValueError('Camera strip size')
        delta = image_error(screen,frame)
        if delta>9:
            raise ValueError(f"Aerial mismatch {entry['id']} {delta}")
        out = BytesIO()
        screen.resize((3*244,244),Image.Resampling.LANCZOS).save(out,'JPEG',quality=82,optimize=True)
    return out.getvalue(), delta


def page(canvas, area, index, count, rows):
    layout.c, layout.W, layout.H = canvas,W,H
    text,link=layout.text,layout.link
    code=area['code']
    canvas.bookmarkPage(code)
    canvas.addOutlineEntry(area['name'],code)
    canvas.setFillColor(HexColor('#f8f6ee'))
    canvas.rect(0,0,W,H,fill=1,stroke=0)
    text('CHRONONYC 4D    /    '+area['borough'].upper()+'    /    '+code,15,12,'bold',RED,w=395)
    text(f'{index:02d}   /   {count:02d}',15,12,'bold',RED,x=435,w=79)
    text(area['name'],37,25,'title',INK,x=22,w=W-44,n=2)
    text(f"{area['share']:.1%} inside this modern area. Aerials cover about {round(area['width_m'])} m.",102,
         13,'body',MUTED,w=W-44)
    for j,label in enumerate(('AERIAL    /    NORTH UP','DATED OUTLINES','3D   /   REPORTED HEIGHTS')):
        text(label,128,10.4,'bold',RED,x=18+PHOTO*j,w=PHOTO-8)
    for i,(date,reading,photo,result) in enumerate(rows):
        top=148+STEP*i
        year='2001–02' if date==2001 else str(date)
        text(year,top,13,'bold',INK,x=18,w=79)
        text(f"{result['outlines']} outlines  /  {result['volumes']} volumes",top,12,'bold',MUTED,x=106,w=205)
        if result['warning']:
            text(result['warning'],top,11,'bold',RED,x=312,w=198)
        x,y = 18,top+21
        canvas.drawImage(ImageReader(BytesIO(photo)),x,H-y-PHOTO,width=3*PHOTO,height=PHOTO)
        link(dimensions(area,date),x,y,PHOTO,PHOTO)
        link(area['url'],x+PHOTO,y,PHOTO,PHOTO)
        link(area['retired_url'],x+2*PHOTO,y,PHOTO,PHOTO)
        text(reading,top+190,14,'body',INK,x=18,w=W-36,n=3)
    text('Tap aerial, plan or 3D for the tile, current register or retired register.',1838,12,'bold',INK,w=490)
    text('The 3D shapes are provisional. Empty layers cannot establish vacancy.',1856,12,'body',MUTED,w=490)
    text('NYC OTI · NYS DOS · NYC · NYP DOS · NYS Orthoimagery Program. Reduced views.',1873,11,'body',MUTED,w=490)
    text('PRIVATE R1 STUDY',1893,11,'bold',RED,w=140)
    text('2001–08  /  NYC terms',1893,11,'bold',RED,x=174,w=173)
    text('Other dates  /  CC BY 4.0',1893,11,'bold',RED,x=342,w=177)
    link(TERMS,174,1887,152,28)
    link(BY,342,1887,176,28)
    canvas.showPage()


def publish(stage, shots, destination, sample=False, campus=None):
    dest=private_root(destination)
    dest.mkdir(exist_ok=True,parents=True)
    report=read(shots/'results.json')
    edition = 'scene-ui' if report.get('field') else 'model-sweep'
    if report['html']!=read(REG/(edition+'.json'))['html'] or report['errors'] or (
            not sample and not report['passed']):
        raise ValueError('Use tested reader')
    if report['manifest']!=digest((stage/'manifest.json').read_bytes()):
        raise ValueError('Manifest mismatch')
    areas={v['code']:v for v in read(stage/'manifest.json')['windows']}
    ledger={r['id']:r for r in entries(stage)}
    if campus:
        patch=read(campus/'results.json')
        if (not patch.get('campus') or not patch['passed'] or patch['errors']
                or patch['html']!=read(REG/'scene-ui.json')['html']
                or patch['manifest']!=report['manifest'] or set(patch['captures'])!={'MN0902'}):
            raise ValueError('Verify campus comparison')
        corrected_counts(ledger)
        report['captures'].update(patch['captures'])
    elif not sample:
        raise ValueError('Missing corrected campus comparison')
    for entry in ledger.values():
        entry['replay_fragment']='#'+entry['id']+'/orbit/dated'
    payload=read(stage/'payload.json')
    notes=observations(areas,not sample)
    keys=set(notes)&set(report['captures'])
    if not sample and (len(keys)!=262 or keys!=set(report['captures'])):
        raise ValueError('Require all 262 seven-date reviews')
    rl_config.useA85=0
    receipt=dict(html=report['html'], manifest=report['manifest'], historical_approval=False, public_export=False,
                 capture_log=digest((shots/'results.json').read_bytes()), books={}, audit={})
    if campus:
        receipt.update(campus_html=patch['html'], campus_capture_log=digest((campus/'results.json').read_bytes()))
    for borough in sorted({areas[k]['borough'] for k in keys}):
        group=sorted([areas[k] for k in keys if areas[k]['borough']==borough],key=lambda r:r['name'])
        if sample:
            group=group[:2]
        doc=BytesIO()
        canvas=Canvas(doc,pagesize=(W,H),pageCompression=1,invariant=1)
        canvas.setTitle('ChronoNYC 4D · '+borough+' · seven aerial dates')
        canvas.setAuthor('ChronoNYC 4D')
        for idx,area in enumerate(group):
            code=area['code']
            rows=[]
            for y,record in zip(YEARS,report['captures'][code],strict=True):
                if record['year']!=y:
                    raise ValueError('Date order')
                key=code+'/'+str(y)
                entry=ledger[key]
                folder=campus if code=='MN0902' and campus else shots
                content=(folder/f'{code}-{y}.jpg').read_bytes()
                image,err=verify_capture(record,content,entry,payload[code]['frames'][str(y)])
                reading=notes[code][str(y)]
                receipt['audit'][key]=[record['sha256'],err,digest(reading.encode()),digest(image)]
                rows.append((y,reading,image,record))
                entry.update(reading=reading, review='three app canvases', strip_sha256=record['sha256'])
            page(canvas,area,idx+1,len(group),rows)
        canvas.save()
        body=doc.getvalue()
        if len(body)>63_000_000:
            raise ValueError('Split oversized book')
        title=borough.replace(' ','-')+'.pdf'
        (dest/title).write_bytes(body)
        receipt['books'][title]={'pages':len(group),'sha256':digest(body),'bytes':len(body)}
        print(title,len(group),len(body),flush=True)
    if not sample:
        with (dest/'Scene-review.csv').open('w',encoding='utf-8-sig',newline='') as writer:
            table=csv.DictWriter(writer,fieldnames=list(next(iter(ledger.values())))+['strip_sha256'])
            table.writeheader()
            table.writerows(ledger.values())
        receipt['ledger']=digest((dest/'Scene-review.csv').read_bytes())
    (dest/'books.json').write_text(json.dumps(receipt,indent=1)+'\n')
    print('Max mean error',max(v[1] for v in receipt['audit'].values()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('stage','shots','destination'):
        p.add_argument(name,type=Path)
    p.add_argument('--sample',action='store_true')
    p.add_argument('--campus',type=Path)
    publish(**vars(p.parse_args()))

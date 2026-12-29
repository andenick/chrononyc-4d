"""Make a self-contained private, offline study. Never write into the public tree."""
from pathlib import Path
import re
import csv
import argparse
import json
import base64
import io
from PIL import Image, ImageOps
from shapely.geometry import shape
from city_sample import digest, SERVICES, HALF, SIDE, regions
from plan_reconstruction import ERAS, TRACKS
from city_replay import CACHES, inventory

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'research/citywide'


def webp(img,size,q=75):
    im=img.copy()
    im.thumbnail((size,size),Image.Resampling.LANCZOS)
    b=io.BytesIO()
    im.save(b,'WEBP',quality=q,method=3)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()


def path(row,x0,y0):
    geom=shape(row['outline'])
    def coord(point):
        x,y=point
        return f'{((x+HALF)/(8*SIDE)-x0)*256:.1f},{((HALF-y)/(8*SIDE)-y0)*256:.1f}'
    return ''.join('M'+'L'.join(map(coord,ring.coords))+'Z'
                   for g in getattr(geom,'geoms',[geom]) for ring in [g.exterior,*g.interiors])


def tile(root,r,year):
    raw=(root/f"{year}-{r['x']}-{r['y']}.tile").read_bytes()
    if digest(raw)!=r['years'][str(year)]['sha256']:
        raise ValueError('Tile digest changed')
    return Image.open(io.BytesIO(raw)).convert('RGBA')


def validate_record(r):
    if r.get('public_export') is not False or r.get('export_allowed_public_tiles',False) is not False:
        raise ValueError('Missing or conflicting release flag')
    if str(r.get('id')).startswith('mod-') and r.get('export_allowed_public_tiles') is not False:
        raise ValueError('Missing release decision for modern photos')
    if not isinstance(r.get('preview_ok'),bool):
        raise ValueError('Missing private preview decision')
    if any(not isinstance(r.get(k),str) or not r[k].strip() for k in
           ['title','id','author','observation','limit','rights','url','date','sha256']):
        raise ValueError('Incomplete record')
    if not r['url'].startswith('https://') or not re.fullmatch('[0-9a-f]{64}',r['sha256']):
        raise ValueError('Bad source or digest')


def atlas(root,require_notes=False,cache=None):
    cache=(cache or root.parent).resolve()
    inventory(cache)  # Reapply record holds and approved license lists before embedding.
    areas=regions((root/'nta.geojson').read_bytes())
    for filename in ('local.json','city.json'):
        if (root/filename).read_bytes() != (SOURCE/filename).read_bytes():
            raise ValueError('Review aerial measurements against the checked-in snapshot. '+filename)
    shots=json.loads((root/'local.json').read_text())
    city=json.loads((root/'city.json').read_text())
    x0,y0=min(p['x'] for p in city),min(p['y'] for p in city)
    w,h=(max(p['x'] for p in city)-x0+1)*256,(max(p['y'] for p in city)-y0+1)*256
    overview={}
    for year in SERVICES:
        full=Image.new('RGBA',(w,h))
        for p in city:
            if p['years'][str(year)].get('opaque',0)>0:
                full.paste(tile(root/'overview',p,year),((p['x']-x0)*256,(p['y']-y0)*256))
        overview[year]=webp(full,2200,73)
    notes={}
    for f in sorted(SOURCE.glob('readings*.txt')):
        for line in f.read_text().splitlines():
            if not line.strip():continue
            key,note=line.split('|',1)
            if key in notes or not note.strip():
                raise ValueError('Duplicate or empty reading for '+key)
            notes[key]=note.strip()
    keys={r['code'] for r in shots}
    if not set(notes)<=keys or len(keys)!=262:
        raise ValueError('Unexpected NTA inventory')
    if require_notes and keys!=notes.keys():raise ValueError('Missing NTA readings')
    for r,region in zip(shots,areas,strict=True):
        if any(r[k]!=region[k] for k in ('code','x','y','share','name','borough')):
            raise ValueError('Study window changed for '+region['code'])
        r['note']=notes.get(r['code'],'Visual reading pending. Check all dates before using this sample.')
        r['path']=path(region,x0,y0)
        r['pos']=[((r['x']+.5)/8-x0)*256,((r['y']+.5)/8-y0)*256]
        for y,rec in r['years'].items():
            if rec.get('opaque',0)>0:rec['src']=webp(tile(root,r,y),256,65)
    items=[]
    for key,subfolder in CACHES.items():
        rows=json.loads((SOURCE/(key+'.json')).read_text())
        for r in rows:
            validate_record(r)
            p=cache/subfolder/Path(r['file']).name
            row={k:r[k] for k in ('title','id','date','author','url','observation','limit',
                                    'rights','sha256','borough','license_url','work','contributor') if k in r}
            row['group']=key
            if r.get('archive_id')=='illustratedflush00rich':
                row['work']='Illustrated Flushing and Vicinity'
            nara=re.search(r'NARA_-_(\d+)\.',r['url'])
            if nara:row['nara']=nara[1]
            if r['preview_ok'] is True:
                data=p.read_bytes()
                if digest(data)!=r['sha256']:
                    raise ValueError('Source digest changed for '+r['id'])
                with Image.open(io.BytesIO(data)) as source:
                    row['src']=webp(ImageOps.exif_transpose(source),768,73)
            items.append(row)
    if not len({r['id'] for r in items})==len({r['sha256'] for r in items})==len(items):
        raise ValueError('Duplicate archive ID or file')
    print(len(notes),'readings,',len(items),'records,',sum('src' in r for r in items),'images')
    return dict(areas=shots,overview=overview,items=items,w=w,h=h,eras=ERAS,tracks=TRACKS,
                landscape=landscape())


def landscape():
    with (SOURCE/'landscape.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if (r['public_export']!='false' or not r['url'].startswith('https://')
                or not re.fullmatch('[a-f0-9]{64}',r['response_sha256'])):
            raise ValueError('Recheck landscape source')
    return rows


def pack(root,out,require_notes,cache=None):
    if out.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError('Keep the private bundle outside the repository')
    d=atlas(root,require_notes,cache)
    template=(ROOT/'viewer/citywide.html').read_text()
    if template.count('/*PAYLOAD*/')!=1:
        raise ValueError('Missing or duplicate payload placeholder')
    content=template.replace('/*PAYLOAD*/',json.dumps(d,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c'))
    if len(content.encode())>63_000_000:raise ValueError('Split private artifact')
    out.write_text(content)
    print(out, len(content.encode()), digest(content.encode()))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--require-notes',action='store_true')
    ap.add_argument('--cache',type=Path,help='Parent directory of the nyc-* image caches')
    args=ap.parse_args()
    pack(args.root,args.out,args.require_notes,args.cache)

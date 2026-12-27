"""Read back private R1H evidence, or repeat a bounded on-screen canopy check."""
from pathlib import Path
import subprocess, sys, json, hashlib, math, gzip

HERE = Path(__file__).resolve().parent


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read_control():
    rows = json.loads((HERE/'canopy.json').read_text())
    check(len(rows) == 2, 'Missing pilot')
    for row in rows:
        check(row['area'] in ['BX', 'BK'] and len(row['views']) == 2, 'Missing date')
        for mask in row['masks']:
            check(mask['m2'] > 0, 'Empty mask')
            check(mask['2017_xor'] <= mask['m2'], 'Bad overlay')
            check(mask['2017_xor'] >= abs(mask['2017a']-mask['2017b']) - .02, 'Bad difference')
    return rows


def vector_view(x, y, bounds):
    """GDAL helper. Never write or export tile geometries."""
    from osgeo import gdal
    gdal.UseExceptions()
    gdal.FileFromMemBuffer('/vsimem/current.pbf', sys.stdin.buffer.read())
    ds = gdal.OpenEx('/vsimem/current.pbf', gdal.OF_VECTOR,
                     open_options=['Z=16', 'X='+x, 'Y='+y])
    layer = ds.GetLayer(0)
    xmin, xmax, ymin, ymax = layer.GetExtent()
    left, bottom, right, top = map(float, bounds)
    check(xmin < left < right < xmax and ymin < bottom < top < ymax, 'Mask outside viewport')
    layer.SetSpatialFilterRect(left,bottom,right,top)
    for f in layer:
        print(f['_symbol'],f.GetGeometryRef().ExportToWkb().hex())


def screen(raw):
    from shapely.geometry import shape, box
    from shapely import union_all, from_wkb, transform, make_valid
    from pyproj import Transformer
    import requests
    def project(g, start, end):
        return transform(g, Transformer.from_crs(start,end,always_xy=True).transform,interleaved=False)
    def read(name):
        return json.loads((raw/name).read_bytes())
    lots = {r['bbl']:shape(r['the_geom']) for r in read('lots')}
    buildings = {r['bin']:shape(r['the_geom']) for r in read('both')}
    rows=[]
    for area, lot, building, x, y, window in (
        ('BX','2029390045','2009865',19316,24610, box(-73.894,40.8355,-73.892,40.83617)),
        ('BK','3011830002','3029665',19302,24649, box(-73.969,40.67235,-73.96850,40.673))):
        g = lots[lot].difference(buildings[building]).intersection(window)
        region = project(g,4326,3857)
        ground = project(g,4326,32618)
        row = dict(area=area, lot=lot,building=building,views=[],masks=[])
        periods=[]
        for style in ['style10','style17']:
            layers = read(style)['layers']
            check([r['filter'] for r in layers]==[['==','_symbol',i] for i in range(3)], 'Symbols changed')
            check([r['id'].split('/')[-1] for r in layers]==['Gain','Loss','No Change'], 'Styles changed')
            server=next(r['url'] for r in read(HERE/'receipts.json') if r['id']==style).split('/resources/')[0]
            url=f'{server}/tile/16/{y}/{x}.pbf'
            response=requests.get(url,timeout=20)
            response.raise_for_status()
            blob=response.content
            if blob.startswith(b'\x1f\x8b'):
                blob=gzip.decompress(blob)
            row['views'].append(dict(style=style,url=url,sha256=digest(blob)))
            cmd=['/usr/bin/python3',str(Path(__file__).resolve()),'--view',str(x),str(y),*map(str,region.bounds)]
            chunks=[[],[],[]]
            for line in subprocess.check_output(cmd,input=blob).splitlines():
                symbol,wkb=line.decode().split()
                poly=make_valid(from_wkb(bytes.fromhex(wkb)))
                chunks[int(symbol)].append(poly)
            classes=[project(union_all(c).intersection(region),3857,32618) for c in chunks]
            gain,loss,common=classes
            periods.extend([loss.union(common),gain.union(common)])
        for inset in (0,3):
            mask=ground.buffer(-inset)
            surfaces=[mask.intersection(p) for p in periods]
            overlap=surfaces[1].symmetric_difference(surfaces[2])
            row['masks'].append(dict(inset_m=inset,m2=round(mask.area,2),
                **{k:round(p.area,2) for k,p in zip(['2010','2017a','2017b','2021','2017_xor'],[*surfaces,overlap])}))
        rows.append(row)
    return rows


def audit(raw=None):
    import xml.etree.ElementTree as ET
    def fingerprint(p,h):
        check(digest(p.read_bytes())==h,str(p))
    def records(k):
        return json.loads((raw/k).read_bytes())
    rows=read_control()
    check({r['area'] for r in rows}=={'BX','BK'},'Pilot IDs')
    archive=json.loads((HERE/'receipts.json').read_bytes())
    check(len(archive)==len({r['id'] for r in archive})==109,'Duplicate or missing receipts')
    check(sum(r['sha256'] is None for r in archive)==18,'Unknown failures')
    frames=json.loads((HERE/'aerials.json').read_bytes())
    tiles=frames['tiles']
    check(len(tiles)==len({r['id'] for r in tiles})==112,'Tile coverage')
    for site in ('BX','BK'):
        lon,lat,x,y=frames['centers'][site]
        check(int((lon+180)/360*2**26)==x and
              int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)*2**25)==y,'Pixel projection')
        for year in [1924,1951,1996,2001,2006,2008,2010,2012,2014,2016,2018,2020,2022,2024]:
            for i in range((x-128)//256,(x+127)//256+1):
                for j in range((y-128)//256,(y+127)//256+1):
                    name=f'{site}-{year}-{i}-{j}'
                    r,=[r for r in tiles if r['id']==name]
                    check(r['url'].endswith(f'/tile/18/{j}/{i}'),name)
                    if raw:
                        fingerprint(raw/name,r['sha256'])
    print('Verified manifest counts and projection for 28 inspection windows.')
    if not raw:
        return
    for r in archive:
        if r['sha256'] and r['id']!='wpage':
            fingerprint(raw/('../1963.pdf' if r['id']=='LPC1963' else r['id']),r['sha256'])
    check(records('act')==records('yard')==[],'Unexpected additional school match')
    check(any(r['job__']=='201024097' and r['signoff_date']=='08/25/2010' for r in records('bxjob')),'Paving')
    signoffs=[(r['job__'],r.get('signoff_date')) for r in records('signoff')]
    check(signoffs.count(('301904580','05/22/2023'))==3,'Plaza duplicates')
    check(('321749961','10/16/2023') in signoffs and ('340589820','11/06/2019') in signoffs,'Plaza work')
    check([r['project_id'] for r in records('bkddc') if r['client_agency']=='Libraries-BPL']==['LBCENPH1'],'DDC mixup')
    page=ET.parse(raw/'wscan').find(".//page[@leafNum='19']")
    check(page.findtext('pageNumber')=='582' and page.findtext('addToAccessFormats')=='true','Page identity')
    words=list(ET.parse(raw/'wxml').iter('OBJECT'))[19].iter('WORD')
    check([w.text for w in words if w.get('coords')=='1864,2636,2026,2594']==['fifty-foot'],'Screen reading')
    for key,phrases in [('A2',['2026-02-25','snow covered','Schoolyard']),('E',['Security Lights','Lighting - Security'])]:
        text=subprocess.check_output(['pdftotext','-layout',str(raw/key),'-']).decode()
        check(all(p in text for p in phrases),key)
    print('Verified 112 private tiles, 90 retained document hashes and selected claims.')


if __name__ == '__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--view':
        vector_view(sys.argv[2],sys.argv[3],sys.argv[4:])
    elif len(sys.argv)>1 and sys.argv[1]=='--compare':
        audit(Path(sys.argv[2]))
        check(screen(Path(sys.argv[2]))==read_control(),'Source version or overlay changed')
        print('Both public map views reproduced for both pilots.')
    else:
        audit(Path(sys.argv[1]) if len(sys.argv)>1 else None)

"""Make private comparison sheets from the original 1853 page and the actual app cameras."""
import csv
import json
import sys
from pathlib import Path
from r1al_pages import jpg
from r1ah_catalog import ROOT,sha
from shapely.geometry import Polygon
from shapely.affinity import translate

DATA=ROOT/'research/r1/fortieth'
SOURCE='4e05f742db5507f2e547cf4b52d61bc9e94f8f54789d448b50ff25b0dc5ae82b'


def project(camera,z):
    a=camera['projection']
    x,y,_=camera['target']
    return [round(466+466*a[0]*(z.real-x),3),round(453-387*a[5]*(z.imag-y),3)]


def aligned(points):
    # Scene north is up, print scan y is down. The two endpoints are assumptions.
    a,b,c=[p.conjugate() for p in points]
    start,end=555+1157j,780+1546j
    scale=(end-start)/(c-a)
    match=start+(b-a)*scale
    return dict(match=[round(match.real,2),round(match.imag,2)],
                misses=[round(abs(match-complex(555,y))/abs(scale),2) for y in [1241,1238,1202]])


def read(p):return json.loads(p.read_bytes())


def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))


def assemble(site,qa,scans,out):
    if out.exists() or out.resolve().is_relative_to(ROOT):
        raise ValueError('New private output required')
    report=read(qa/'report.json')
    if report['index']!=sha(site/'index.html') or report['errors']:
        raise ValueError('No matching build')
    old=read(DATA.parent/'thirtyninth/verification.json')
    data=dict(index=report['index'],page=jpg((scans/(SOURCE+'.jpg')).read_bytes(),SOURCE))
    for key,name,bins in [('mn','union_square',['1083247']),('qn','astoria_33_31',['4008898','4008899'])]:
        path='review/'+name+'/scene.json'
        if sha(site/path)!=old['assets'][path]:raise ValueError('Recheck updated scene')
        records=read(site/path)['records']
        part=data[key]=dict(frames={})
        camera=None
        for year,clock in [(1924,1924),(1924,2026),(1951,2026),(1996,2026),(2024,2026)]:
            label=f'{year}-{clock}'
            file=f'{name}-{label}.jpg'
            item=report['items'][file]
            state=item['state']
            current=json.loads(state['camera'])
            if (camera and current!=camera) or state['wipe']!='0,466,932':raise ValueError('Different camera')
            camera=current
            part['frames'][label]=jpg((qa/file).read_bytes(),item['sha256'])
        def to_screen(z):return project(camera,z)
        polygons=[]
        for number in bins:
            record,=[r for r in records if r.get('bin')==number and r['kind']=='building']
            polygons.append([complex(*p) for p in record['parts'][0][0]])
        if key=='mn':
            if record['built']!=1988:raise ValueError('Check construction record')
            points=[polygons[0][i] for i in [14,11,7]]
            part.update(**aligned(points),line=list(map(to_screen,points)))
            if part['misses']!=[6.56,6.07,.22]:raise ValueError('Recheck Perris comparison')
            continue
        line=next(s['line'] for s in read(DATA.parent/'thirteenth/atlas/plan.json')['segments'] if s['id']=='24511')
        south=complex(*line[1]);south/=abs(south)
        marks=rows(DATA.parent/'thirtieth/queens/marks.csv')[:5]
        band=Polygon([(float(m[side]),int(m['station'])) for side,seq in [('west',marks),('east',marks[::-1])] for m in seq])
        cases=rows(DATA/'queens/test.csv')
        def local(x,y):return to_screen(south*complex(y,x))
        targets=[]
        for polygon in polygons:
            uv=[p/(south*1j) for p in polygon]
            targets.append(Polygon([(p.real,-p.imag) for p in uv]))
        part.update(houses=[list(map(to_screen,p)) for p in polygons],
                    centers=[local(p.centroid.x,p.centroid.y) for p in targets],steps=[])
        for shift in [-6.259,-2,0,2,6.259]:
            move=translate(band,xoff=shift)
            step=dict(shift=shift,line=[local(x,y) for x,y in move.exterior.coords],scores=[])
            for number,p in zip(bins,targets):
                row,=[r for r in cases if r['bin']==number and float(r['shift_toward34_m'])==shift]
                overlap=round(p.intersection(move).area,3)
                hit=move.contains(p.centroid)
                if overlap!=float(row['overlap_m2']) or str(hit)!=row['center_inside']:
                    raise ValueError('Mismatched intersection')
                step['scores'].append(dict(area=overlap,hit=hit))
            part['steps'].append(step)
    template=(ROOT/'viewer/corners.template.html').read_text()
    out.write_text(template.replace('/*DATA*/',json.dumps(data,separators=(',',':'))))
    print(sha(out),out.stat().st_size)


if __name__=='__main__':assemble(*map(Path,sys.argv[1:]))

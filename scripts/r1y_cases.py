"""Derive a read-only index from the frozen R1X calendar and pinned comparison scenes."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from argparse import ArgumentParser
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'research/r1/twentyfifth'
PREV=HERE.parent/'twentyfourth/verification'
TARGET=ROOT/'viewer/src/scene/unresolved.json'
read=lambda p: json.loads(p.read_bytes())
pin=lambda p:sha256(p.read_bytes()).hexdigest()


def surface(row):
    result=unary_union([Polygon(poly[0],poly[1:]) for poly in row['parts']])
    if result.is_empty or not result.is_valid or result.area<=0:
        raise ValueError('Invalid surface '+row['id'])
    return result


def reason(r,holds):
    if r['id'] in holds['permanent']:
        return 'Disputed pilot'
    if r['kind']!='historic':
        raise ValueError(r['id'])
    a,b=r.get('built'),r.get('end')
    if not a:return 'Start missing'
    if not b:return 'End missing'
    if a==1800:return 'Unverified 1800 field'
    if b<a:return 'Reversed years'
    if b==a:return 'Same year'
    if b==a+1:return 'Adjacent years'
    low,high=holds['ranges'][r['id']]
    if low>a+1 or high<b-1:raise ValueError('Available year '+r['id'])
    return 'Disputed interval'


def ledger():
    def load(file):
        with (HERE/file).open() as f:
            return list(csv.DictReader(f))
    timing={r['case']:r['dm_same_lot'].replace('|',' ') for r in load('queens/timing.csv')}
    records={}
    for r in load('manhattan/cases.csv')+load('queens/cases.csv'):
        uid=r['uid']
        if uid in records:raise ValueError('Duplicate '+uid)
        status=r.get('status') or r['last_status_type']
        edit=(r.get('edited') or r['last_edited_date'])[:10]
        jobs=timing[r['case']] if 'case' in r else r['lot_DM']
        records[uid]=(r.get('best',r.get('best_id')),dict(status=status,edit=edit,lot=r['base_bbl'],jobs=jobs))
    return records


def compile_cases(pack):
    records=ledger()
    ref=read(PREV/'revised.json')
    if pin(pack/'index.html')!=ref['inputs']['pack/index.html']:
        raise ValueError('Need frozen R1X build')
    with (PREV/'revised.csv').open() as f:
        all_rows=list(csv.DictReader(f))
    index={}
    audit={}
    for area,n in read(HERE/'design.json')['freeze'].items():
        path=pack/'review'/area/'scene.json'
        doc=read(path)
        if doc['slug']!=area or doc['public'] is not False:raise ValueError('Wrong scene')
        rows={r['id']:r for r in doc['records']}
        source=[r for r in all_rows if r['area']==area and r['route']=='primary']
        if len(rows)!=len(source) or set(rows)!={r['uid'] for r in source}:raise ValueError('Key mismatch')
        today={r['uid']:surface(rows[r['uid']]) for r in source if rows[r['uid']].get('parts') and
               any(a<='2026-12-26'<=b for a,b in (r.split('..') for r in r['review'].split('|') if r))}
        cases=[]
        for row in source:
            if row['review']:continue
            uid=row['uid']
            r=rows[uid]
            p=surface(r)
            matches=[]
            for key,s in today.items():
                if not p.intersects(s):continue
                inter=p.intersection(s).area
                if inter>.01:
                    matches.append(dict(id=key,m2=round(inter,6),share=round(inter/p.area,6),
                                        iou=round(inter/p.union(s).area,6)))
            matches.sort(key=lambda m:(-m['m2'],m['id']))
            x,y,X,Y=p.bounds
            width=max(60,1.5*max(X-x,Y-y))
            cx,cy=(X+x)/2,(Y+y)/2
            roi=box(cx-width/2,cy-width/2,cx+width/2,cy+width/2)
            why=reason(r,ref['holds'])
            edges={str(k):round(unary_union([Polygon(ring) for ring in m['rings']]).intersection(roi).area,3)
                   for k,m in doc['masks'].items()}
            audit[uid]=dict(area=area,reason=why,extent=list(roi.bounds),coverage=round(roi.intersection(box(*doc['box'])).area/roi.area,6),
                            damage_m2=edges,m2=round(p.area,4),overlaps=matches,scene=pin(path))
            other=matches[0]['id'] if matches else ''
            entry=None
            if r['kind']=='historic':
                best,entry=records.pop(uid)
                if best!=other:raise ValueError('Overlap mismatch '+uid)
            missing=today[other].difference(roi).area/today[other].area if other else 0.
            alternate=None
            if len(matches)>1 and matches[1]['share']>=.1:
                second=matches[1]
                alternate=dict(id=second['id'],bin=rows[second['id']]['bin'],
                               percent=round(100*second['share'],1),union=round(100*second['iou'],1))
            audit[uid]['outside']=round(missing,6)
            cases.append(dict(id=uid,reason=why,other=other,entry=entry,
                              crop=round(100*missing,2),alternate=alternate,
                              union=round(100*matches[0]['iou'],1) if matches else 0,
                              n=len(matches),percent=round(100*matches[0]['share'],1) if matches else 0))
        if len(cases)!=n:raise ValueError(area)
        index[area]=cases
    if records:raise ValueError("Unused records")
    return index,audit


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('pack',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    index,audit=compile_cases(args.pack)
    for file,obj in [(TARGET,index),(HERE/'intersections.json',audit)]:
        if args.write:file.write_text(json.dumps(obj,indent=2)+'\n')
        elif read(file)!=obj:raise ValueError(str(file))
    print(len(audit),'records,',sum(bool(x['overlaps']) for x in audit.values()),'with overlap,',
          sum(x['coverage']<1 for x in audit.values()),'windows at image edges')

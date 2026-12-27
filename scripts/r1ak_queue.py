"""Account for every unreferenced question and every report-only observation."""
import csv
import json
from pathlib import Path
import sys

# Search routes, never positive evidence. Early periods require checking whether
# the question applies before looking for any analogous modern structure.
TOPICS=[
    'Public materials issued by relevant Indigenous nations and community-authorized collections',
    'Original contours, wetland and stream surveys with dated control points',
    'Lot maps, recorded instruments and street opening damage schedules',
    'Dated building and demolition files, atlases and independent images',
    'Measured elevation, specification or dated photograph with visible materials',
    'Section, entrance plan or contemporary street-level observation',
    'Signed street surveys with opposing curb stations and opening dates',
    'Route authority, as-built track drawing and dated in-service observation',
    'Street opening cross section or utility completion ledger',
    'Parks construction return or dated streetscape photograph',
    'Contemporary local accounts checked against independent dated records',
    'Original image caption, camera record, weather log or permitted audio catalog',
]


def generate(site,path,*,totals=(177,369)):
    queue=[]
    seen=set()
    sources=set()
    for file in sorted((site/'review/archive').glob('*.json')):
        catalog=json.loads(file.read_bytes())
        if catalog['area']!=file.stem or catalog['public'] is not False:
            raise ValueError(file)
        for q in catalog['rows']:
            key=q['id']
            area,era,topic=key.split('/')
            if key in seen or q['status']!='open' or q['area']!=file.stem:
                raise ValueError(key)
            seen.add(key)
            for n in q['notes'] or [None]:
                if n and n.get('trace'):
                    continue
                if n:
                    pair=key,n['observation']
                    if pair in sources or n['status']!='open' or n['id']!=key:
                        raise ValueError(pair)
                    sources.add(pair)
                fields=n or {}
                test=fields.get('next_check') or TOPICS[int(topic[1:])-1]
                if not n and era in ('E01','E02','E03'):
                    test='Check local relevance and period applicability first. '+test
                queue.append(dict(id=key,area=file.stem,period=q['period'],topic=q['question'],
                     need='locator' if n else 'first inquiry',report=fields.get('report',''),
                     observation=fields.get('observation',''),limit=fields.get('limit',''),
                     proposed_check=test,status='open'))
    expected={f'{a}/E{e:02}/T{t:02}' for a in ('BX','BK','MN','QN') for e in range(1,11) for t in range(1,13)}
    if seen!=expected or (len(sources),len(queue))!=totals:
        raise ValueError('Unexpected denominator')
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=queue[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(queue)


if __name__=='__main__':
    if sys.argv[1:2]==['--readings']:
        generate(*map(Path,sys.argv[2:]),totals=(119,286))
    elif sys.argv[1:2]==['--early']:
        generate(*map(Path,sys.argv[2:]),totals=(119,287))
    else:
        generate(*map(Path,sys.argv[1:]))

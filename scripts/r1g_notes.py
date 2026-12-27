"""Join counterexamples by survey ID. Do not infer a tree's lifetime from proximity."""
import argparse
from collections import defaultdict
from pathlib import Path
import csv
import json

from r1g_sources import FROZEN,check


def notes(data):
    result=json.loads((FROZEN/'places.json').read_text())
    conflicts=defaultdict(list)
    with (FROZEN.parent/'pilots/conflicts.csv').open() as f:
        for r in csv.DictReader(f):
            conflicts[r['area'],r['tree_id']].append((r['observed'],r['forestry_id'],r['later_taxon'],r['planted']))
    with (FROZEN.parent/'atlas/reuse.csv').open() as f:
        for r in csv.DictReader(f):
            if r['flag'] in ('different_genus','different_epithet'):
                slug={'MN':'union_square','QN':'astoria_33_31'}[r['area']]
                conflicts[slug,r['census']].append((r['recorded'],r['tp'],r['species'].split(' - ')[0],r['planted']))
    check(len(conflicts)==42 and sum(map(len,conflicts.values()))==45,'Recheck the survey crosswalk')
    for slug,info in result.items():
        rows={r['id']:r for r in data['areas'][slug]['sets']['2015']}
        info['conflicts']={}
        for (place,uid),records in conflicts.items():
            if place!=slug:
                continue
            messages=[]
            for date,tp,taxon,later in sorted(records,key=lambda t:t[-1]):
                check(date==rows[uid]['observed'] and date<later,'Census date or order changed')
                messages.append(f'{later} · {taxon} (Forestry {tp})')
            action={'81403':'The related removal order closed August 20, 2018. ',
                    '440415':'The related removal order closed June 13, 2023. '}.get(uid,'')
            info['conflicts'][uid]='Later planting within 1 m · '+'. '.join(messages)+'. '+action+'Nearby coordinates cannot establish a replacement or survival.'
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    args.out.write_text(json.dumps(notes(json.loads(args.data.read_bytes())),ensure_ascii=False,indent=2)+'\n')

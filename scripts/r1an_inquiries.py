"""Keep the early inquiry queue separate from reviewed observations."""
import csv
import json
from pathlib import Path
import sys
from collections import Counter
from r1ah_catalog import ROOT,GROUPS,sha
from r1al_pages import AREAS

DATA=ROOT/'research/r1/fortieth'
FIELDS='id action question lead limit report status'.split()


def plan(folder=DATA):
    with (folder/'queue.csv').open() as f:
        blanks={r['id']:r for r in csv.DictReader(f) if r['need']=='first inquiry'
                and r['id'].split('/')[1] in ('E01','E02','E03')}
    if len(blanks)!=102:
        raise ValueError('Check the unanswered list')
    cases={}
    for name in GROUPS:
        with (folder/name/'triage.csv').open(newline='') as f:
            records=csv.DictReader(f)
            if records.fieldnames!=FIELDS:raise ValueError('Check header')
            for row in records:
                k=row['id']
                if (k not in blanks or k in cases or None in row or not all(row.values())
                    or row['status']!='open' or row['action'] not in ('evidence','reframe','authority')
                    or k[:2] not in {'pilots':['BX','BK'],'queens':['QN'],'manhattan':['MN']}[name]):
                    raise ValueError('Invalid case '+k)
                report=row['report']
                if Path(report).name!=report or not (ROOT/'docs/program'/report).is_file():
                    raise ValueError('Missing context '+report)
                old=blanks[k]
                cases[k]=dict(row,period=old['period'],topic=old['topic'],area=AREAS[old['area']])
    if cases.keys()!=blanks.keys() or len({c['question'] for c in cases.values()})!=len(cases):
        raise ValueError('Missing or repeated question')
    return [cases[k] for k in sorted(cases)]


def build(out):
    if out.exists() or out.resolve().is_relative_to(ROOT):raise ValueError('Fresh local output required')
    cases=plan()
    text=(ROOT/'viewer/inquiries.template.html').read_text()
    out.write_text(text.replace('/*DATA*/',json.dumps(cases,ensure_ascii=False).replace('<','\\u003c')))
    print(Counter(c['action'] for c in cases),sha(out))


if __name__=='__main__':build(Path(sys.argv[1]))

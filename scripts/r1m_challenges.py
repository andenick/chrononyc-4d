"""Replay the charter's four destructive fixtures in memory against a private pack."""
import json
import sys
from pathlib import Path
from copy import deepcopy
from r1m_stage import DESIGN,verify_group,verify_cloud


def check(pack):
    groups=[]
    def trials(slug,doc):
        g=doc['sections']
        altered=deepcopy(doc)
        c=altered['sections']
        if slug=='charlotte_st':
            assert {t['block'] for t in g['cases']} >= {'2966','2978'}
            c['vacancies'].append('2010523')
            yield 'missing to vacancy',altered
            fewer=deepcopy(doc)
            fewer['sections']['cases']=[r for r in g['cases'] if r['block']!='2978']
            yield 'edge erases block',fewer
        if slug=='eastern_pkwy':
            for base in c['piers']['study']:
                for part in base['parts']:
                    for ring in part:
                        for p in ring:
                            p[0]+=4
            yield 'four metres east',altered
        if slug=='union_square':
            altered['records']=[r for r in altered['records'] if r.get('bin')!='1078690']
            yield 'collapse on BBL',altered
            wrong=deepcopy(doc)
            for row in wrong['records']:
                if row.get('bin')=='1078690':
                    row['height']=60.71
            yield 'copy tower to neighbor',wrong
        if slug=='astoria_33_31':
            for e in c['segments']:
                e['name']='33 ST' if e['name']=='31 AVE' else '31 AVE'
            yield 'swap both street names',altered
            wrong=deepcopy(doc)
            wrong['sections']['doors'].append('32-17')
            yield 'assign door by lot',wrong
    failures={}
    for slug in DESIGN['areas']:
        doc=json.loads((pack/'review'/slug/'scene.json').read_bytes())
        verify_group(slug,doc)
        groups.append(doc['sections'])
        for label,altered in trials(slug,doc):
            try:
                verify_group(slug,altered)
            except ValueError as e:
                failures[label]=str(e)
            else:
                raise AssertionError(label)
    verify_cloud(groups)
    assert len(failures)==7
    return failures


if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1])),indent=2))

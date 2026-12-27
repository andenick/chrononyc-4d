"""Reconcile the narrow Queens reading strips with the full plate at measured bounds."""
import csv
import json
from pathlib import Path
import sys
from r1ag_display import gray,compare,sha


def check(site,grid,out):
    report=json.loads((grid/'report.json').read_bytes())
    catalog=json.loads((site/'review/archive/astoria_33_31.json').read_bytes())
    card=next(c for c in catalog['cards'] if c['key']=='pic1920_19')
    source=site/card['path']
    if sha(source)!=card['sha256'] or not report['passed'] or report['index']!=sha(site/'index.html'):
        raise ValueError('Mismatched build')
    samples=[]
    for key,frame in report['frames'].items():
        if 'strips' not in frame:
            continue
        path=grid/(key+'.jpg')
        if sha(path)!=frame['sha256']:
            raise ValueError('Changed screenshot')
        for strip,name in zip(frame['strips'],['column','location','limits','amount'],strict=True):
            metrics=compare(gray(path,1.25),source,strip['bounds'],strip['crop'])
            samples.append(dict(frame=key,strip=name,**metrics))
    if len(samples)!=16:
        raise ValueError('Incomplete set')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,list(samples[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(samples)


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))

"""Publish a private, searchable ledger of response captures at their camera aspect."""
import argparse
import base64
import csv
import json
from pathlib import Path
from r1_review import ROOT, read, digest
from r1e_stage import AREAS
from r1_pilots_bounds import require


def make(root,frames,file):
    entries=[]
    data={a:read(root/'review'/a/'scene.json') for a in AREAS}
    with (frames/'checks.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    lookup={(r['id'],r['area'],int(r['width'])):r for r in rows}
    require(len(lookup)==len(rows)==1396,'Missing or repeated inventory visit')
    for area,scene in data.items():
        for item in scene['inventory']['other']:
            entry={k:v for k,v in item.items() if k!='paths'}
            entry.update(area=area,accepted=False)
            for width in (1440,390):
                r=lookup.pop((item['id'],area,width))
                require(r['accepted']=='False' and r['source']==scene['images']['2024']['sha256'],'Unexpected source')
                if not item['paths']:
                    require(r['draws']=='1' and not r['digest'] and not r['capture'],'Unapproved geometry')
                    continue
                pic=frames/r['capture']
                require(pic.is_relative_to(frames) and digest(pic)==r['digest'],'Changed capture')
                entry[str(width)]={'hit':float(r['hit']),'correlation':float(r['correlation']),
                                   'url':'data:image/jpeg;base64,'+base64.b64encode(pic.read_bytes()).decode()}
            entries.append(entry)
    require(not lookup and sum('390' in e for e in entries)==306,'Incomplete coverage')
    model=json.dumps(entries,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    html=(ROOT/'docs/program/inventory.html').read_text().replace('/*DATA*/[]',model)
    file.write_text(html)
    require(file.stat().st_size<64_000_000,'Size')
    print(len(entries),'observations,',file.stat().st_size,'bytes')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','frames','file'):
        cli.add_argument(arg,type=Path)
    make(**vars(cli.parse_args()))

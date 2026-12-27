"""Regenerate the bounded, date-ordered census/forestry taxon conflicts, offline."""
from pathlib import Path
from pyproj import Geod
import argparse
import csv
import io
import json

HERE = Path(__file__).resolve().parent
AREAS = {'BX':'charlotte_st', 'BK':'eastern_pkwy'}
EARTH = Geod(ellps='WGS84')


def metres(a,b):
    return EARTH.inv(*a,*b)[2]


def csv_text(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def conflicts(data):
    rows = []
    for k,area in AREAS.items():
        for v in data[k+'TP']:
            if not v.get('planteddate') or v['tpstructure'] != 'Full':
                continue
            new = v['location']['coordinates']
            taxon = v['genusspecies'].split(' - ')[0]
            for p in data[k+'C15']:
                if p['status'] != 'Alive' or not p.get('spc_latin'):
                    continue
                if v['planteddate'][:10] <= p['created_at'][:10]:
                    continue
                old = float(p['longitude']),float(p['latitude'])
                distance = metres(new,old)
                if distance <= 1 and taxon.split()[0] != p['spc_latin'].split()[0]:
                    rows.append(dict(area=area,tree_id=p['tree_id'],taxon=p['spc_latin'],
                        observed=p['created_at'][:10],forestry_id=v['objectid'],later_taxon=taxon,
                        planted=v['planteddate'][:10],separation_m=f'{distance:.6f}',
                        lon=old[0],lat=old[1],later_lon=new[0],later_lat=new[1]))
    rows.sort(key=lambda r:(r['area'],r['tree_id']))
    assert len(rows)==9 and len({v['tree_id'] for v in rows})==9
    assert sum(float(v['separation_m'])<.01 for v in rows)==7
    return rows


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('raw',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    data={}
    for k in AREAS:
        for key in (k+'TP',k+'C15'):
            data[key]=json.loads((args.raw/key).read_text())
    dest=HERE/'conflicts.csv'
    text=csv_text(conflicts(data))
    if args.write:
        dest.write_text(text)
    assert dest.read_text()==text

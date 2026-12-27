"""Offline private remeasurement of historic intersections, permit chains and OTI contact sheets."""
import argparse
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer
from shapely import transform
from shapely.geometry import shape
from shapely.strtree import STRtree

from reconcile import HERE, ROOT, csv_text, read


def overlap(data):
    project = Transformer.from_crs(4326,32618,always_xy=True).transform
    def metric(entry):
        return transform(shape(entry['the_geom']),project,interleaved=False)
    old = data['BXAll'] + data['BKAll']
    assert len(old)==97
    polygons = [metric(r) for r in old]
    tree = STRtree(polygons)
    result=[]
    for b, row in sorted(data['footprints'].items()):
        geom=metric(row)
        for i in sorted(tree.query(geom)):
            h,prev = old[i],polygons[i]
            shared = geom.intersection(prev).area
            if shared <= .5 and b!=h['bin']:
                continue
            result.append(dict(bin=b,lot=row.get('mappluto_bbl'),built=row.get('construction_year'),
                               former_bin=h['bin'],former_doitt=h['doitt_id'],former_base=h.get('base_bbl'),
                               prior_built=h.get('construction_year'),prior_end=h.get('demolition_year'),
                               distance_m=round(geom.distance(prev),3),shared_m2=round(shared,3),
                               share_current=round(shared/geom.area,6),share_former=round(shared/prev.area,6)))
    assert any(t['bin']=='2010272'and t['former_bin']=='2010271'and t['share_current']==1 for t in result)
    return result


def events(data):
    events=defaultdict(set)
    for key in ['JOBS2','Permit','CO','Cert']:
        for row in data[key]:
            if key in ('JOBS2','Permit'):
                bin_id,job=row['bin__'],row['job__']
                fields=['fully_permitted','signoff_date'] if key=='JOBS2' else ['issuance_date']
            elif key=='CO':
                bin_id,job=row['bin_number'],row['job_number']
                fields=['c_o_issue_date']
            else:
                bin_id,job=row['bin'],row['job_filing_name']
                fields=['c_of_o_issuance_date']
            for field in fields:
                if not row.get(field):
                    continue
                d=row[field].split('T')[0].split()[0]
                if '/' in d:
                    d=str(datetime.strptime(d,'%m/%d/%y' if len(d.split('/')[-1])==2 else '%m/%d/%Y').date())
                kind=row.get('permit_type') or row.get('issue_type') or row.get('c_of_o_filing_type') or field
                events[(bin_id,job,row['block'].zfill(5),row['lot'].zfill(5),key,kind)].add(d)
    return [dict(bin=b,job=j,block=k,lot=l,source=s,event=e,distinct_dates=len(v),first=min(v),last=max(v))
            for (b,j,k,l,s,e),v in sorted(events.items())]


def native(lon,lat):
    return np.array([(lon+180)/360, (1-np.arcsinh(np.tan(np.deg2rad(lat)))/np.pi)/2])*2**26


def sheets(folder, data, output):
    if output.resolve().is_relative_to(ROOT) or output.resolve().is_relative_to(folder.resolve()):
        raise ValueError('Use separate private scratch outside the checkout and raw folder')
    output.mkdir(exist_ok=False,parents=True)
    records=read(HERE/'aerials.json')
    tiles={v['id']:v['sha256'] for v in records['tiles']}
    used=set()
    sheet=Image.new('RGB',(1160,1228),'#222222')
    lines=[]
    for i,(b,years) in enumerate(records['windows'].items()):
        center=shape(data['footprints'][b]['the_geom']).centroid
        x,y=native(center.x,center.y).round().astype(int)-92
        for j,year in enumerate(years):
            crop=Image.new('RGB',(184,184))
            for ty in range(y//256,(y+183)//256+1):
                for tx in range(x//256,(x+183)//256+1):
                    key=f'OTI-{year}-{tx}-{ty}'
                    path=folder/key
                    assert sha256(path.read_bytes()).hexdigest()==tiles[key]
                    used.add(key)
                    crop.paste(Image.open(path),(tx*256-x,ty*256-y))
            corner=np.array([j*290,i*307+20])
            sheet.paste(crop.resize((285,285)),tuple(corner))
            ImageDraw.Draw(sheet).text((j*290,i*307+1),b+' '+str(year),fill='white')
            adjacent={'2010271':['2010272'],'2010494':['2010495','2010496','2010497']}
            for item in [b]+adjacent.get(b,[]):
                ring=data['footprints'][item]['the_geom']['coordinates'][0][0]
                pts=[tuple((native(*p)-np.array([x,y]))*285/184+corner) for p in ring]
                lines.append((pts,'orange' if item==b else 'cyan'))
    assert used==set(tiles)
    sheet.save(output/'epoch.png')
    for pts,color in lines:
        ImageDraw.Draw(sheet).line(pts,fill=color,width=2)
    sheet.save(output/'annot.png')


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('raw',type=Path)
    cli.add_argument('--private-sheets',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    data={'footprints':{}}
    for r in read(HERE/'receipts.json'):
        key=r['id']
        if key not in ('JOBS2','CO','Permit','Cert','BXAll','BKAll') and key[2:4]!='FP':
            continue
        path=args.raw/key
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        data[key]=read(path)
        if key[2:4]=='FP':
            data['footprints'].update({x['bin']:x for x in data[key]})
    assert len(data['footprints'])==786
    for name, rows in [('overlaps',overlap(data)),('events',events(data))]:
        path=HERE/(name+'.csv')
        if args.write:
            path.write_text(csv_text(rows))
        assert csv_text(rows)==path.read_text()
        print(name,len(rows))
    if args.private_sheets:
        sheets(args.raw,data,args.private_sheets)


if __name__=='__main__':
    main()

"""Offline factual extraction from authorized, locally retained R1G public records."""
from collections import Counter
from hashlib import sha256
import argparse
import json
from pathlib import Path

from shapely.geometry import shape
from conflicts import conflicts, csv_text, metres, HERE

read=lambda f: json.loads(f.read_bytes())


def load(raw):
    data={}
    for receipt in read(HERE/'receipts.json'):
        if receipt['sha256'] is None:
            continue
        file=raw/receipt['id']
        assert sha256(file.read_bytes()).hexdigest()==receipt['sha256'],file
        if file.read_bytes().startswith(b'['):
            data[file.name]=read(file)
    return data


def street(data):
    zap={v['project_id']:v for v in data['ZAP']}
    assert zap['P1984X0050']['completed_date'][:10]=='1987-08-18'
    assert not any('840062' in str(v) for v in data['mapAll'])
    assert len(data['S1'])==int(data['S1COUNT'][0]['count'])==285
    assert len(data['S2'])==int(data['S2COUNT'][0]['count'])==354
    assert len(data['BKSIG'])==int(data['BKSIGCOUNT'][0]['count'])==973
    assert not data['DOT']
    for s in data['S1']:
        if s.get('from_street')=='BOSTON ROAD' and s.get('to_street') in ('SEABURY PLACE','EAST  170 STREET'):
            assert s in data['corridor']
    columns='order_number record_type order_completed_on_date on_street from_street to_street side_of_street sign_code support distance_from_intersection'.split()
    lights=[{k:r.get(k) for k in columns} for r in data['corridor']+data['BKSIG']
            if r.get('support')=='LP' and (r['borough']=='Bronx' or r['order_number']=='S-748294')]
    fixtures={'S-265375':[124,419],'S-843643':[144,422],'S-843629':[285,577],'S-748294':[137,137,293,293]}
    for key,expected in fixtures.items():
        observed=sorted(int(v['distance_from_intersection']) for v in lights if v['order_number']==key)
        assert observed==expected,(key,observed)
    assert Counter(v['sign_code'] for v in lights if v['order_number']=='S-748294')=={'INSERT':2,'W3-3':2}
    return sorted(lights,key=lambda r:(r['on_street'],r['order_completed_on_date'],r['order_number'],
                                        int(r['distance_from_intersection'])))


def trees(data):
    zone=shape(next(v['multipolygon'] for v in data['ZONES'] if v['omppropid']=='B073-ZN29'))
    results=[]
    for area in ['BX','BK']:
        orders=data[area+'WO']
        assert not any(v.get('treepointglobalid') or v.get('plantingspaceglobalid') for v in orders)
        for t in data[area+'TP']:
            if not t.get('planteddate'):
                continue
            xy=t['location']['coordinates']
            candidates=[(metres(xy,v['geometry']['coordinates']),v) for v in orders
                        if v['wotype'].startswith('Tree Plant') and v['wostatus']=='Closed']
            nearby=[(d,v) for d,v in candidates if d<=.25]
            near=len(nearby)==1
            d,w=nearby[0] if near else (None,{})
            oid=w.get('objectid')
            tx=[v for v in data[area+'K'] if v['work_order_id']==oid and
                v['line_item_description'].upper().startswith('PLANT') and 'TREE' in v['line_item_description'].upper()]
            point=(float(w['longitude']),float(w['latitude'])) if w.get('latitude') and w.get('longitude') else None
            results.append(dict(area=area,forestry_id=t['objectid'],species=t['genusspecies'],
                status=t['tpstructure'],planted=t['planteddate'][:10],lon=xy[0],lat=xy[1],
                in_B073_ZN29=zone.covers(shape(t['location'])),nearby_closed_orders=len(nearby),
                possible_order=oid,order_created=w.get('createddate','')[:10],order_closed=w.get('closeddate','')[:10],
                geometry_gap_m=round(d,5) if near else None,
                alternate_xy_gap_m=round(metres(xy,point),3) if point else None,
                physical_id=w.get('physicalid'),street=w.get('streetname'),
                contract=w.get('wocontract'),transaction_ids='|'.join(v['transaction_id'] for v in tx),
                transaction_dates='|'.join(v['transaction_date'][:10] for v in tx)))
    assert len(results)==49
    apple=[v for v in results if v['species']=='Malus - apple' and v['in_B073_ZN29']]
    assert len(apple)==15
    assert all(v['planted']=='2023-06-15' and v['nearby_closed_orders']==1 for v in apple)
    assert len({v['possible_order'] for v in apple})==15
    assert all(v['order_created']>v['planted'] for v in apple)
    assert all(v['transaction_ids']=='' for v in apple)
    for tid,expected in [('5739165','875996'),('5790519','762077'),('5747159','876285'),('5782494','810021')]:
        item=next(v for v in results if v['forestry_id']==tid)
        assert item['transaction_ids']==expected
    orders=Counter(r['possible_order'] for r in results if r['possible_order'])
    assert [oid for oid,n in orders.items() if n>1]==['6413269']
    for r in results:
        oid=r['possible_order']
        if not oid:
            decision='no_unique_near_order'
        elif orders[oid]>1:
            decision='same_position_multiple_trees'
        elif r['planted'] in r['transaction_dates'].split('|'):
            decision='spatial_and_transaction_date_agree'
        elif r['transaction_dates']:
            decision='transaction_date_differs'
        else:
            decision='spatial_only'
        r['diagnostic']=decision
    return sorted(results,key=lambda v:(v['area'],v['planted'],v['forestry_id']))


def park(data):
    f=next(v for v in data['AF'] if v['system']=='X010-ZN07-BASEBALL-1')
    p=next(v for v in data['PARK'] if v['trackerid']=='6084')
    assert f['field_lighted'] is False and f['featurestatus']=='Active'
    assert p['currentphase']=='completed' and 'Lighting' in p['title']
    centroid=shape(f['multipolygon']).centroid
    gap=metres([centroid.x,centroid.y],[float(p['longitude']),float(p['latitude'])])
    assert gap<40
    legacy={r['physicalid']:r for r in data['BXPL']}
    new={r['physicalid']:r for r in data['BXBT']}
    assert all(legacy[str(i)]['plnt_seas']=='Spring12' for i in [98923,98924,98925])
    assert [new[str(i)]['plntseas'] for i in [98923,98924,98925]]==['Spring12','Fall18','Fall18']
    return dict(field1_centroid_to_tracker_m=round(gap,3),field1_status=f['featurestatus'],lighted=f['field_lighted'],
                tracker=p,registered=False,public=False)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('raw',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=load(args.raw)
    for filename,text in [('conflicts.csv',csv_text(conflicts(data))),('light_supports.csv',csv_text(street(data))),
                          ('plantings.csv',csv_text(trees(data))),('ballfield.json',json.dumps(park(data),indent=2)+'\n')]:
        file=HERE/filename
        if args.write:file.write_text(text)
        assert file.read_text()==text,filename
    print('Verified receipt bytes, 9 bounded genus conflicts, 49 dated plantings, support codes and park challenges.')


if __name__=='__main__':
    main()

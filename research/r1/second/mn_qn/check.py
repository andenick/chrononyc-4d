"""Offline consistency check. No image access, uploads or changes."""
from pathlib import Path
import csv
import json
D=Path(__file__).resolve().parent
read=lambda f:json.loads((D/f).read_text())
queue=csv.DictReader((D.parents[1]/'followup/queue.csv').read_text().splitlines())
ids={r['id'] for r in queue if r['priority']=='P0' and r['area'] in ('union_square','astoria_33_31')}
docs=(D.parents[3]/'docs/program/R1B_MN_QN.md').read_text()
assert len(ids)==12 and all(docs.count(i)==1 for i in ids)
receipts=read('receipts.json')
assert not receipts['export_allowed_public_tiles']
for q in receipts['queries']:
    assert not q['public_export'] and q['url'].startswith('https://')
    if q.get('http')==200:
        assert len(q['sha256'])==64
facts=read('facts.json')
assert len(facts['crosswalk'])==4
checks=[p for r in facts['crosswalk'] for p in r['address_id_number_side_parity_ok']]
assert len(checks)==10 and all(p[-1] for p in checks)
assert len(facts['lookup'])==9 and sum(map(len,facts['lookup'].values()))==3
for r in facts['addresses']:
    if r['bbl']=='4006160072':
        distances=r['footprint_distance_m']
        assert distances[r['bin']]==0 and max(distances.values())>13
assert next(p['number'] for p in facts['public_art'] if p['title']=='Abraham Lincoln')=='913'
assert [r['key']for r in read('catalog.json') if r['correct_pair']]==['hist-crossing']
for r in read('stress.json'):
    assert r['mirror_determinant']<0 and not r['accepted']
    if r['held_visible']:
        assert r['mirror_rmse_m']>r['raw_rmse_m'] and r['east20m_rmse_m']>r['raw_rmse_m']
print(len(ids),'P0 dispositions,',len(receipts['queries']),'new receipts,',len(checks),'parity checks')

# Optional private, read-only numerical replay. The ordinary command needs no cache.
if __name__=='__main__':
    import sys
    if len(sys.argv)==2:
        import hashlib
        import math
        from pyproj import Transformer
        from shapely.geometry import shape
        from shapely import transform
        scratch=Path(sys.argv[1])
        old,new=scratch/'r1-archives',scratch/'r1b-mnqn'
        for q in receipts['queries']:
            assert hashlib.sha256((new/q['key']).read_bytes()).hexdigest()==q['sha256']
        for key in ('QNST','FP','XFP','MON'):
            q=next(r for r in receipts['previous'] if r['key']==key)
            assert hashlib.sha256((old/key).read_bytes()).hexdigest()==q['sha256']
        load=lambda p:json.loads(p.read_text())
        project=Transformer.from_crs(4326,32618,always_xy=True).transform
        geom=lambda r:transform(shape(r["the_geom"]),project,interleaved=False)
        bins={r['bin']:geom(r) for key in ('FP','XFP') for r in load(old/key)}
        aps={r['addresspointid']:r for r in load(new/'CORNERS')}
        for r in facts['addresses']:
            ap=aps[r['addresspointid']]
            assert ap['bin']==r['bin'] and ap['full_street_name']==r['full_street_name']
            for b,distance in r['footprint_distance_m'].items():
                assert round(geom(ap).distance(bins[b]),3)==distance
        for r in facts['crosswalk']:
            line=next(f for f in load(old/'QNST') if f['physicalid']==r['physicalid'])
            (x,y),(u,v)=list(geom(line).geoms[0].coords)[:2]
            for ident,number,side,ok in r['address_id_number_side_parity_ok']:
                pt=geom(aps[ident])
                assert ((u-x)*(pt.y-y)-(v-y)*(pt.x-x)>0)==(side=='L')
                assert (int(number.split('-')[1])%2==1)==(side=='L')
        print('Private inputs and geometry replay passed')

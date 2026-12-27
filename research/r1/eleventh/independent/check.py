"""Offline receipt consistency and predeclared pass/fail controls. Python standard library."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def sha(file):
    return sha256(file.read_bytes()).hexdigest()


def load(file):
    return json.loads(file.read_bytes())


def verify(match,pitch):
    reasons=[]
    for key,code in [('forward','F'),('reverse','R'),('small','S')]:
        result=match[key]
        assert -1<=result['score']<=1
        if result['edge']:reasons.append(code+'-boundary')
        if result['score']<(.4 if code=='S' else .5):reasons.append(code+'-score')
        if code!='S':
            if result['rms']<.01:reasons.append(code+'-flat')
            if result['margin']<.1:reasons.append(code+'-ambiguous')
    dx,dy=match['delta_m']
    u,v=match['forward']['px']
    assert math.dist([dx,dy],[u*pitch[0],v*pitch[1]])<1e-5
    for key,sign,out in [('reverse',1,'cycle_m'),('small',-1,'scale_m')]:
        s,t=match[key]['px']
        assert math.isclose(math.hypot((u+sign*s)*pitch[0],(v+sign*t)*pitch[1]),match[out],abs_tol=3e-5)
    if match['cycle_m']>1:reasons.append('cycle')
    if match['scale_m']>1:reasons.append('support')
    assert match['reject']==reasons


def verify_all(folder):
    report=load(folder/'summary.json')
    assert report['design']==sha(HERE/'design.json') and not report['registration_accepted']
    assert 'F-flat' in report['negative']['flat']['reject']
    assert 'F-ambiguous' in report['negative']['periodic']['reject']
    assert set(report['areas'])==set(load(HERE/'design.json')['centers_m'])
    tally=Counter()
    for slug,area in report['areas'].items():
        path=folder/(slug+'.json')
        assert sha(path)==area['row_digest']
        rows=load(path)
        assert len(rows)==25+area['curb']['total']
        assert len({r['id'] for r in rows})==len(rows)
        for category,subset in [('grid',rows[:25]),('curb',rows[25:])]:
            passing=[r for r in subset if not r['match']['reject']]
            assert area[category]['passes']==[r['id'] for r in passing]
            assert area[category]['quadrants']==sorted({r['quad'] for r in passing})
        for row in rows:
            tally['probes']+=1
            verify(row['match'],area['pitch_m'])
            tally.update(row['match']['reject'])
            for key,item in row['controls'].items():
                verify(item,area['pitch_m'])
                if key in ['outside','east']:
                    assert item['reject']
                elif key=='fraction':
                    assert item['error_px']<=1
                    tally['uncertain_fraction']+=int(bool(item['reject']))
                else:
                    assert not item['reject'] and item['error_px']==0
                    assert item['forward']['px']==([3,4] if key=='right_up' else [-3,-4])
    print('Primary',dict(tally))
    if not (folder/'manual.json').exists():return
    manual=load(folder/'manual.json')
    assert manual['design']==sha(HERE/'manual-plan.json') and not manual['registration_accepted']
    assert set(manual['areas'])==set(report['areas'])
    inputs=[]
    for k,digest in manual['inputs'].items():
        file=HERE.parent/k/'points.json'
        assert sha(file)==digest
        inputs.extend(load(file))
    for slug,cases in manual['areas'].items():
        assert [row['id'] for row in inputs if row['slug']==slug]==[r['id'] for r in cases]
        for r in cases:
            if r['reason'] in ['missing','margin']:
                assert 'match' not in r
                continue
            verify(r['match'],report['areas'][slug]['pitch_m'])
            assert r['reason']==('failed' if r['match']['reject'] else 'candidate')
            assert math.isclose(math.dist(r['match']['delta_m'],r['manual_m']),r['discrepancy_m'],abs_tol=2e-6)
        print(slug,dict(Counter(r['reason'] for r in cases)))


def check_scene(folder):
    old=load(HERE/'jump-before.json')
    pan=load(HERE/'pan-before.json')
    baseline=load(HERE/'occlusion-before.json')
    rays=load(folder/'occlusion.json')
    desktop=load(folder/'desktop.json')
    phone=load(folder/'phone.json')
    assert desktop['app']==phone['app']==rays['index']
    assert old['app']==baseline['index']
    assert all(not t['errors'] for t in [old,desktop,phone,pan])
    sites=list(load(HERE/'design.json')['centers_m'])
    for r in (rays,baseline):
        assert set(r['areas'])==set(sites) and not r['accepted']
        assert sum(a['total'] for a in r['areas'].values())==58
        assert [sum(len(a['sweeps'][i]['blocked']) for a in r['areas'].values()) for i in range(5)]==[16,10,4,0,0]
        assert not any(a['sweeps'][4]['adjacent_1m'] for a in r['areas'].values())
    for i,slug in enumerate(sites):
        assert desktop['areas'][slug]['scene']==phone['areas'][slug]['scene']==rays['areas'][slug]['scene']
        assert phone['areas'][slug]['switch']==sites[(i+1)%len(sites)]
        for row in old['areas'][slug]['checks']:
            assert (row['center_occluder'] is not None)==(slug=='union_square')
        for row in pan['areas'][slug]['checks']:
            assert row['pan_m']>4 and row['caption']==row['after_pan']
        for receipt in (desktop,phone):
            area=receipt['areas'][slug]
            assert area['layout']['overflow']==0 and area['layout']['jumpBottom']<=receipt['viewport'][1]
            assert len(area['checks'])==2
            for j,row in enumerate(area['checks']):
                assert row['year']==(1996 if not j else 1924)
                assert row['id'] in row['caption'] and ('No older match' in row['caption'])==bool(j)
                assert row['overlay_ink'][1]>0 and bool(row['overlay_ink'][0])==bool(row['delta'])==bool(not j)
                assert not row['center_occluder'] and row['offset_px']<.0001 and row['target_error_m']<.00001
                assert not row['selected'] and not row['current'] and not row['record'] and not row['plan']
                assert row['layer']=='mass' and row['date']=='2026-12-26' and not row['modal']
                v=row['camera']
                assert math.dist([x-y for x,y in zip(v['xyz'],v['target'])],[84,-188,890])<1e-5
                if receipt is desktop:
                    assert row['pan_m']>4 and row['id'] not in row['after_pan']
    print('Scene checks verified',rays['index'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?',default=HERE)
    destination=parser.parse_args().folder
    verify_all(destination)
    if (destination/"desktop.json").exists():check_scene(destination)

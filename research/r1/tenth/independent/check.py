"""Verify paired receipts and challenge them against the two saved adverse controls."""
from argparse import ArgumentParser
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ORDINARY=['charlotte_st','eastern_pkwy','union_square','astoria_33_31']


def read(path):
    r=json.loads(path.read_text())
    assert not r['errors'] and list(r['areas'])==ORDINARY, path
    return r


def simple(r,old=False):
    areas=list(r['areas'].values())
    picks=[p for a in areas for p in a['picks']]
    assert len(picks)==14 and all(p['got']==p['want'] and p['visible']=='visible' for p in picks)
    blanks=[p['blank'] for p in picks if 'blank' in p]
    assert len(blanks)==8 and all(bool(b['id'])==bool(b['selection'])==old for b in blanks)
    expected=[(0,0,1,1),(0,int(old),1,int(old)),(0,0,int(old),1),(0,0,1)]
    for a,states in zip(areas,expected):
        assert tuple(d['selection']=='visible' for d in a['dates'])==states
    assert ('29.6 m' if old else '23.6 m') in areas[1]['dates'][2]['record']


def gaps(r,old=False):
    for area,year in zip(ORDINARY,[1941,1940,1940,1941]):
        a=r['areas'][area]
        assert a['edition']=='1947' and a['source_date']==f'{year}-07-01'
    trials=[q for a in r['areas'].values() for q in a['trials']]
    assert len(trials)==4 and all(q['off_frame_vertices'] for q in trials)
    assert [q['warning_matches'] for q in trials]==[not old,True,not old,not old]
    assert [q['area_m2'] for q in trials]==[423.494,0,758.139,227.437]


def paired(r,mobile=False):
    assert r['viewport']==([390,844] if mobile else [1440,900])
    for a,n,visible,count in zip(r['areas'].values(), [5,7,7,21], [18,1,2,60],[5,11,6,8]):
        assert len(a['picks'])==n and len(a['dates'])==(2 if mobile else count)
        assert a['reset_and_reopen'] and a['initial']['visible']==visible
        assert not a['initial']['bbox_only'] and not any(a['mask_touch_home'].values())
        assert all(a[k]['sha256']!=a['withheld_frame']['sha256'] for k in ('plan_frame','scene_frame'))
        assert a['dates'][0]['visible']=='' and a['dates'][-1]['present']
        assert len(a['withdrawn_clicks'])==2 and all(not t['id'] for t in a['withdrawn_clicks'])
    if not mobile:
        assert [d['phase'] for d in r['areas']['eastern_pkwy']['dates']]==[
            None,1892,None,None,1898,1898,None,1900,None,1901,1901]


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',nargs='?',type=Path,default=HERE)
    folder=parser.parse_args().folder
    simple(read(HERE/'baseline.json'),True)
    gaps(read(HERE/'gap-before.json'),True)
    x,y,z,w,n=[read(folder/(name+'.json')) for name in ['desktop','mobile','gaps','ordinary','navigate']]
    assert x['app']==y['app']==z['app']==w['app']==n['app']
    for slug in ORDINARY:
        assert len({r['areas'][slug]['scene'] for r in (x,y,z,w,n)})==1
        nav=n['areas'][slug]
        assert nav['first']==y['areas'][slug]['initial']['selection']['id'] and nav['reopened']
        rows=nav['css_y']
        assert rows['.caption'][1]<=rows['#review-scene'][0]<rows['#review-scene'][1]<=rows['.tools'][0]
        assert max(rows['.tools'][1],rows['#dates'][1])<=rows['#locator'][0]
    paired(x)
    paired(y,True)
    gaps(z)
    simple(w)
    print(x['app'],'verified')

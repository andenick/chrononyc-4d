"""Replay from untouched R1O B, R1I street outputs and pinned public packets."""
from angles import challenge
from survey import run
from screen import *


def evidence(scratch):
    cams = {k:measure(scratch,k) for k in (Q,M)}
    cams['east_15_side'] = measure(scratch,M,True)['buildings'][BANK]
    rays = challenge(scratch,cams)
    elev = run(scratch)
    for row in elev.values():
        assert row['difference_m']<1
        assert row['front']['below10']==0
        assert row['rear']['n']==row['rear']['below10']>=10
    north, south = (cams[Q]['buildings'][b] for b in (NE,SE))
    assert north['plan_margin_m']>8 and south['plan_margin_m']>10
    assert north['bearings'][0]['inside']==['4009007']
    assert south['bearings'][1]['first'][0]=='4008928'
    assert north['reframed'][0]['bearing']==194
    assert south['reframed'][0]['bearing']==16
    city = scratch/'r1p-atlas'
    facts = read(city/'DOH')
    for b in (NE,SE,BANK):
        item = cams[M if b==BANK else Q]['buildings'][b]
        assert {r['bbl'] for r in facts if r['bin']==b}=={item['bbl']}
        assert all(p['inside'] for p in item['ap'].values())
    # A sentinel date provides no evidence of the bank before 1907.
    assert any(r['inspection_date'].startswith('1900') and 'inspection_type' not in r
               and r['bin']==BANK for r in facts)
    assert {r.get('existing_height') for r in read(city/'JOB') if r['bin__']==BANK}=={'0','49','50'}
    return json.loads(json.dumps(dict(cameras=cams, rays=rays, heights=elev, accepted=False)))


if __name__=='__main__':
    assert __debug__
    result = evidence(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result,indent=2))
    else:
        assert result == read(HERE/'measurements.json')
        print('Pinned inputs and camera, address, plan, line and height checks replayed.')

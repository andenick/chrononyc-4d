"""Check packet receipts, prior predictions, and derived outcomes. No network."""
import json
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def fraction(row):
    n = row['interior']['n']
    return n / (n+row['surface']['n'])


def check():
    freeze, result, records = read('freeze'), read('results'), read('receipts')
    assert not result['public'] and not result['accepted']
    assert result['freeze'] == digest(HERE/'freeze.json') == '70ba689569d1159df88b4045e6089b9b2481217a8a0144782199f4764438e08d'
    assert freeze['design'] == digest(HERE/'design.json')
    assert freeze['profiles'] == digest(HERE/'profiles.py')
    assert freeze['train'] == result['9306']
    assert set(result['4920'])==set(result['9306'])
    assert len(records) == len({r['key'] for r in records}) == 144
    assert sum(r['http']==403 for r in records)==6
    for r in records:
        assert r['url'].startswith('https://') and not r['public_export']
        assert (r['http']==200) == bool(r['sha256'])
    d=result['4920']
    live=d['2010282']['surface']
    assert live['n']>=30 and abs(live['percentiles'][2]-5.46)<=1
    assert fraction(d['bldg_bx_charlotte_1565_ranch_1985'])-fraction(d['2010282'])>=.15
    arch=d['3347227']['surface']
    assert arch['n']>=30 and arch['percentiles'][1]<24.384 and arch['percentiles'][-1]>27.8
    assert 80<=result['span_4920']<=88 and max(result['offsets'])<=2
    for i in range(1,5):
        k='C'+str(i)
        assert d[k]['high_n']>=2 and 14<=d[k]['surface']['percentiles'][-1]<=19
        assert d[k+'N']['high_n']==0
    assert d['C1S']['high_n']>0
    for layer in ['9306','4920']:
        for mode in ['flat','sloping']:
            assert result['shadow_'+layer][mode]['residual']>1
    assert result['station']['2010282']['in_lot_fraction']==1
    assert result['station']['bldg_bx_charlotte_1565_tenement_1924']['in_lot_fraction']==0
    if len(sys.argv)>1:
        root=Path(sys.argv[1]).resolve()
        for r in records:
            if not r['sha256']:
                continue
            path=root/r['key']
            assert path.stat().st_size==r['bytes'] and digest(path)==r['sha256']
        rows=json.loads((root/'dof1').read_text())
        assert len(rows)==10
        assert all(r['housenum_lo']=='1565' and r['yrbuilt']=='1985' and float(r['bld_story'])==1
                   and float(r['bld_frt'])==48 and float(r['bld_dep'])==24 for r in rows)
        scenes={'charlotte_st':'637611007bc12ad871c0cf96d678dacdbc2d4db101a9ffb67fad68a17a103f15',
                'eastern_pkwy':'fd48490549c0a20bda26365b85a1db78fe6cbf4305ddcb1cef02fc27c4a22bfd'}
        for slug,expected in scenes.items():
            path=root.parent/'r1e/pack/review'/slug
            assert digest(path/'scene.json')==expected
            for y,img in json.loads((path/'scene.json').read_text())['images'].items():
                if y in ('1924','1951','1996','2024'):
                    assert digest(path/(y+'.webp'))==img['sha256']
        from measure import compute
        assert compute(root)==result
    print('Forecast and shadow warnings verified. No historical acceptance.')


if __name__ == '__main__':
    check()

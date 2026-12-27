"""Review the fixed access counterexamples and the observed grade contrasts."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def check():
    result = json.loads((HERE / 'measurements.json').read_text())
    assert not result['public'] and not result['accepted']
    assert result['poses']['MN_030_38']['road'] == '12350002013'
    assert result['poses']['MN_030_38']['permit'] == []
    assert '443' in result['poses']['MN_030_27']['permit']
    assert '443' in result['poses']['MN_045_30']['permit']
    assert result['poses']['MN_210_18']['play']
    assert result['poses']['MN_090_90']['curb_m'] < .5
    for layer in ['9306', '4920']:
        data = result['profiles'][layer]
        assert data['MN_090_90']['n'] == 0
        assert data['MN_030_27']['n'] >= 5
        for name in ['BK_315_40','BK_315_60','BK_315_72']:
            assert data[name]['n'] >= 5
        assert data['BK_315_40']['median'] > data['BK_315_60']['median'] + 1
        assert data['BK_315_60']['median'] > data['BK_315_72']['median'] + .8
        assert data['BK_315_60']['p90'] - data['BK_315_60']['p10'] < .10
        assert data['BK_315_72']['p90'] - data['BK_315_72']['p10'] > .20
        assert result['angles'][layer]['60']['ground_deg'] < 0 < result['angles'][layer]['72']['ground_deg']
    receipts = json.loads((HERE / 'receipts.json').read_text())
    assert len(receipts) == len({r['key'] for r in receipts})
    for r in receipts:
        assert r['url'].startswith('https://') and not r['public_export']
        assert (r.get('http') == 200) == bool(r['sha256'])
    if len(sys.argv) > 1:
        from replay import measure
        assert measure(Path(sys.argv[1])) == result
    print('Sightline checks passed. Historical and public access holds retained.')


if __name__ == '__main__':
    check()

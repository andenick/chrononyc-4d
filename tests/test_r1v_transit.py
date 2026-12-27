"""Check frozen control receipts and fail closed on wrong, swapped or stale media."""
from base64 import b64decode
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image
import pytest

SCRIPTS = Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
try:
    from r1v_book import TRIAL, diagnostic
    from r1u_coverage import build
finally:
    sys.path.pop(0)


def receipt(key):
    return json.loads((TRIAL/(key+'.json')).read_text())


def test_unrelated_pixels_and_cross_layer_resets():
    a,b,c=[receipt(name) for name in 'abc']
    isolation=receipt('isolation')
    assert not any(stage['errors'] for stage in (a,b,c))
    assert len(isolation)==40 and sum(isolation.values())==320
    for code in ('bx','bk'):
        original,guarded,clipped=[d['areas'][code]['cases'] for d in (a,b,c)]
        assert len(original)==20 and original.keys()==guarded.keys()==clipped.keys()
        assert sum(row['fail'] for row in original.values())==10
        for name,row in clipped.items():
            assert original[name]['off']==guarded[name]['off']==row['off']
            assert not row['fail'] and row['comparison']==0
            delta=guarded[name]['changed']-row['changed']
            assert delta==isolation[code+'/'+name]
            assert delta in (0,40) and (not delta or code=='bk')
        for k in ('1899','1951','base1951','base1996','base2024','all2024','zero','year','within','layer'):
            assert clipped[k]['changed']==0
        for k in ('1900','1924','1940','1941','1948','1950','clock','through','lens'):
            assert clipped[k]['changed']>0


def test_d_controls():
    data=receipt('state-d')
    checks=data['checks']
    assert len(checks)==19 and all(s['pass'] for s in checks.values()) and not data['errors']
    for key in ('tree','switch','modern','low','outside','hidden','detail'):
        assert not any(checks[key][k] for k in ('enabled','checked','badge'))
    for key in ('within','returned','separated','restored','opacity','back'):
        assert checks[key]['enabled'] and not checks[key]['checked']
    assert 'hidden by comparison' in checks['comparison']['badge']


def test_mask_and_integrity(tmp_path):
    row=dict(fail=False,comparison=0,changed=1)
    im=Image.new('RGB',(6,6))
    for k in ('off','on'):
        if k=='on':
            im.putpixel((2,1),(0,0,1))
        temp=BytesIO()
        im.save(temp,format='PNG')
        row[k]=sha256(temp.getvalue()).hexdigest()
        (tmp_path/(row[k]+'.png')).write_bytes(temp.getvalue())
    result=diagnostic(tmp_path,row)
    mask=Image.open(BytesIO(b64decode(result['diff'].split(',')[1])))
    assert mask.getbbox()==(2,1,3,2)
    for change in [dict(changed=2),dict(fail=True),dict(comparison=1),dict(off=row['on'])]:
        with pytest.raises(ValueError):
            diagnostic(tmp_path,{**row,**change})
    (tmp_path/(row['on']+'.png')).write_bytes(b'invalid')
    with pytest.raises(ValueError, match='Frame changed'):
        diagnostic(tmp_path,row)


def test_transit_does_not_certify_coverage(tmp_path):
    build(tmp_path,transit=True)
    with (tmp_path/'matrix.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==480 and all(r['status']=='open' for r in rows)
    with (tmp_path/'observations.csv').open() as f:
        notes=[r for r in csv.DictReader(f) if r['report'].startswith('R1V_')]
    assert len(notes)==17 and {r['id'][:2] for r in notes}=={'BX','BK','MN','QN'}
    assert all(r['status']=='open' and r['next_check'] for r in notes)

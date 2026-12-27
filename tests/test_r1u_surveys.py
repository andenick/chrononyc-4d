"""Fail closed on unsupported map comparisons and premature historical acceptance."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
try:
    from r1u_coverage import build, load
    from r1u_sheets import HERE, PINS, check, widen
finally:
    sys.path.pop(0)


def test_both_editions_and_extent():
    a,b = [json.loads((HERE/f'{stage}.json').read_text()) for stage in 'ab']
    assert len(a) == len(b) == 4 and set(a)==set(b)==set(PINS['scenes'])
    for slug,row in b.items():
        north = slug in ('charlotte_st','astoria_33_31')
        assert row['file']==('472515.pdf' if north else '8033200.tif')
        assert not row['registered'] and row['early']==a[slug]['early']
        x,y,u,v = row['early']['extent']
        bigger = widen((x,y,u,v),row['early']['crs'],north)
        assert bigger==row['context']['extent']
        assert np.allclose([(x-bigger[0])/(u-x),(v-bigger[1])/(v-y)], [.625,1.625])
        with pytest.raises(ValueError,match='nominal'):
            widen((x,y,u,v),row['early']['crs'],not north)


def test_replacement_refused(tmp_path):
    f = tmp_path/'472515.pdf'
    f.write_bytes(b'other scan')
    with pytest.raises(ValueError,match='Unverified'):
        check(f,PINS['sources'][f.name]['sha256'])


def test_matrix_preserves_unknown_cells_and_multiple_observations(tmp_path):
    build(tmp_path)
    with (tmp_path/'matrix.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len({r['id'] for r in rows})==len(rows)==480
    assert {r['status'] for r in rows}=={'open'}
    counts=[int(r['R1T_R1U_observations']) for r in rows]
    assert counts.count(0)==429 and sum(counts)==52 and max(counts)==2


def test_no_silent_credit_or_duplicate(tmp_path):
    src=HERE/'review.csv'
    with pytest.raises(ValueError,match='Duplicate'):
        load([src,src])
    for bad in ('approved','accepted',''):
        target=tmp_path/'bad.csv'
        target.write_text(src.read_text().replace(',open\n',','+bad+'\n'))
        with pytest.raises(ValueError,match='promoted'):
            load([target])

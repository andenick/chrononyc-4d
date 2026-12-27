"""Preserve evidence and avoid promoting transport QA into geometry approvals."""
import json
from pathlib import Path
import runpy

import numpy as np
from PIL import Image
import pytest

ROOT=Path(__file__).resolve().parents[1]


def test_archive_triage_is_not_acceptance():
    script=runpy.run_path(str(ROOT/'scripts/r1_archives_check.py'))
    script['check']()
    decisions=json.loads((ROOT/'research/r1/archives/decisions.json').read_bytes())
    assert all(not row['accepted_for_geometry'] for row in decisions)


def test_private_compaction_preserves_each_channel(tmp_path,monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/'scripts'))
    script=runpy.run_path(str(ROOT/'scripts/r1_compact.py'))
    original=tmp_path/'original.png'
    source=np.random.default_rng(12).integers(0,256,(21,32,4),dtype=np.uint8)
    source[6,6,3]=0
    Image.fromarray(source).save(original)
    script['encode'](original,tmp_path/'review.webp')
    with Image.open(tmp_path/'review.webp') as check:
        assert np.array_equal(np.array(check),source)
    with pytest.raises(ValueError):
        script['compact'](tmp_path,ROOT/'viewer/public')


def test_extent_audit_separates_edges_from_fully_covered(tmp_path):
    script=runpy.run_path(str(ROOT/'scripts/r1_extent_audit.py'))
    for slug in script['AREAS']:
        folder=tmp_path/'review'/slug
        folder.mkdir(parents=True)
        records=[{'name':'test','id':'a','kind':'monument','point':[1,1]},
                 {'name':'test','id':'b','kind':'monument','point':[3,3]},
                 {'name':'test','id':'c','kind':'building','parts':[[[[0,0],[4,0],[4,1],[0,1],[0,0]]]]}]
        (folder/'scene.json').write_text(json.dumps(dict(records=records,box=[0,0,2,2])))
    result=list(script['rows'](tmp_path))
    assert [r['extent'] for r in result]==['inside','outside','edge']*4
    assert result[2]['overlap_fraction']==.5
    assert result[2]['east_needed_m']==2
    assert all(r['historical_match']=='unverified' for r in result)


def test_gallery_register_requires_every_distinct_view():
    script=runpy.run_path(str(ROOT/'scripts/r1_gallery.py'))
    frames=[dict(area=area,width=w,label=label,frame=f'{w}-{area}-{label}.png',accepted=False)
            for area in script['AREAS'] for w in (390,1440) for label in script['LABELS']]
    assert len(script['check_matrix'](frames))==48
    for changed in [frames[1:], frames[1:]+frames[1:2], [dict(frames[0],accepted=True),*frames[1:]],
                    [dict(frames[0],frame='../other'),*frames[1:]]]:
        with pytest.raises(ValueError):
            script['check_matrix'](changed)

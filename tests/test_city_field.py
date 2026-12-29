"""Rights, assignment and disclosure checks for seven-date evidence."""
from pathlib import Path
from io import BytesIO
import sys
from PIL import Image
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from city_frames import read, REG, YEARS, digest
    import city_field as field
    from city_scene_books import verify_capture
    from qa_city_scenes import schedule
finally:
    sys.path.pop(0)


def test_each_sample_has_seven_visual_notes():
    windows=read(REG/'frame-sources.json')['windows']
    notes=field.observations({w['code']:w for w in windows})
    assert len(notes)==262
    assert sum(map(len,notes.values()))==1834
    assert all(tuple(map(int,row))==tuple(YEARS) for row in notes.values())
    assert all(len(set(row.values()))==7 for row in notes.values())


def test_assignment_matches_borough_and_early_gaps():
    team=schedule(read(REG/'frame-sources.json')['windows'])
    assert {k:len(v) for k,v in team.items()}==dict(north=84,east=82,south=96)
    assert len({r['code'] for rows in team.values() for r in rows})==262
    assert 'QN0151' in {r['code'] for r in team['north']}
    assert all(r['kind']=='sample' for rows in team.values() for r in rows)
    assert 'MN1191' in {r['code'] for r in team['south'][:10]}


def test_new_images_respect_hold_list_and_route():
    early=read(REG/'areas-early.json')
    post=read(REG/'areas-postwar.json')
    assert len(early)==7 and len(post)==22
    assert {r['id'] for r in early+post if not r['preview_ok']}==field.HOLD
    assert all(r['public_export'] is False for r in early+post)
    assert all(r['exact_sample_match'] is False for r in post)
    assert all(not r['export_allowed_public_tiles'] for r in post)
    assert [r['code'] for r in post if r['id']=='1_12']==[None]
    assert len({r['sha256'] for r in early+post})==29


def test_six_crops_are_one_survey():
    info=read(REG/'harbor-1898.json')
    assert not info['approved_geometry'] and not info['public_export']
    assert info['manifest_sha256']==digest((REG/'frame-sources.json').read_bytes())
    assert info['scale']==62500 and info['edition']=='December 1898'
    assert set(info['controls'])==set(field.HARBOR) and len(info['controls'])==6
    assert len({r['map_detail_sha256'] for r in info['controls'].values()})==6


@pytest.mark.parametrize('bad_value', ['public_export','preview_ok'])
def test_held_item_cannot_be_enabled(tmp_path, monkeypatch, bad_value):
    record=next(r for r in read(REG/'areas-early.json') if r['id']=='hist-h28')
    record[bad_value]=True
    monkeypatch.setattr(field,'read',lambda file:[record])
    with pytest.raises(ValueError,match='Check reference'):
        field.additional(tmp_path,{},set())


def test_capture_rejects_wrong_source():
    stream=BytesIO()
    Image.new('RGB',(960,320),'white').save(stream,'JPEG')
    img=stream.getvalue()
    record=dict(sha256=digest(img),calls=1,outlines=0,volumes=0,zoom=.735)
    entry=dict(id='MN1191/2001',outlines=0,volumes=0)
    with pytest.raises(ValueError,match='Aerial mismatch'):
        verify_capture(record,img,entry,dict(white=1))
    with pytest.raises(ValueError,match='digest'):
        verify_capture(record,img+b'X',entry,dict(white=1))
    with pytest.raises(ValueError,match='ledger'):
        verify_capture(record,img,dict(entry,volumes=1),dict(white=1))


def test_campus_hold_survives_all_seven_dates():
    original=read(REG/'scene-strips.json')
    revised=read(REG/'scene-campus.json')
    assert original['passed'] and revised['passed'] and not revised['errors']
    assert revised['html']==read(REG/'scene-ui.json')['html']
    assert original['manifest']==revised['manifest']==digest((REG/'frame-sources.json').read_bytes())
    assert revised['campus'] and set(revised['captures'])=={'MN0902'}
    before=original['captures']['MN0902']
    after=revised['captures']['MN0902']
    ledger={f"MN0902/{r['year']}":dict(r) for r in before}
    field.corrected_counts(ledger)
    for old,new,y in zip(before,after,YEARS,strict=True):
        assert old['year']==new['year']==y
        affected=y in (1951,1996,2001,2006,2008)
        for k in ('outlines','volumes'):
            assert old[k]-new[k]==(3 if affected else 0)
            assert ledger[f'MN0902/{y}'][k]==new[k]
        assert (old['sha256']!=new['sha256'])==affected
    with pytest.raises(ValueError,match='Recheck'):
        field.corrected_counts(ledger)

"""The R1B job is bounded to approved replacement windows."""
from pathlib import Path
import runpy
import pytest

ROOT=Path(__file__).resolve().parents[1]


def module():
    return runpy.run_path(str(ROOT/'scripts/r1b_tiles.py'))


def test_bounded_tile_jobs():
    app=module()
    areas,jobs=app['plan']()
    assert 'bk_before' not in areas and len(areas)==5
    assert sorted(map(len,jobs))==[2,36,42,45,54,64]
    assert len(set().union(*jobs))==234
    assert sum(map(len,jobs))==243


def test_decode_rejects_invalid_data():
    with pytest.raises(ValueError):
        module()['validate'](b'broken')


def test_exact_source_pins_and_review_holds():
    import json
    from hashlib import sha256
    app=module()
    directory=app['OUT']
    receipt=(directory/'receipts.json').read_bytes()
    data=json.loads(receipt)
    review=json.loads((directory/'review.json').read_bytes())
    assert review['receipt_sha256']==sha256(receipt).hexdigest()
    assert all(o['public'] is False and o['registration_accepted'] is False for o in [data,review])
    app['verify_receipt'](data,review)
    for key,value in [('year',2025),('x',77215),('url','https://example.org'),
                      ('sha256','not a hash'),('path','../outside.tile')]:
        bad=dict(data,tiles=[dict(data['tiles'][0],**{key:value}),*data['tiles'][1:]])
        with pytest.raises(ValueError):
            app['verify_receipt'](bad,review)
    review['bands']['charlotte_st']['1924'][0]['end']=2049
    with pytest.raises(ValueError):
        app['verify_receipt'](data,review)


def test_opaque_source_checks_and_masks():
    import io
    from PIL import Image
    import json
    app=module()
    for size,color in [((255,256),(100,100,100,255)),((256,256),(10,20,30,0)),((256,256),(1,2,3,255))]:
        output=io.BytesIO()
        image=Image.new('RGBA',size,color)
        if color[-1]==0:
            image.putpixel((100,20),(255,255,255,255))
        image.save(output,format='PNG')
        with pytest.raises(ValueError):
            app['validate'](output.getvalue())
    summary=json.loads((app['OUT']/'diagnostics.json').read_bytes())
    assert len(summary)==20
    assert sum(d['excluded_pixels'] for d in summary)==172544
    assert sum(len(d['bands']) for d in summary)==5
    for row in summary:
        for b in row['bands']:
            assert all(b['start']<=i<b['end'] for i in b['peak_px'])


def test_corrupt_local_tile_never_silently_replaced(tmp_path,monkeypatch):
    app=module()
    run=app['run']
    catalog=run.__globals__
    monkeypatch.setitem(catalog,'TILES',tmp_path)
    monkeypatch.setitem(catalog,'known',lambda:({},{}))
    monkeypatch.setitem(catalog,'request_tile',lambda _:pytest.fail('unexpected retrieval'))
    tile=tmp_path/'1924/77191_98535.tile'
    tile.parent.mkdir()
    tile.write_bytes(b'changed')
    with pytest.raises(ValueError,match='Changed source'):
        run(fetch=False)
    assert tile.read_bytes()==b'changed'
    assert not (tmp_path/'receipts.json').exists()

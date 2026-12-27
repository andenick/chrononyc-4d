"""All GLB vertices must lie in corrected leaf boxes under the original ENU transform."""
import json
from pathlib import Path
import runpy
import shutil
import struct

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'viewer/public'


def api():
    return runpy.run_path(str(ROOT / 'scripts/r1_pilots_bounds.py'))


def test_private_copy_contains_every_vertex(tmp_path):
    bounds = api()
    shutil.copytree(PUBLIC/'tilesets', tmp_path/'tilesets')
    report = bounds['fix_private_bounds'](tmp_path)
    expected = {'charlotte_st': (183,183,2.95), 'eastern_pkwy': (96,96,25.3)}
    for slug,zone in bounds['ZONES'].items():
        survey=report[slug]
        assert (survey['checked'],survey['changed'],survey['max_outside_m']) == expected[slug]
        folder=tmp_path/'tilesets'/zone
        result=json.loads((folder/'tileset.json').read_text())
        original=json.loads((PUBLIC/'tilesets'/zone/'tileset.json').read_text())
        root=result['root']
        for old,new in zip(original['root']['children'],root['children'],strict=True):
            b=new['boundingVolume']['box']
            old['boundingVolume']=new['boundingVolume']
            data=(folder/new['content']['uri']).read_bytes()
            n=struct.unpack_from('<I',data,12)[0]
            obj=json.loads(data[20:20+n])
            for prim in obj['meshes'][0]['primitives']:
                a=obj['accessors'][prim['attributes']['POSITION']]
                v=obj['bufferViews'][a['bufferView']]
                xyz=np.frombuffer(data,dtype='<f4',count=a['count']*3,
                                  offset=28+n+v['byteOffset']).reshape(-1,3)
                for box in (b,root['boundingVolume']['box']):
                    for i,col in enumerate((xyz[:,0],-xyz[:,2],xyz[:,1])):
                        assert col.min()>=box[i]-box[3+4*i]-1e-5
                        assert col.max()<=box[i]+box[3+4*i]+1e-5
        for i in range(3):
            assert root['boundingVolume']['box'][i] == original['root']['boundingVolume']['box'][i]
            assert root['boundingVolume']['box'][3+4*i] >= original['root']['boundingVolume']['box'][3+4*i]
        original['root']['boundingVolume'] = root['boundingVolume']
        assert result == original
    rerun=bounds['fix_private_bounds'](tmp_path)
    assert sum(x['changed'] for x in rerun.values())==0


def test_reject_source_alias_and_broken_glb(tmp_path):
    bounds=api()
    fix=bounds['fix_private_bounds']
    with pytest.raises(ValueError):
        fix(PUBLIC)
    (tmp_path/'tilesets').symlink_to(PUBLIC/'tilesets',target_is_directory=True)
    with pytest.raises(ValueError):
        fix(tmp_path)
    (tmp_path/'tilesets').unlink()
    shutil.copytree(PUBLIC/'tilesets',tmp_path/'tilesets')
    files=list((tmp_path/'tilesets').glob('*/tileset.json'))
    before=[p.read_bytes() for p in files]
    next((tmp_path/'tilesets'/bounds['ZONES']['eastern_pkwy']/'meshes').glob('*.glb')).write_bytes(b'glTF')
    with pytest.raises(ValueError):
        fix(tmp_path)
    assert [p.read_bytes() for p in files]==before

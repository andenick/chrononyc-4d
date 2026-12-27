"""The private rebuilt meshes must preserve observed geometry and explicit uncertainty."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
import shutil

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT/'viewer/public'
ZONE = 'pilot_zone_a_charlotte_st'


def test_private_rebuilt_geometry(tmp_path):
    audit = runpy.run_path(str(ROOT/'scripts/r1_pilots.py'))
    api = runpy.run_path(str(ROOT/'scripts/r1_pilots_ranch.py'))
    shutil.copytree(PUBLIC/'tilesets',tmp_path/'tilesets')
    shutil.copytree(PUBLIC/'data',tmp_path/'data')
    summary = api['fix_private_ranches'](tmp_path)
    assert summary['changed'] == 144
    assert summary['introduced_overlaps'] == 0
    assert summary['min_iou'] > .9999
    folder = tmp_path/'tilesets'/ZONE
    original = PUBLIC/'tilesets'/ZONE
    manifest = json.loads((folder/'tileset.json').read_text())['root']
    mat = np.array(manifest['transform']).reshape(4,4).T
    mini = audit['load']('charlotte_st')['mini']
    roof = Counter()
    roof_error = []
    for tile in manifest['children']:
        uid = tile['extras']['building_uid']
        uri = tile['content']['uri']
        blob = (folder/uri).read_bytes()
        old = (original/uri).read_bytes()
        if tile['extras']['condition_state']!='rebuilt' or tile['extras']['is_curated_historical']:
            assert old == blob
            continue
        assert old != blob
        parts = audit['ground_boxes'](blob,mat)
        assert len(parts) == 1
        source = audit['projected'](mini[uid]['geometry'])
        assert source.hausdorff_distance(parts[0]) < .002
        size = int.from_bytes(blob[12:16],'little')
        doc = json.loads(blob[20:20+size])
        meta = doc['asset']['extras']
        assert meta['export_allowed_public_tiles'] is False
        assert meta['building_uid'] == uid
        roof[meta['roof_assumption']] += 1
        roof_area = 0.0
        for prim, (vertices,indices,color) in zip(doc['meshes'][0]['primitives'],audit['arrays'](blob),strict=True):
            assert vertices[:,1].max() <= tile['extras']['height_m']+.001
            name = doc['materials'][prim['material']]['name']
            a,b,c=vertices[indices].transpose(1,0,2)
            normals=np.cross(b-a,c-a)
            assert np.all(np.linalg.norm(normals,axis=1)>0)
            if name == tile['extras']['roof_material_id']:
                assert np.all(color[:,3]==0)
                assert np.all(normals[:,1]>0)
                roof_area += float(normals[:,1].sum()/2)
            elif name == tile['extras']['base_material_id'] or tile['extras']['bldgclass']!='A2':
                assert np.all(color[:,3]==0)
        roof_error.append(abs(roof_area/parts[0].area-1))
    assert max(roof_error)<.001
    assert roof == {'approximate_gable':100,'approximate_flat':44}
    assert api['fix_private_ranches'](tmp_path)['changed']==0
    check = audit['measure']
    bounds = runpy.run_path(str(ROOT/'scripts/r1_pilots_bounds.py'))
    bounds['fix_private_bounds'](tmp_path)
    for tile in json.loads((folder/'tileset.json').read_text())['root']['children']:
        assert check(tile,(folder/tile['content']['uri']).read_bytes())[0].max()==0


def test_private_ranch_guard(tmp_path):
    api = runpy.run_path(str(ROOT/'scripts/r1_pilots_ranch.py'))
    with pytest.raises(ValueError):
        api['fix_private_ranches'](PUBLIC)
    shutil.copytree(PUBLIC/'tilesets',tmp_path/'tilesets')
    shutil.copytree(PUBLIC/'data',tmp_path/'data')
    mesh = tmp_path/'tilesets'/ZONE/'meshes/bldg_bx_b2966_2010282.glb'
    mesh.unlink()
    mesh.symlink_to(PUBLIC/mesh.relative_to(tmp_path))
    other = mesh.parent/'bldg_bx_b2966_2010279.glb'
    digest = sha256(other.read_bytes()).hexdigest()
    with pytest.raises(ValueError):
        api['fix_private_ranches'](tmp_path)
    assert sha256(other.read_bytes()).hexdigest()==digest

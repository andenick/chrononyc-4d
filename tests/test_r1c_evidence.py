"""Hold historical acceptance independently of technical checks."""
import csv
import importlib
import json
from pathlib import Path
import struct

import numpy as np
import pytest

from chrononyc.hero_landmarks_lod3 import build_soldiers_sailors_arch_lod3, build_central_library_lod3


def primitives(file):
    data = file.read_bytes()
    size = struct.unpack_from("<I",data,12)[0]
    model = json.loads(data[20:20+size])
    assert model['meshes']
    for group in model['meshes'][0]['primitives']:
        def values(attr, columns):
            a = model['accessors'][group['attributes'][attr]]
            v = model['bufferViews'][a['bufferView']]
            assert a['componentType'] == 5126
            return np.frombuffer(data, '<f4', a['count']*columns,
                                 offset=28+size+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,columns)
        yield model['materials'][group['material']]['name'], values('POSITION',3), values('COLOR_1',4)[:,3]


@pytest.mark.parametrize("year", [1892,1898,1900,1901])
def test_section_aperture_and_groups(tmp_path, year):
    f = build_soldiers_sailors_arch_lod3(tmp_path/'test.glb', yaw_rad=0, study_year=year)
    flags = set()
    for mat, pos, alpha in primitives(f):
        assert np.all(alpha == 0)
        x,y,z = pos.T
        if 'verdigris' in mat:
            assert year >= 1898 and y.max() > 29
            flags.add('roof')
            south = (z > 6) & (y < 12)
            if any(x[south]<0):
                flags.add('west')
            if any(x[south]>0):
                flags.add('east')
            assert not any(z < -6)
        if 'granite' in mat:
            assert min(abs(x[y==0])) == pytest.approx(35*.3048/2)
            assert y[(abs(x)<.001)&(abs(z)==6)].min() == pytest.approx(50*.3048)
            assert any(z<-8) and any(z>8)
    assert flags == {label for label,date in [('roof',1898),('west',1900),('east',1901)] if year>=date}


def test_unknown_phase_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        build_soldiers_sailors_arch_lod3(tmp_path/'test.glb',study_year=1896)


def test_library_screen(tmp_path):
    f = build_central_library_lod3(tmp_path/'lib.glb',yaw_rad=0,portal_study=True)
    mats = list(primitives(f))
    for name,pos,alpha in mats:
        if 'cast_iron' not in name:
            assert np.all(alpha == 0)
        else:
            assert np.any(np.isclose(alpha,.6))
            # The portal center in this local frame cannot host a wing slot.
            assert not any((abs(pos[:,0]-19.05)<6)&(pos[:,2]<-44)&(alpha!=0))
    trim, = [pos for name,pos,_ in mats if 'gilded' in name]
    # Identify 15 recessed brass frames by their shared front plane.
    panel=trim[np.isclose(trim[:,2],trim[:,2].min()+.11,atol=.002)]
    assert len(np.unique(panel[:,0].round(3)))==6
    assert len(np.unique(panel[:,1].round(3)))==10


def test_complete_queue_rejects_empty_receipts(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root/'scripts'))
    api=importlib.import_module('r1c_findings')
    with (root/'research/r1/followup/queue.csv').open() as file:
        todo = list(csv.DictReader(file))
    joined=api.investigations(todo)
    assert len(joined)==48
    assert all(not item['historical_approval'] for item in joined.values())
    with pytest.raises(ValueError):
        api.checked([dict(id='fake',evidence=[])],[],{'fake'},'BK')

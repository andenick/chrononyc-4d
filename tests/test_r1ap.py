"""New map and catalog controls. No test network or user files."""
from pathlib import Path
import sys
import subprocess
import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'research/r1/fortysecond'
sys.path.insert(0,str(ROOT/'scripts'))
try:
    from r1ap_map import canvas,outline
    from r1ah_catalog import build,register,locations,link,classify,GROUPS
    from r1ap_pages import searchable,WARNINGS
finally:
    sys.path.pop(0)


def test_open_register(tmp_path):
    build(tmp_path,followups=True)
    reg=register(tmp_path,'R1AP')
    earlier=('thirtysixth','thirtyseventh','thirtyeighth','thirtyninth','fortieth','fortyfirst')
    classify(reg,*(D.parent/f for f in earlier),D)
    link(reg,locations(D/g/'trace.csv' for g in GROUPS),{},'R1AP_')
    cells=[c for group in reg.values() for c in group]
    assert len(cells)==480 and sum(bool(c['notes']) for c in cells)==352
    assert sum(len(c['notes']) for c in cells)==716
    notes=[n for c in cells for n in c['notes'] if n['report'].startswith('R1AP_')]
    assert len(notes)==31 and all(n['status']=='open' and n['trace'] for n in notes)
    assert sum(n['scope']=='rejected' for n in notes)==17
    traces=[r for n in notes for r in n['trace']]
    assert len(traces)==52 and len({t['sha256'] for t in traces})==33
    assert set(WARNINGS)<={t['sha256'] for t in traces}


def test_discovery():
    html=searchable()
    assert 'fetch(' not in html and 'enter(key,i)' in html
    assert all(h in html for h in WARNINGS)


def test_ambiguity_and_footprints():
    subprocess.run(['node','--input-type=module','-e',"""
        import {validFootprints,pickFootprint} from './src/scene/FootprintData.ts';
        import {readFileSync} from 'node:fs';
        import assert from 'node:assert/strict';
        function read(file){return JSON.parse(readFileSync('./public/data/'+file,'utf8'))}
        for(const pilot of read('pilots_manifest.json').pilots){
          const data=read(pilot.pilot_slug+'_buildings.geojson');
          assert(validFootprints(data,pilot));
          for(const edit of [x=>x.features.pop(),
            x=>x.features[0]=x.features[1],
            x=>x.features[0].properties.valid_from_iso='9999-01-01',
            x=>x.features[0].properties.building_uid='wrong',
            x=>x.features[0].geometry.coordinates[0][0][0][1]=Infinity]){
            const broken=structuredClone(data); edit(broken);
            assert.equal(validFootprints(broken,pilot),false);
          }
        }
        const a={properties:{building_uid:'a'}},b={properties:{building_uid:'b'}};
        assert.equal(pickFootprint([a],()=>[b]),'a');
        assert.equal(pickFootprint([a,b],()=>[a]),null);
        assert.equal(pickFootprint([],()=>[a,b]),null);
        assert.equal(pickFootprint([],()=>[a,a]),'a');
        assert.equal(pickFootprint([],()=>[]),null);
    """],cwd=ROOT/'viewer',check=True)


@pytest.mark.parametrize('edges',[(0,0),(0,1),(1,0),(1,1)])
def test_panel_border(edges):
    im=np.full((194,324,3),[38,50,77],dtype=np.uint8)
    y,x=edges
    im[y:y+193,x:x+323]=[11,17,32]
    assert canvas(im).shape==(193,323,3)
    assert np.all(canvas(im)==[11,17,32])
    with pytest.raises(ValueError):canvas(im*0)


def test_map_change():
    ref=np.zeros((64,64,3),np.uint8)
    marked=ref.copy()
    marked[21:28,21:28]=255
    assert outline(ref,marked,[22,22])['white']==49
    with pytest.raises(ValueError):outline(ref,marked,[35,22])
    marked[46,46]=90
    with pytest.raises(ValueError):outline(ref,marked,[22,22])

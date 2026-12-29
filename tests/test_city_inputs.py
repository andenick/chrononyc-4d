"""Synthetic offline probes for the independent image and query replay."""
from io import BytesIO
from pathlib import Path
import runpy
from urllib.parse import urlencode
import base64

from PIL import Image
import pytest

qa = runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/qa_city_inputs.py'))


def test_wrong_layer_or_coordinates_rejected():
    url = 'https://data.cityofnewyork.us/resource/5zhs-2jue.json?' + urlencode({
        '$select':'the_geom,doitt_id,bin,mappluto_bbl,construction_year,height_roof',
        '$where':"intersects(the_geom,'POLYGON((10 20,30 20,30 40,10 40,10 20))')",
        '$limit':5000})
    qa['check_query'](url,[10,20,30,40],False)
    with pytest.raises(ValueError):
        qa['check_query'](url,[20,10,40,30],False)
    with pytest.raises(ValueError):
        qa['check_query'](url,[10,20,30,40],True)


@pytest.mark.parametrize('alpha',[0,255])
def test_white_is_not_transparent(tmp_path,alpha):
    url = qa['BASE']+'Ortho_1924_Mosaic/MapServer/tile/16/2/1'
    path = tmp_path/'1924-1-2.tile'
    image = Image.new('RGBA',(256,256),(255,255,255,alpha))
    image.save(path,format='PNG')
    digest = qa['digest'](path.read_bytes())
    flags = {'coverage':alpha/255,'white':alpha/255}
    if alpha:
        encoded = BytesIO()
        image.save(encoded,format='WEBP',quality=67,method=3)
        flags['src']=base64.b64encode(encoded.getvalue()).decode()
    frame = dict(code='test',z=16,left=256,top=512,size=256,frames={'1924':flags})
    args = (frame,'1924',{url:{'sha256':digest}},set(),{},tmp_path,tmp_path,{url:digest})
    row = qa['image_check'](*args)
    assert row['white_rows']==(256 if alpha else 0)
    flags['coverage']=1-alpha/255
    with pytest.raises(ValueError,match='flags'):
        qa['image_check'](*args)
    path.write_bytes(b'wrong tile')
    with pytest.raises(ValueError):
        qa['image_check'](*args)


def test_interior_vertices_ignore_cut_edges_and_detect_shift():
    frame = dict(z=16, left=2**23-128, top=2**23-128, size=256)
    source = dict(type='Polygon', coordinates=[[(0,0),(.1,.1),(-.1,.1),(0,0)]])
    visible = [[[[5000,5000],[0,0],[10000,0]]]]
    assert qa['interior_control'](frame,source,visible)==(1,0)
    visible[0][0][0][0]+=1
    assert qa['interior_control'](frame,source,visible)==(1,1)

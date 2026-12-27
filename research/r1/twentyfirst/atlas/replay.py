"""Read-only reconstruction of the NOAA review crops, and modern asset checks."""
from pathlib import Path
from hashlib import sha256
import io
import json
import sys
from xml.etree import ElementTree

from PIL import Image
from shapely.geometry import LineString, Polygon, Point

ROOT = Path(__file__).resolve().parent
CROPS = {
    'MAN': (13, [1160,4930,2110,5680]),
    'BL': (14, [1440,6400,2520,8000]),
    'HGA': (12, [220,1030,1160,1480]),
}


def read(p):
    return json.loads(p.read_bytes())


def h(p):
    return sha256(p.read_bytes()).hexdigest()


def crop(cache,k,z,box):
    info = ElementTree.parse(cache/(k+'-dzi')).getroot()
    assert int(info.get('TileSize')) == 1280 and int(info.get('Overlap')) == 1
    size = [int(info[0].get(v)) for v in ('Width','Height')]
    stride = 2**((max(size)-1).bit_length()-z)
    a,b,c,d=box
    canvas=Image.new('RGB',(c-a,d-b),'white')
    for x in range(a//1280,(c-1)//1280+1):
        for y in range(b//1280,(d-1)//1280+1):
            tile=Image.open(cache/f'{k}-{z}-{x}_{y}')
            canvas.paste(tile,(1280*x-a-int(x>0),1280*y-b-int(y>0)))
    buffer=io.BytesIO()
    canvas.save(buffer,format='JPEG',quality=95)
    hashed=sha256(buffer.getvalue()).hexdigest()
    assert hashed==h(cache/f'{k}{z}.jpg')
    return dict(source_size=size,scale=stride,preview_level=z,preview_box=box,
                nominal_source_box=[n*stride for n in box],size=list(canvas.size),sha256=hashed)


def run(s):
    cache=s/'r1u-atlas'
    for r in read(ROOT/'sources.json'):
        if r.get('sha256'):
            assert h(cache/r['key'])==r['sha256']
    output=dict(design=h(ROOT/'design.json'),sources=h(ROOT/'sources.json'),approved=False,
                crops={k:crop(cache,k,z,b)for k,(z,b)in CROPS.items()},assets={})
    for area in ['union_square','astoria_33_31']:
        path=s/'r1t/d/pack/review'/area
        scene=read(path/'scene.json')
        assets=dict(scene=h(path/'scene.json'))
        for year in ('1924','1951','2024'):
            assets[year]=h(path/(year+'.webp'))
            assert assets[year]==scene['images'][year]['sha256']
        output['assets'][area]=assets
        if area=='union_square':
            expansion=ROOT.parents[2]/'expansion/union_square.json'
            park,=[Polygon(p['geom'][0],p['geom'][1:])for p in read(expansion)['features']
                   if p['id']=='enfh-gkve-M089-0']
            point,=[Point(r['point'])for r in scene['records']if r['id']=='6rrm-vxj9-797-0']
            assert park.contains(point)
            # West-side test uses horizontal section at actual modern grid northing.
            chord=park.intersection(LineString([(-200,point.y),(200,point.y)]))
            left,_,right,_=chord.bounds
            assert point.x<(left+right)/2
            output['modern_only']=dict(xy=list(point.coords[0]),west_edge=round(left,2),
                                       east_edge=round(right,2),section_fraction=round((point.x-left)/(right-left),4),
                                       expansion=h(expansion))
    return output


def verify_stage(s, output):
    stage=s/'r1u/b'
    assert h(stage/'manhattan.jpg')==output['crops']['MAN']['sha256']
    m=read(stage/'maps.json')
    for slug in output['assets']:
        for label,file in [('context','wide.png'),('early','early.png')]:
            assert h(stage/slug/file)==m[slug][label]['sha256']
        assert not m[slug]['registered']
    print('R1U B image credit match and four map hashes reproduced.')


if __name__=='__main__':
    assert __debug__
    actual=run(Path(sys.argv[1]))
    if '--stage' in sys.argv:
        verify_stage(Path(sys.argv[1]), actual)
    if '--print' in sys.argv:
        print(json.dumps(actual,indent=2))
    else:
        assert actual==read(ROOT/'results.json')
        print('Three Coast Survey crops and six pack image receipts reproduced.')

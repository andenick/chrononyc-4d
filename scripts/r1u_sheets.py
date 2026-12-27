"""Project two USGS historical surveys into the private built viewer's fixed grids."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'research/r1/twentyfirst/maps'
PINS = json.loads((HERE/'pins.json').read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def check(p, pin):
    if digest(p) != pin:
        raise ValueError(f'Unverified input {p}')


def project(src, path, extent, code, size=768):
    path.parent.mkdir(parents=True, exist_ok=True)
    options = ['-oo','DPI=400'] if src.suffix == '.pdf' else []
    with TemporaryDirectory() as t:
        temp = Path(t)/'window.tif'
        subprocess.run(['gdalwarp','-q',*options,'-t_srs',f'EPSG:{code}','-te',*map(str,extent),
                        '-ts',str(size),str(size),'-r','bilinear','-et','0','-ovr','NONE',
                        '-dstalpha',src,temp],check=True)
        subprocess.run(['gdal_translate','-q','-of','PNG','-co','ZLEVEL=9',temp,path],check=True)
        path.with_suffix('.png.aux.xml').unlink(missing_ok=True)
    with Image.open(path) as im:
        if im.size != (size,size) or im.getchannel('A').getextrema() != (255,255):
            raise ValueError('Unsupported source bounds')
        return dict(sha256=digest(path),rgba=sha256(im.tobytes()).hexdigest(),
                    extent=extent,crs=code,size=size)


def widen(extent,code,north):
    x,y,u,v = extent
    dx,dy = (u-x)*.625,(v-y)*.625
    limits = [x-dx,y-dy,u+dx,v+dy]
    transform = Transformer.from_crs(code,4267,always_xy=True).transform
    low = 40.75 if north else 40.5
    for i in (0,2):
        for j in (1,3):
            lon,lat = transform(limits[i],limits[j])
            if not (-74 < lon < -73.75 and low < lat < low+.25):
                raise ValueError('Crosses nominal USGS sheet limits')
    return limits


def run(pack, source, out):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError('Keep outputs outside checkout')
    for name,row in PINS['sources'].items():
        check(source/name,row['sha256'])
    result = {}
    for slug,pin in PINS['scenes'].items():
        folder = pack/'review'/slug
        check(folder/'scene.json',pin)
        area = json.loads((folder/'scene.json').read_bytes())
        extent,code = area['extent'],area['crs']
        for row in area['images'].values():
            check(pack/row['path'],row['sha256'])
        old = area['images']['1947']
        if area['public'] or area['registration_accepted'] or extent != old['extent'] or code != old['crs']:
            raise ValueError('Unexpected area or reference')
        name = '472515.pdf' if slug in ('charlotte_st','astoria_33_31') else '8033200.tif'
        spec = project(source/name,out/slug/'early.png',extent,code)
        if spec != json.loads((HERE/'a.json').read_bytes())[slug]['early']:
            raise ValueError('Failed original grid comparison')
        limits = widen(extent,code,name=='472515.pdf')
        context = project(source/name,out/slug/'wide.png',limits,code,900)
        result[slug] = dict(file=name,early=spec,context=context,registered=False)
        print(slug,spec['sha256'],flush=True)
    (out/'maps.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('pack','source','out'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    run(args.pack,args.source,args.out)

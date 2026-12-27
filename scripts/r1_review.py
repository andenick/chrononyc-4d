"""Stage the review mode of the Vite viewer outside all static release trees."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from pyproj import Transformer
from chrononyc import expansion

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'viewer/public'
YEARS = (1924, 1951, 1996, 2024)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pilots():
    """Use each pilot's original Web Mercator image extent, before ground fit."""
    project = Transformer.from_crs(4326, 3857, always_xy=True).transform
    areas = []
    for p in read(PUBLIC / 'data/pilots_manifest.json')['pilots']:
        slug = p['pilot_slug']
        rect = p['orthos'][0]['enu_rect']
        geo = p['orthos'][0]['bounds_wgs84']
        if any(o['bounds_wgs84'] != geo or o['tiles_expected'] != o['tiles_fetched']
               or o['license_tier'] != 'open_gov_terms' for o in p['orthos']):
            raise ValueError('Unverified pilot grid or rights')
        w, s, e, n = box = [rect[k + '_m'] for k in ('west','south','east','north')]
        left, bottom = project(geo['west'], geo['south'])
        right, top = project(geo['east'], geo['north'])

        def local(pair):
            x, y = project(*pair)
            return [round(w+(e-w)*(x-left)/(right-left), 4),
                    round(s+(n-s)*(y-bottom)/(top-bottom), 4)]

        tiles = read(PUBLIC / p['tileset_url'])['root']['children']
        extras = {t['extras']['building_uid']: t['extras'] for t in tiles}
        records = []
        for f in read(PUBLIC / p['geojson_url'])['features']:
            key = f['properties']['building_uid']
            x = extras.pop(key)
            g = f['geometry']
            if g['type'] not in ('Polygon','MultiPolygon'):
                raise ValueError(key)
            shapes = g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
            parts = [[[local(pt) for pt in ring] for ring in poly] for poly in shapes]
            records.append(dict(id=key, name=x['display_name'], bin=x.get('bin'), bbl=x.get('bbl'),
                                kind='proxy' if 'charlotte_1565_' in key else 'pilot', parts=parts,
                                height=x['height_m'], source=x.get('lpc_landmark_id') or 'Pilot dossier',
                                start=x['valid_from_iso'], stop=x['valid_to_iso']))
            if x.get('has_hero_geometry') or x.get('is_curated_historical'):
                records[-1]['mesh'] = f"tilesets/{p['r2_subdir']}/meshes/{key}.glb"
        if extras or len(tiles) != len(records):
            raise ValueError('Tile and review identity mismatch')
        areas.append(dict(slug=slug, box=box, public=False, records=records))
    return areas


def survey(slug):
    area = expansion.read(slug)
    expansion.validate(area)
    records = []
    for f in area['features']:
        if f['kind'] not in ('building','historic','monument'):
            continue
        row = dict(f)
        coords = row.pop('geom')
        if f['kind']=='monument':
            row['point'] = coords
        else:
            row['parts'] = [coords]
        if row.get('bin') == '4430932':
            row['name'] = '32-17 31 AVE / 30-98 33 ST'
        records.append(row)
    return dict(slug=slug, public=False, box=area['box'], records=records)


def validate_receipt(area, year, r, sha):
    if (r['slug'] != area['slug'] or r['year'] != year or r['public'] is not False
            or r['registration_accepted'] is not False or r['box'] != area['box']
            or r['epsg'] != 32618 or r['invalid_pixels'] != 0 or r['png_sha256'] != sha
            or len(r['tiles']) != r['expected_tiles'] or not r['tiles']):
        raise ValueError('Mismatched aerial receipt')


def topo(slug, folder, archives, *, grid=None):
    # These are sheet editions. Printed margin dates describe the source epochs.
    central = slug in ('charlotte_st', 'astoria_33_31')
    src = archives / ('CENTRAL' if central else 'BROOKLYN')
    expected = ('6d0f5fe2f26fdc92784673b670a85e1528a2f06958f5b2f76cdd6730a3c47365' if central
                else '9a6b41d409a17934510d59d7f13d1517c4d35836633b22c6220986b0908a7952')
    if digest(src) != expected:
        raise ValueError('Unreviewed USGS edition')
    if grid is not None:
        code, bounds = grid
    elif slug in ('union_square', 'astoria_33_31'):
        code = 32618
        bounds = read(ROOT / f'research/r1/aerial/{slug}/1924.json')['bounds_utm_edges']
    else:
        code = 3857
        p = next(p for p in read(PUBLIC / 'data/pilots_manifest.json')['pilots'] if p['pilot_slug']==slug)
        b = p['orthos'][0]['bounds_wgs84']
        point = Transformer.from_crs(4326, code, always_xy=True).transform
        bounds = [*point(b['west'],b['south']), *point(b['east'],b['north'])]
    tif = folder / 'topo.tif'
    png = folder / '1947.png'
    subprocess.run(['gdalwarp','-q','-t_srs',f'EPSG:{code}','-te',*map(str,bounds),
                    '-ts','768','768','-r','bilinear','-dstalpha',src,tif],check=True)
    subprocess.run(['gdal_translate','-q','-of','PNG',tif,png],check=True)
    from PIL import Image
    with Image.open(png) as img:
        if img.getchannel('A').getextrema() != (255,255):
            raise ValueError('USGS map does not span the area')
    tif.unlink()
    png.with_suffix('.png.aux.xml').unlink(missing_ok=True)
    return dict(path=f'review/{slug}/1947.png',sha256=digest(png),source_sha256=expected,
                sheet=src.name,crs=code,extent=bounds)


def stage(destination, aerials, archives):
    destination = destination.resolve()
    if destination.is_relative_to(ROOT) or not (destination / 'index.html').is_file():
        raise ValueError('Use a dedicated private Vite review build outside the checkout')
    if (destination / 'review').exists():
        raise ValueError('Build a fresh version first')
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        work = Path(tmp)
        areas = pilots() + [survey('union_square'), survey('astoria_33_31')]
        for area in areas:
            slug = area['slug']
            folder = work / slug
            folder.mkdir()
            images = {}
            for year in YEARS:
                if slug in ('union_square','astoria_33_31'):
                    src = aerials / slug / f'{year}.png'
                    receipt = read(ROOT / f'research/r1/aerial/{slug}/{year}.json')
                    validate_receipt(area, year, receipt, digest(src))
                    target = folder / src.name
                    shutil.copyfile(src, target)
                else:
                    target = destination / f'orthos/{slug}_{year}.png'
                    if digest(target) != digest(PUBLIC / 'orthos' / target.name):
                        raise ValueError('Stale image')
                images[year] = dict(path=str(target.relative_to(work) if target.is_relative_to(work)
                                             else target.relative_to(destination)), sha256=digest(target))
                if target.is_relative_to(work):
                    images[year]['path'] = 'review/' + images[year]['path']
                    review = read(ROOT / f'research/r1/aerial/{slug}/review-{year}.json')
                    if review['source_png_sha256'] != images[year]['sha256']:
                        raise ValueError('Stale comparison')
                    images[year]['rmse'] = review['native']['rmse_m']
                    images[year]['excluded'] = review['excluded_pixels']
            images[1947] = topo(slug, folder, archives)
            area['images'] = images
            (folder / 'scene.json').write_text(json.dumps(area, separators=(',',':'), allow_nan=False))
            print(slug, len(area['records']), 'records', len(images), 'image layers')
        from r1_pilots_bounds import fix_private_bounds
        from r1_pilots_ranch import fix_private_ranches
        ranches = fix_private_ranches(destination)
        print({k:v for k,v in ranches.items() if k!='proofs'})
        (work / 'ranches.json').write_text(json.dumps(ranches, indent=2))
        bounds = fix_private_bounds(destination)
        print(bounds)
        (work / 'bounds.json').write_text(json.dumps(bounds, indent=2))
        work.rename(destination / 'review')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('aerials', type=Path)
    parser.add_argument('archives', type=Path)
    args = parser.parse_args()
    stage(args.destination, args.aerials, args.archives)

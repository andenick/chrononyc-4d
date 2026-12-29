"""Read-only check of the six original GeoPDFs against the private map cache.

Pass the directory containing sources/*.pdf and maps.json. Requires GDAL CLI
with PDF support, pyproj, numpy, shapely, scipy and Pillow. No network or files
are needed beyond the original cache and the two repository manifests.
"""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image
import pyproj
from scipy.ndimage import map_coordinates
from shapely import Polygon, contains_xy, from_wkt

REG = Path(__file__).resolve().parents[1] / 'research/citywide'
ENV = dict(os.environ, GDAL_PAM_ENABLED='NO', PROJ_NETWORK='OFF', GDAL_CACHEMAX='256')
pyproj.network.set_network_enabled(False)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def sha(raw):
    return sha256(raw).hexdigest()


def cli(*args):
    return subprocess.check_output(args, env=ENV)


def stats(v):
    a = np.array(v)
    return dict(n=int(a.size), rms=float(np.sqrt(np.mean(a*a))),
                p95=float(np.percentile(a, 95)), max=float(a.max()))


def sheet(path, scale, meta):
    check(not path.is_symlink() and sha(path.read_bytes()) == meta['sha256'], str(path))
    opts = ['-oo', f'DPI={72*scale}']
    doc = json.loads(cli('gdalinfo', '-json', *opts, path))
    crs = pyproj.CRS(doc['coordinateSystem']['wkt'])
    check(crs.geodetic_crs.to_epsg() == 4267, 'Expected a NAD27 scan registration')
    transform = pyproj.Transformer.from_crs(3857, crs, always_xy=True)
    border = from_wkt(doc['metadata']['']['NEATLINE'])
    x, dx, rx, y, ry, dy = doc['geoTransform']
    check(not rx and not ry and dx > 0 and abs(dx+dy) < 1e-8, 'Unexpected GDAL axes')
    # Compare the two ways of reading the PDF border, in projected meters.
    uv = np.array(meta['neatline']) * scale
    other = Polygon(uv * [dx, dy] + [x, y])
    check(border.is_valid and border.hausdorff_distance(other) < .01, 'Different clipping border')
    # Use GDAL's PDF driver for a second scan decode. No image files written.
    png = cli('gdal_translate', '-q', '-of', 'PNG', '-co', 'ZLEVEL=1', *opts,
              '-b', '1', '-b', '2', '-b', '3', path, '/vsistdout/')
    with Image.open(BytesIO(png)) as source:
        check(list(source.size) == doc['size'], 'Wrong scan dimensions')
        raster = np.asarray(source.convert('RGB'))
    return transform, border, (x, dx, y, dy), raster


def web_extent(row):
    # Start from the immutable geographic bounds, independent of slippy tile addressing.
    project = pyproj.Transformer.from_crs(4326, 3857, always_xy=True)
    w, s, e, n = row['bounds']
    x, y = project.transform(w, n)
    x2, y2 = project.transform(e, s)
    return (x+x2)/2, (y+y2)/2, x2-x, y2-y


def audit(root):
    raw = (REG/'early-sources.json').read_bytes()
    pin = json.loads(raw)
    base = (REG/'frame-sources.json').read_bytes()
    check(sha(base) == pin['prior'] and pin['public_export'] is False
          and pin['historical_approval'] is False, 'Wrong edition or release state')
    cases = pin['frames']
    media = json.loads((root/'maps.json').read_bytes())
    extents = {r['code']: web_extent(r) for r in json.loads(base)['windows']}
    check(len(extents) == 270 and set(cases) == set(extents) == set(media), 'Window coverage')
    check(len(pin['order']) == 6 and set(pin['order']) == set(pin['sheets']), 'Sheet coverage')
    side, scale = pin['side'], pin['scale']
    n = side*2
    mid = np.s_[n//4:3*n//4, n//4:3*n//4]
    # Full two-width context, sampled at pixel centers. No coarse rendering mesh.
    u = 2*(np.arange(n)+.5)/n - 1
    owners = {c: np.zeros((n, n), dtype=np.uint8) for c in cases}
    colors = {c: np.zeros((n, n, 3), dtype=np.uint8) for c in cases}
    center_errors, seam_codes, focus_seams, sheet_reports = {}, [], [], {}
    for order, key in enumerate(pin['order'], 1):
        meta = pin['sheets'][key]
        proj, edge, (x0, dx, y0, dy), scan = sheet(root/'sources'/f'{key}.pdf', scale, meta)
        left, bottom, right, top = edge.bounds
        found = []
        for code, (cx, cy, w, h) in extents.items():
            e, north = proj.transform(cx, cy, errcheck=True)
            part = cases[code]['parts'].get(key)
            # A conservative projected rectangle only rejects distant sheets.
            pad = 2*max(abs(w), abs(h))
            if not (left-pad <= e <= right+pad and bottom-pad <= north <= top+pad):
                check(not part, 'Distant sheet '+code)
                continue
            ax, ay = np.meshgrid(cx+w*u, cy+h*u)
            east, northing = proj.transform(ax, ay, errcheck=True)
            mask = contains_xy(edge, east, northing)
            check(bool(mask.any()) == bool(part), f'Sheet membership {key}/{code}')
            if not part:
                continue
            # Even an edge-only fragment stores the extrapolated center coordinate.
            a, b = part['center']
            err = np.hypot(x0+a*scale*dx-e, y0+b*scale*dy-north)
            found.append(float(err))
            center_errors[code+'/'+key] = float(err)
            check(err < .01, f'Center mismatch {code}/{key} {err:.4f} m')
            occupied = owners[code]
            overlap = np.count_nonzero(mask & (occupied != 0))
            mask &= occupied == 0
            totals = (int(mask.sum()), int(mask[mid].sum()), int(overlap))
            check(totals == (part['context'], part['inside'], part['overlap']),
                  f'Border mismatch {code}/{key} {totals}')
            occupied[mask] = order
            coords = [(northing[mask]-y0)/dy-.5, (east[mask]-x0)/dx-.5]
            for i in range(3):
                colors[code][:, :, i][mask] = map_coordinates(scan[:, :, i], coords, order=1)
        del scan
        op = proj.get_last_used_operation().description
        check('NAD27 to WGS 84 (4)' in op, 'Different datum operation '+op)
        sheet_reports[key] = stats(found)
    errors, shifted, flipped = {}, {}, {}
    for code, own in owners.items():
        check(own.all() and not cases[code]['missing'] and not cases[code]['context_missing'],
              'Uncovered cells '+code)
        if np.unique(own).size > 1:
            seam_codes.append(code)
        if np.unique(own[mid]).size > 1:
            focus_seams.append(code)
        check(sha(media[code].encode()) == cases[code]['webp'], 'Cache drift '+code)
        with Image.open(BytesIO(b64decode(media[code], validate=True))) as im:
            check(im.size == (side, side), 'Size drift '+code)
            actual = np.asarray(im.convert('RGB'), dtype=float)
        ref = np.asarray(Image.fromarray(colors[code]).resize((side, side), Image.Resampling.LANCZOS))
        errors[code] = float(np.abs(actual-ref).mean())
        shifted[code] = float(np.abs(actual[:, 12:]-ref[:, :-12]).mean())
        flipped[code] = float(np.abs(actual-ref[::-1]).mean())
    worst = max(errors, key=errors.get)
    return dict(public_export=False, historical_approval=False, manifest_sha256=sha(raw),
                gdal=cli('gdalinfo', '--version').decode().strip(), proj=pyproj.proj_version_str,
                windows=len(cases), context_pixels=n*n*len(cases), inside_pixels=side*side*len(cases),
                seams=seam_codes, inside_seams=focus_seams, sheet_center_error_m=sheet_reports,
                center_error_m=stats(list(center_errors.values())), worst_center=max(center_errors, key=center_errors.get),
                mean_rgb_mae=float(np.mean(list(errors.values()))), worst_rgb_mae=[worst, errors[worst]],
                seam_rgb_mae=stats([errors[c] for c in seam_codes]),
                controls_not_worse={label: [c for c in cases if scores[c] <= errors[c]]
                                    for label, scores in [('shift12', shifted), ('flip', flipped)]})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    print(json.dumps(audit(parser.parse_args().root), indent=2))

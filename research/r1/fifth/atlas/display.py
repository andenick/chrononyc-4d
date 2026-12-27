"""Independent plan reprojection to the private R1E rendering. No image fitting."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import MultiLineString, box

from reconcile import EXPANSION, geometry


def match(scene, area):
    source = json.loads((EXPANSION/f'{area}.json').read_text())['features']
    indexed = {f['id']:f for f in source}
    inventory = scene['inventory']
    assert len(source)==inventory['total']
    held = {f['id'] for f in source if f['kind']=='entrance'}
    assert len(held)==inventory['held']
    primary = {f['id'] for f in scene['records']}
    assert primary=={f['id'] for f in source if f['kind'] in ('building','historic','monument')}
    items = inventory['other']
    assert len(primary)+len(items)+len(held)==len(source)
    assert {f['id'] for f in items}==indexed.keys()-primary-held
    window = box(*scene['box'])
    paths = {}
    distances = []
    for item in items:
        original = indexed[item['id']]
        assert original['name']==item['name'] and original['source']==item['source']
        g = geometry(original)
        cut = (g.boundary if g.geom_type=='Polygon' else g).intersection(window)
        lines = MultiLineString(item['paths'])
        error = cut.hausdorff_distance(lines)
        assert error<.00008, (item['id'],error)
        distances.append(error)
        paths[item['id']] = [np.array(p.coords) for p in getattr(cut,'geoms',[cut])]
    print(area,len(primary),len(paths),len(held),'max clipped difference',max(distances))
    return paths


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project(scene, paths, row, shot, reference):
    assert digest(reference)==row['reference'] and digest(shot)==row['sha256']
    assert not row['accepted']
    img = cv2.imread(str(shot))
    c = row['canvas']
    ratio = img.shape[1]/row['width']
    x,y,w,h = (round(c[k])*int(ratio) for k in ('x','y','width','height'))
    stage = img[y:y+h,x:x+w]
    west,south,east,north = scene['box']
    hit = ''
    if row['pose']:
        pose = row['pose']
        cx,cy = pose['center']
        theta = -pose['north']
        scale = pose['span']/w
    else:
        features = paths[row['key']]
        pts = np.concatenate(features)
        cx,cy = (pts.min(axis=0)+pts.max(axis=0))/2
        dx,dy = np.ptp(pts,axis=0)
        theta = 0
        base = max((east-west)/w,(north-south)/h)*1.06
        scale = max(base/16,max(dx*1.6,55)/w,max(dy*1.85,55)/h)
        mask = np.zeros(stage.shape[:2],np.uint8)
        for line in features:
            projected = (line-[cx,cy])/[scale,-scale]+[w/2-.5,h/2-.5]
            cv2.polylines(mask,[np.rint(projected).astype(np.int32)],False,255)
        orange = cv2.inRange(stage,(38,111,252),(44,117,255))
        distance = cv2.distanceTransform(255-orange,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
        hit = round(float((distance[mask>0]<=3).mean()),5)
    sy,sx = np.mgrid[round(h*.28):round(h*.76):2,round(w*.1):round(w*.9):3]
    du,dv = (sx+.5-w/2)*scale,(h/2-sy-.5)*scale
    u = cx+du*math.cos(theta)-dv*math.sin(theta)
    v = cy+du*math.sin(theta)+dv*math.cos(theta)
    src = cv2.imread(str(reference),cv2.IMREAD_GRAYSCALE)
    px = (u-west)*src.shape[1]/(east-west)-.5
    py = (north-v)*src.shape[0]/(north-south)-.5
    expected = cv2.remap(src,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR)
    actual = cv2.cvtColor(stage,cv2.COLOR_BGR2GRAY)[sy,sx]
    def corr(other):
        return round(float(np.corrcoef(actual.ravel(),other.ravel())[0,1]),5)
    return dict(frame=row['frame'],source_sha256=row['reference'],frame_sha256=row['sha256'],
                expected_r=corr(expected),mirrored_r=corr(expected[:,::-1]),stroke_3px=hit)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('review',type=Path)
    parser.add_argument('frames',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    shots = json.loads((args.frames/'captures.json').read_text())
    results = []
    for area in ['union_square','astoria_33_31']:
        folder = args.review/area
        scene = json.loads((folder/'scene.json').read_text())
        paths = match(scene,area)
        for row in shots:
            if row['area']==area and row['kind'] in ('inventory','plan'):
                result = project(scene,paths,row,args.frames/row['frame'],folder/f"{row['year']}.webp")
                results.append(result)
                print(result['frame'],result['expected_r'],result['mirrored_r'],result['stroke_3px'])
    assert len({r['frame'] for r in results})==len(results)==28
    with args.out.open('w') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(results[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__=='__main__':
    main()

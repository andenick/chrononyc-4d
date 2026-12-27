"""Reproject the review's private sources to the 48 captured plan views. No image output."""
from pathlib import Path
import csv
import hashlib
import json
import sys

import cv2
import numpy as np

camera_pairs = [
    ('test3', 'second-views'),
    ('lean', 'studies'),
    ('compact-final', 'focus'),
    ('pack', 'verified-studies'),
]
bins = {'4008898': {'1924','1951'}, '4009053': {'1947','2024'}, '1017788': {'1951','1996'}}
root = Path(sys.argv[1])
results = []


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def graystrip(image):
    height = image.shape[0]
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)[int(.28*height):int(.78*height), ::3].ravel()


for build,folder in camera_pairs:
    shots = json.loads((root/folder/'studies.json').read_text())
    for shot in shots:
        frame = root/folder/shot['frame']
        area = shot['area']
        if area not in {'astoria_33_31', 'union_square'}:
            continue
        bin_id, year = shot['bin'], shot['year']
        assert year in bins[bin_id]
        review = root/build/'review'/area
        scene = json.loads((review/'scene.json').read_text())
        rec = next(r for r in scene['records'] if r.get('bin') == bin_id)
        assert shot['record'] == rec['id']
        source_path = review / Path(scene['images'][year]['path']).name
        assert digest(source_path) == shot['reference'] == scene['images'][year]['sha256']
        source = cv2.imread(str(source_path))
        screenshot = cv2.imread(str(frame))
        # Measured physical pixels of the stage in the two capture harness layouts.
        if shot['width'] == 1440:
            assert screenshot.shape[:2] == (900,1440)
            stage = screenshot[67:, :1092]
        else:
            assert shot['width'] == 390 and screenshot.shape[:2] == (1688,780)
            stage = screenshot[:810, :]
        h,w = stage.shape[:2]
        pts = np.array([p for rings in rec['parts'] for ring in rings for p in ring])
        cx,cy = (pts.min(axis=0)+pts.max(axis=0))/2
        west,south,east,north = scene['box']
        zoom = 1.8 if bin_id == '4009053' and folder != 'second-views' else 7
        scale = max((east-west)/w, (north-south)/h) * 1.06 / zoom
        # Orthographic projection at pixel centers. No fitted offset or correlation search.
        sy,sx = np.mgrid[:h,:w].astype(np.float32)
        u = (sx+.5-w/2)*scale + cx
        v = (h/2-sy-.5)*scale + cy
        expected = cv2.remap(source,
            ((u-west)*source.shape[1]/(east-west)-.5).astype(np.float32),
            ((north-v)*source.shape[0]/(north-south)-.5).astype(np.float32), cv2.INTER_LINEAR)
        coeffs = [np.corrcoef(graystrip(stage), graystrip(test))[0,1] for test in (expected,expected[::-1])]
        # Score selection against the computed centerline using an explicit 3-device-pixel tolerance.
        color = cv2.inRange(stage, (38,111,252), (44,117,255))  # RGB ff7229 ± 3
        stroke = np.zeros_like(color)
        for rings in rec['parts']:
            for ring in rings:
                pixels = [(w/2+(x-cx)/scale-.5,h/2+(cy-y)/scale-.5) for x,y in ring]
                cv2.polylines(stroke,[np.rint(pixels).astype(np.int32)],True,255,1)
        distance = cv2.distanceTransform(255-color, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
        show = (bin_id,year) not in {('4008898','1924'),('1017788','1951')}
        results.append({'pass':folder, 'frame':frame.name, 'frame_sha256':digest(frame),
                        'source_sha256':shot['reference'], 'model_date':shot['model_date'],
                        'zoom':zoom, 'source_corr':round(float(coeffs[0]),5),
                        'inverted_corr':round(float(coeffs[1]),5),
                        'selection':'displayed' if show else 'withheld',
                        'orange_pixels':cv2.countNonZero(color),
                        'predicted_stroke_px':cv2.countNonZero(stroke),
                        'within_3px':int(np.count_nonzero(distance[stroke>0] <= 3))})
assert len(results) == 48
with Path(__file__).with_name('frames.csv').open('w') as handle:
    output = csv.DictWriter(handle, fieldnames=results[0], lineterminator='\n')
    output.writeheader()
    output.writerows(results)

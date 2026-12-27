"""Check edition locators and compare frontage intervals without registration."""
from pathlib import Path
from argparse import ArgumentParser
import json
import gzip
import numpy as np
from PIL import Image
from shapely import transform
from shapely.geometry import shape
from pyproj import Transformer
from audit import read, digest, HERE


def run(root):
    for volume in range(89,92):
        index=json.loads(gzip.decompress((root/f'{volume}rghocr_').read_bytes()))
        text=gzip.decompress((root/f'{volume}rgtext').read_bytes()).decode('utf-8')
        assert len(text)==index[-1][1]
        for p in read(HERE/'print_controls.json'):
            if p['volume']!=volume:
                continue
            a,b,_,_=index[p['ocr_index']]
            assert p['locate'] in text[a:b]
            x,y,u,v=p['rectangle']
            with Image.open(root/p['scan']) as im:
                assert 0<=x<u<=im.width and 0<=y<v<=im.height and im.format=='JPEG'
    assert digest(HERE/'targets.json')=='ab1f6b13dfa2b02631b3af06e2ab641c56a4de0a140171cd98888cc0e388a3b4'
    assert digest(HERE/'plates.json')=='9c64420f34c28863dace6c6a9f9b9f3a5b18fddd5878c405d349a1318dfcd8e6'
    fn=Transformer.from_crs(4326,2263,always_xy=True).transform
    def poly(r):
        return transform(shape(r['the_geom']),fn,interleaved=False)
    lots={r['bbl']:poly(r) for r in read(root/'lot')}
    fp={r['bin']:poly(r) for r in read(root/'fg')}
    a=np.array(lots['2029660144'].geoms[0].exterior.coords[1])
    b=np.array(lots['2029660023'].geoms[0].exterior.coords[-2])
    axis=(b-a)/np.linalg.norm(b-a)
    spans={}
    for key in ['2029660032','2010282','2029660076','2029660072','2029660064','2029660168']:
        p=(lots|fp)[key]
        d=(np.array(p.convex_hull.exterior.coords)-a)@axis
        spans[key]=[round(float(n),2) for n in [d.min(),(np.array(p.centroid.coords[0])-a)@axis,d.max()]]
    flat=lambda n:round(float(n),2)
    ranges={str(1517+i*2):[300+i*40,340+i*40] for i in range(5)}
    intervals={}
    for k,(lo,hi) in ranges.items():
        left,center,right=spans['2029660032']
        intervals[k]=flat(max(0,min(hi,right)-max(lo,left)))
    fronts={}
    for k,lo,hi in [('2029780177',5,6),('2029780179',2,3),('2029780198',2,3)]:
        pts=np.asarray(lots[k].geoms[0].exterior.coords)
        fronts[k]=flat(np.linalg.norm(pts[lo]-pts[hi]))
    result=dict(scene_registration=False,accepted=False,public=False,units='EPSG:2263 US survey ft',
                print_count=len(read(HERE/'print_controls.json')),west_axis_ft=flat(np.linalg.norm(b-a)),
                span_min_center_max_ft=spans,printed_west_side=ranges,
                hypothetical_overlap_lot32_ft=intervals,
                boston_or_southern_street_edge_ft=fronts)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    run(p.parse_args().root)

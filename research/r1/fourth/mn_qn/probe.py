"""Replay from a local folder of byte-pinned public references. No network or map output."""
import argparse, csv, hashlib, json, subprocess
from pathlib import Path

import numpy as np
from pyproj import CRS, Geod, Transformer, datadir, network
from pyproj.transformer import TransformerGroup, AreaOfInterest
from shapely.geometry import shape
from shapely import transform
from shapely.ops import unary_union

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('inputs', type=Path)
parser.add_argument('sheets', type=Path)
args = parser.parse_args()
network.set_network_enabled(False)
datadir.append_data_dir(str(args.inputs.resolve()))
for src in json.loads((root/'receipts.json').read_text()):
    name = src['key']
    filename = (args.sheets if name in ['BROOKLYN','CENTRAL'] else args.inputs) / name
    assert hashlib.sha256(filename.read_bytes()).hexdigest() == src['sha256'], name
assert hashlib.sha256((root/'reads.csv').read_bytes()).hexdigest() == '5f39d1e3855015892c87bede5538e17ab5dca95194ceaad8da131e0400143599'
out, summary = [], {}
wgs = Transformer.from_crs(4326,32618,always_xy=True)
for area,name,x0,y0 in [('MN','BROOKLYN',850,850),('QN','CENTRAL',3650,6200)]:
    sheet = str(args.sheets/name)
    info = json.loads(subprocess.check_output(['gdalinfo','-json',sheet]))
    gt = info['geoTransform']
    src = CRS.from_wkt(info['coordinateSystem']['wkt'])
    trans = TransformerGroup(src,32618,area_of_interest=AreaOfInterest(-74.01,40.72,-73.90,40.81),always_xy=True,allow_ballpark=False)
    ny = next(t for t in trans.transformers if '(31)' in t.description)
    assert 'us_noaa_conus.tif' in ny.definition and 'us_noaa_nyhpgn.tif' in ny.definition
    app = next(t for t in trans.transformers if '(4)' in t.description)
    rows = json.loads((args.inputs/('AXIS'+area)).read_text())
    def axes(street):
        lines = [transform(shape(r['the_geom']), wgs.transform, interleaved=False) for r in rows if r.get('street_nm') == street and r['feat_type']=='Mapped_St']
        return unary_union(lines)
    points = []
    with (root/'reads.csv').open() as handle:
        for row in csv.DictReader(handle):
            if row['area'] != area:
                continue
            r1,r2 = row['road1'],row['road2']
            u,v = axes(r1),axes(r2)
            cut = u.intersection(v)
            if cut.geom_type != 'Point' or cut.is_empty:
                raise ValueError(f'No unique crossing at {r1} and {r2}')
            x,y = x0+float(row['crop2x_x'])/2,y0+float(row['crop2x_y'])/2
            uv = (gt[0]+gt[1]*x+gt[2]*y,gt[3]+gt[4]*x+gt[5]*y)
            en = app.transform(*uv)
            controls = dict(axis=(cut.x,cut.y),app=en,ny=ny.transform(*uv),bad=(en[0]+20,en[1]))
            record = dict(area=area,id=area+'-'+str(len(points)+1).zfill(2),road1=r1,road2=r2,role='check_only',col=x,row=y)
            for mode,pt in controls.items():
                record.update({mode+'_'+d:round(z,4) for d,z in zip('en',pt)})
            points.append(record)
            print(r1,r2, np.round(np.subtract(en,controls['axis']),1))
    out.extend(points)
    a = summary[area] = dict(sheet=name,status='HOLD',checks=len(points),fit=0)
    def arr(mode):return np.array([[r[mode+'_'+d] for d in 'en'] for r in points])
    for mode in ['app','ny','bad']:
        delta = arr(mode) - arr('axis')
        dist = np.linalg.norm(delta,axis=1)
        a[mode] = dict(mean_en_m=np.mean(delta,axis=0).round(3).tolist(),rmse_m=round(float(np.sqrt(np.mean(dist**2))),3),p95_m=round(float(np.quantile(dist,.95,method='inverted_cdf')),3))
    a['max_change_m']=round(float(np.max(np.linalg.norm(arr('app')-arr('ny'),axis=1))),4)
    print(a)
with (root/'residuals.csv').open('w') as handle:
    f = csv.DictWriter(handle,fieldnames=out[0],lineterminator='\n')
    f.writeheader()
    f.writerows(out)
(root/'results.json').write_text(json.dumps(summary,indent=2)+'\n')

# Same-family consistency check. No independent survey inference.
def axis_geo(area,street):
    lines = [shape(row['the_geom']) for row in json.loads((args.inputs/('AXIS'+area)).read_text())
             if row.get('street_nm') == street and row['feat_type']=='Mapped_St']
    return unary_union(lines)
geod = Geod(ellps='WGS84')
dimensions=[]
for area,main,sts,frontage,full in [
    ('MN','3 Avenue',['East 12 Street','East 13 Street','East 14 Street'],[206.5,206.5],[60,60,100]),
    ('QN','31 Avenue',['32 Street','33 Street','34 Street'],[195.24,195.24],[60,70,60])
]:
    crosses = [axis_geo(area,main).intersection(axis_geo(area,s)) for s in sts]
    assert all(c.geom_type=='Point' and not c.is_empty for c in crosses)
    for i,front in enumerate(frontage):
        a,b=crosses[i:i+2]
        pred_ft=front+(full[i]+full[i+1])/2
        pred=pred_ft*1200/3937
        dist=geod.inv(a.x,a.y,b.x,b.y)[2]
        dimensions.append(dict(area=area,along=main,start=sts[i],end=sts[i+1],plan_ft=pred_ft,
                               plan_m=round(pred,3),dcm_m=round(dist,3),dcm_minus_plan_m=round(dist-pred,3)))
(root/'intervals.json').write_text(json.dumps(dimensions,indent=2)+'\n')

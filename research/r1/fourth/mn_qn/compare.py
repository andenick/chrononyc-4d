"""Check whether candidate map renders match the archived builds, without replacing them."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
sheets, review = map(Path,sys.argv[1:])
with (root/'residuals.csv').open() as handle:
    data = list(csv.DictReader(handle))
result={}
for area,slug,sheet in [('MN','union_square','BROOKLYN'),('QN','astoria_33_31','CENTRAL')]:
    points=[r for r in data if r['area']==area]
    src=sheets/sheet
    xy=''.join(f"{r['col']} {r['row']}\n" for r in points)
    cmd=['gdaltransform','-t_srs','EPSG:32618',str(src)]
    values=subprocess.check_output(cmd,input=xy,text=True).splitlines()
    assert len(values)==len(points)
    err=max(abs(float(q)-float(row['app_'+d])) for row,vals in zip(points,values)
            for d,q in zip('en',vals.split()))
    assert err < .001
    bounds=json.loads((review/slug/'scene.json').read_text())['images']['1947']['extent']
    with tempfile.TemporaryDirectory() as tmp:
        tif,png=Path(tmp)/'test.tif', Path(tmp)/'test.png'
        subprocess.run(['gdalwarp','-q','-t_srs','EPSG:32618','-te',*map(str,bounds),
                        '-ts','768','768','-r','bilinear','-dstalpha',src,tif],check=True)
        subprocess.run(['gdal_translate','-q','-of','PNG',tif,png],check=True)
        assert png.read_bytes()==(review/slug/'1947.png').read_bytes()
        result[area]=dict(extent=bounds,gdal=subprocess.check_output(['gdalinfo','--version'],text=True).strip(),
                          checks=len(values),max_delta_m=round(err,7),sha256=hashlib.sha256(png.read_bytes()).hexdigest())
print(json.dumps(result,indent=2))

"""Private 1500 Boston Road study. Use the actual staged mesh, city outline and two independent flights."""
import argparse
from base64 import b64encode
import hashlib
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image
import shapely as sh

from r1_pilots_bounds import arrays, require

STUDY = Path(__file__).resolve().parents[1]/'research/r1/twentyninth'
WEST, SOUTH, EAST, NORTH = -21, -88, 27, -32
YEARS = ('1924','1951','1996','2024')
SHAPE = (NORTH-SOUTH, EAST-WEST)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def grid():
    return np.meshgrid(np.arange(WEST,EAST)+.5, np.arange(NORTH-1,SOUTH-1,-1)+.5)


def envelope(raw):
    """Vertical ray hit at each pixel center. Stored glTF coordinates are east, up, south."""
    x, y = grid()
    roof = np.full(x.shape, np.nan)
    count = 0
    for positions, indices, _ in arrays(raw):
        count += len(indices)
        for triangle in positions.astype('float64')[indices]:
            (a,h,b),(c,j,d),(e,k,f) = triangle
            det = (c-a)*(f-b)-(d-b)*(e-a)
            if abs(det)<1e-10:
                continue
            s = ((x-a)*(f-b)-(-y-b)*(e-a))/det
            t = ((-y-b)*(c-a)-(x-a)*(d-b))/det
            m = (s>=-1e-8)&(t>=-1e-8)&(s+t<=1+1e-8)
            z = h+s[m]*(j-h)+t[m]*(k-h)
            roof[m] = np.fmax(roof[m],z)
    return roof, count


def flight(rows):
    counts = np.zeros(SHAPE,dtype=int)
    heights = np.full(SHAPE,np.nan)
    for x,y,n,z in rows:
        require(type(x) is int and type(y) is int and WEST<=x<EAST and SOUTH<=y<NORTH,
                'Cell outside frame')
        i,j = NORTH-1-y,x-WEST
        require(counts[i,j]==0 and type(n) is int and n>0 and np.isfinite(z),'Invalid cell')
        counts[i,j] = n
        if n>=2:
            heights[i,j] = z
    return heights,counts


def metrics(roof, mask, first, later):
    """No substitution or padding at gaps. Medians are separate over identical support."""
    translated = np.full_like(first,np.nan)
    translated[:,4:] = first[:,:-4]
    common = mask & np.isfinite(roof+first+later+translated)
    require(common.any(),'No matched bins')
    out = dict(n=int(common.sum()))
    truth = later[common]
    for name, heights in [('model',roof),('earlier',first),('east4',translated)]:
        sample = heights[common]
        residual = sample - np.median(sample) - (truth - np.median(truth))
        out[name] = dict(median_m=round(float(np.median(sample)),4),
                         mae_m=round(float(np.abs(residual).mean()),4),
                         signed_mean_m=round(float(residual.mean()),4))
    out['later_median_m']=round(float(np.median(truth)),4)
    out['diagnostic_pass'] = out['n']>=40 and all(
        out['earlier']['mae_m']+.5<=out[k]['mae_m'] for k in ('model','east4'))
    return out,common


def image_frames(pack, scene):
    west,south,east,north = scene['box']
    frames = {}
    for year in YEARS:
        meta=scene['images'][year]
        path=pack/meta['path']
        require(meta['source_year']==int(year) and sha(path)==meta['sha256'],'Wrong mosaic '+year)
        image=Image.open(path)
        w,h=image.size
        corners=((WEST-west)*w/(east-west),(north-NORTH)*h/(north-south),
                 (EAST-west)*w/(east-west),(north-SOUTH)*h/(north-south))
        crop=image.transform((288,336),Image.Transform.EXTENT,corners,
                             resample=Image.Resampling.BILINEAR)
        stream=BytesIO()
        crop.save(stream,format='PNG')
        frames[year]='data:image/png;base64,'+b64encode(stream.getvalue()).decode()
    return frames


def study(base, cells):
    pack=base/'pack'
    scene_file=pack/'review/charlotte_st/scene.json'
    mesh=base/'full/tilesets/pilot_zone_a_charlotte_st/meshes/bldg_bx_b2966_2010278.glb'
    pins=json.loads((STUDY/'design.json').read_bytes())['prior']
    for name,path in [('compact',pack/'index.html'),('full',base/'full/index.html'),
                      ('scene',scene_file),('glb',mesh)]:
        require(sha(path)==pins[name],f'Changed {name}')
    require(sha(cells)=='9635c63a598627d6984fd08208cf816247b84f09633df156deae2fe427ab99e4','Changed grid')
    scene=json.loads(scene_file.read_bytes())
    parcel,=[r for r in scene['records'] if r.get('bin')=='2010278']
    ring,=parcel['parts'][0]
    plan=sh.Polygon(ring)
    x,y=grid()
    inside=sh.contains_xy(plan,x,y)
    inner=sh.contains_xy(plan.buffer(-1),x,y)
    roof,n=envelope(mesh.read_bytes())
    raw=json.loads(cells.read_bytes())
    (first,f1),(later,f2)=[flight(raw[k]) for k in ('4920','9306')]
    score,common=metrics(roof,inner,first,later)
    observed=np.isfinite(roof)
    stats=dict(approval=False,public=False,triangles=n,cell_sha256=sha(cells),
               plan_and_mesh=int((inside&observed).sum()),mesh_only=int((~inside&observed).sum()),
               plan_only=int((inside&~observed).sum()),eroded=int(inner.sum()),shape=score)
    for key,r in [('early',first),('late',later)]:
        valid=inner&np.isfinite(r)
        low=valid&(r<=16.69)
        stats[key]=dict(sampled=int(valid.sum()),low=int(low.sum()),low_common=int((low&common).sum()))
    polygons=STUDY/'pilots/polygons.json'
    require(sha(polygons)=='5f58bc8b8db17520209d319be670deac33e3930ca734ceacdabac3d68c9a8a08','Changed group')
    group=sh.geometry.shape(json.loads(polygons.read_bytes())['4920'])
    cluster=np.flatnonzero(sh.contains_xy(group,x,y))
    require(len(cluster)==23 and np.all(first.flat[cluster]<=16.69),'Discovery group mismatch')
    require(np.all(cluster%48<44),'Offset outside field')
    matches=[int((later.flat[cluster+offset]<=16.69).sum()) for offset in [0,2,4]]
    require(matches[:2]==[18,19],'Control mismatch')
    data=dict(report=stats,ring=ring,group=cluster.tolist(),images=image_frames(pack,scene),
              mesh=b64encode(mesh.read_bytes()).decode())
    for key,field in [('first',first),('later',later),('roof',roof),
                      ('n1',f1),('n2',f2),('mask',common),('interior',inner)]:
        data[key]=[None if not np.isfinite(v) else round(float(v),4) for v in field.flat]
    return data


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ['base','cells','out']:
        cli.add_argument(k,type=Path)
    args=cli.parse_args()
    data=study(args.base,args.cells)
    args.out.write_text(json.dumps(data,allow_nan=False,separators=(',',':')))
    print(json.dumps(data['report'],indent=2))

"""Reobserve fixed camera buffers against WGS84 ground distances, OTI tiles and Astral."""
import argparse
import csv
from datetime import datetime,timezone
import json
import math
from pathlib import Path
from collections import Counter

from astral import Observer
from astral.sun import azimuth,elevation
import cv2
import numpy as np
from pyproj import Transformer
from r1f_camera import OUT,indices,mosaic
from r1h_light import DESIGN,GEOD,ROOT,digest,require


def photo(png,source,grid,path):
    rendered=cv2.imread(str(png))
    u,v=grid
    raw=cv2.remap(source,u,v,cv2.INTER_LINEAR)
    mask=(u>=1)&(v>=1)&(u<source.shape[1]-2)&(v<source.shape[0]-2)
    require(mask.mean()>.98,'Outside frame')
    def gray(img):
        return cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(float)
    x=gray(rendered)[mask]
    def score(image):
        return round(float(np.corrcoef(x,gray(image)[mask])[0,1]),6)
    bad=max(score(np.roll(raw,offset,axis)) for offset in (-20,20) for axis in (0,1))
    good=score(raw)
    cv2.imwrite(str(path),np.hstack([raw,rendered,cv2.absdiff(raw,rendered)]),[cv2.IMWRITE_JPEG_QUALITY,94])
    return dict(native=good,shifted=bad,mae=round(float(np.abs(x-gray(raw)[mask]).mean()),3),
                pixels=int(mask.sum()),pass_transfer=good>.97 and good>bad)


def calibration(area,scene,key,row):
    x,y,r,t=scene['box']
    a,b,c,d=scene['extent']
    i,j,z=row['position']
    # Check the rendered camera via inverse CRS and WGS84 geodesic, not
    # by re-running the build's forward placement.
    world=Transformer.from_crs(scene['crs'],4326,always_xy=True)
    if key=='plan':
        def end(side):
            delta=side/row['projection'][0]
            u,v=i+math.cos(area['north'])*delta,j-math.sin(area['north'])*delta
            return world.transform(a+(u-x)*(c-a)/(r-x),b+(v-y)*(d-b)/(t-y))
        dist=GEOD.inv(*end(-1),*end(1))[2]
        residual=max(abs(dist-220),math.dist(area['anchor'],[i,j]))
        require(residual<.001,'Geodesic plan span')
        return residual
    lon,lat=world.transform(a+(i-x)*(c-a)/(r-x),b+(j-y)*(d-b)/(t-y))
    bearing,_,dist=GEOD.inv(*area['wgs84'],lon,lat)
    lens=math.degrees(math.atan(1/row['projection'][0]))*2
    az,rad,alt=area[key]
    residual=max(abs((bearing-az+180)%360-180),abs(rad-dist),abs(alt-z),
                 abs(lens-(55 if key=='eye' else 50)),math.dist(area['anchor'],row['aim'][:2]))
    require(residual<.001,'Camera drift')
    return residual


def inspect(full,web,frames,windows,out,slugs):
    require(not out.resolve().is_relative_to(ROOT),'Private output only')
    out.mkdir(exist_ok=True,parents=True)
    config=json.loads((DESIGN/'design.json').read_bytes())
    audit=json.loads((DESIGN/'observations.json').read_bytes())
    receipt=json.loads((OUT/'receipts.json').read_bytes())
    with (ROOT/'research/r1/sixth/native/windows.csv').open() as f:
        original=list(csv.DictReader(f))
    results=dict(accepted=False,public=False,light=digest((web/'Light.html').read_bytes()),
                 scene=digest((web/'index.html').read_bytes()),payload=audit['payload'],areas={})
    for slug in slugs or config['areas']:
        spec=config['areas'][slug]
        pin=audit['areas'][slug]
        folder=frames/slug
        raw=(full/'review'/slug/'scene.json').read_bytes()
        require(digest(raw)==pin['scene'],'Changed source scene')
        sc=json.loads(raw)
        meta=json.loads((folder/'browser.json').read_bytes())
        require(meta['light']==digest((web/'Light.html').read_bytes()) and
                meta['scene']==digest((web/'index.html').read_bytes()) and not meta['errors'],'Build mismatch')
        content=(folder/'frames.json').read_bytes()
        require(digest(content)==meta['frames'],'Index changed')
        rows=json.loads(content)
        dates=set(config['dates']+spec['extra'])
        aimed=['high','eye'] if 'eye' in spec else ['high']
        expected={(day,view,h,c) for day in dates for view in aimed for h in config['hours'] for c in config['conditions']}
        observed=[(r['iso'],r['view'],r['hour'],r['condition']) for r in rows if r['role']=='matrix']
        require(len(expected)==len(observed) and set(observed)==expected,'Partial matrix')
        position=Observer(latitude=pin['wgs84'][1],longitude=pin['wgs84'][0])
        target_bins={spec['bin']} if 'bin' in spec else {'4008898','4009053','4008438','4430932'}
        ids={r['id'] for r in sc['records'] if r.get('bin') in target_bins and r.get('parts') and r.get('height')}
        require(len(ids)==len(target_bins),'Missing reference targets')
        keyframes={}
        error=0
        pose=0
        station=0
        visibility=Counter()
        for r in rows:
            require(not r['accepted'] and digest((folder/r['frame']).read_bytes())==r['sha256'],'Changed frame')
            instant=datetime.fromtimestamp(r['utc']/1000,tz=timezone.utc)
            test_az=azimuth(position,instant)
            test_alt=elevation(position,instant,with_refraction=False)
            error=max(error,abs((test_az-r['az']+180)%360-180),abs(test_alt-r['alt']))
            require((r['casts']==(r['intensity']>0)==(r['alt']>0 and r['view']!='photo')),'Direct light mismatch')
            if r['view'] in aimed or r['view']=='plan':
                pose=max(pose,calibration({**spec,**pin},sc,r['view'],r) or 0)
            if r['role']=='matrix':
                require(r['trees']==(0 if r['iso']<'2015' else pin['trees']),'Tree pool mismatch')
                require(r['crowns']==r['iso'].endswith('07-15'),'Leaf gate')
                require(set(r['targetIds'])==(ids if r['iso']>='1941-02-01' else set()),'Opening or target gate')
                require(r['photo']==('1951' if r['iso'].startswith('1941') else '2024'),'Wrong aerial')
                require(r['draws']<250,'Graphics budget')
                visibility[str(r['hit'])]+=1
                keyframes.setdefault((r['iso'],r['hour'],r['view']),{})[r['condition']]=r['sha256']
        require(sum(r['role']=='repeat' for r in rows)==len(keyframes),'Missing return controls')
        for r in rows:
            if r['role']=='repeat':
                require(keyframes[(r['iso'],r['hour'],r['view'])]['dry']==r['sha256'],'Dry return mismatch')
        for (day,h,view),frameset in keyframes.items():
            require(frameset['missing']==frameset['dry'],'Undeclared missing effect')
            control={'1941-01-31':'snow','1941-02-01':'snow','2026-02-25':'snow','2026-07-15':'rain'}.get(day,'dry')
            require(frameset['station']==frameset[control],f'Station effect {slug} {day} {view} {h}')
            station+=1
        require(error<.02,'Solar error '+str(error))
        copies=[r for r in original if r['name'].startswith(slug+'-')]
        origin=receipt['areas'][slug]
        uv=indices(pin['wgs84'],220,900,560,origin['xyz18_inclusive'])
        images={}
        for r in rows:
            if r['role']=='photo':
                year=int(r['photo'])
                src=mosaic(windows,copies,origin,year)
                images[year]=photo(folder/r['frame'],src,uv,out/f'{slug}-{year}.jpg')
        require(len(images)==4,'Photo coverage')
        results['areas'][slug]=dict(images=images,index=meta['frames'],captures=len(rows),matrix=len(observed),
            solar_max_error_deg=error,max_pose_residual=pose,station=station,ray_hits=dict(visibility),
            max_draws=max(r['draws'] for r in rows))
        print(slug,results['areas'][slug],flush=True)
    (out/'checks.json').write_text(json.dumps(results,indent=2)+'\n')
    require(all(p['pass_transfer'] for r in results['areas'].values() for p in r['images'].values()),'Photo disagreement')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('full','web','frames','windows','out'):
        cli.add_argument(key,type=Path)
    cli.add_argument('slugs',nargs='*')
    inspect(**vars(cli.parse_args()))

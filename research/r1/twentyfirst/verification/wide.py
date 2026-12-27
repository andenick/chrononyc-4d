"""Supplementary pixel check of widened context and grid perturbation."""
import os
import subprocess
from check_map import Path, SLUGS, HERE, pin, read, check_native, json, sys, np


def grid_trial(pack,acq,grids):
    from pyproj import Transformer, datadir, network
    from pyproj.transformer import TransformerGroup, AreaOfInterest
    network.set_network_enabled(False)
    receipts=read(HERE.parents[1]/'fourth/mn_qn/receipts.json')
    keys=['us_noaa_conus.tif','us_noaa_nyhpgn.tif']
    for grid in keys:
        assert pin(grids/grid)==next(r['sha256'] for r in receipts if r['key']==grid)
    datadir.append_data_dir(str(grids.resolve()))
    results={}
    for slug in SLUGS:
        scene=read(pack/'review'/slug/'scene.json')
        x,y,u,v=scene['extent']
        e,n=Transformer.from_crs(scene['crs'],32618,always_xy=True).transform(
            *np.meshgrid(np.linspace(x,u,3),np.linspace(y,v,3)))
        src=acq/read(acq/'b/maps.json')[slug]['file']
        meta=json.loads(subprocess.check_output(['gdalinfo','-json',str(src)],
                                                env=dict(os.environ,GDAL_PAM_ENABLED='NO',PROJ_NETWORK='OFF')))
        group=TransformerGroup(meta['coordinateSystem']['wkt'],32618,always_xy=True,
                               area_of_interest=AreaOfInterest(-74.01,40.65,-73.85,40.87),allow_ballpark=False)
        old=next(t for t in group.transformers if '(4)' in t.description)
        new=next(t for t in group.transformers if '(31)' in t.description and all(key in t.definition for key in keys))
        xy=old.transform(e,n,direction='INVERSE')
        delta=np.subtract(new.transform(*xy),[e,n])
        norm=np.linalg.norm(delta,axis=0)
        results[slug]=dict(mean_en_m=delta.mean(axis=(1,2)).round(4).tolist(),min_m=round(norm.min(),4),
                           max_m=round(norm.max(),4),change_en_m=delta.transpose(1,2,0).round(4).tolist())
    return results


def check_wide(pack,acq,scratch,grids):
    out=dict(public=False,accepted=False,areas={})
    specs=read(acq/'b/maps.json')
    assert specs==read(HERE.parent/'maps/b.json')
    pins=read(HERE.parent/'maps/pins.json')
    for slug in SLUGS:
        path=pack/'review'/slug/'scene.json'
        assert pin(path)==pins['scenes'][slug]
        scene=read(path)
        record=specs[slug]
        f=acq/'b'/slug/'wide.png'
        assert pin(f)==record['context']['sha256']
        assert pin(acq/'a'/slug/'early.png')==pin(acq/'b'/slug/'early.png')==record['early']['sha256']
        original=np.asarray(scene['extent']).reshape(2,2)
        center=original.mean(axis=0)
        expected=(original-center)*2.25+center
        actual=record['context']['extent']
        assert np.max(abs(expected.ravel()-actual))<1.e-7 and scene['crs']==record['context']['crs']
        src=acq/record['file']
        assert pin(src)==pins['sources'][src.name]['sha256']
        out['areas'][slug]=dict(sha256=pin(f),wide=check_native(dict(scene,extent=actual),src,f,scratch,slug+'-wide',900))
    # Append the NAD grids only AFTER the actual application operation has been replayed.
    out['stress']=grid_trial(pack,acq,grids)
    return out


if __name__=='__main__':
    print(json.dumps(check_wide(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))

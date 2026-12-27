"""Independent screen transfer test for the level shadow receiver with marked negative controls."""
from solar_check import Path, HERE, R1, sys, np, read, pin, json, project, mesh, clock, area_xy, dec
from shapely import contains_xy, MultiPoint
from PIL import Image
from scipy.ndimage import distance_transform_edt


def actual(g,source):
    uv=source['plane']
    def load(mode):
        frame=g/(uv[mode]+'.png')
        assert pin(frame)==uv[mode]
        f=np.array(Image.open(frame).convert('RGB'),dtype=int)
        assert f.shape==(640,640,3)
        return f
    ref=load('empty')
    return {mode:ref-load(mode) for mode in ['box','arch']}


def projected(body,sun):
    pp=project(body,sun,(-.18,0,0))
    return area_xy(pp) if pp.ndim==3 else MultiPoint(pp).convex_hull


def test_mask(sun,tri,x,y,dif):
    changed=np.any(dif!=0,axis=2)
    if sun[2]<=0:
        return dict(changed=int(changed.sum()),night=True)
    expected=projected(tri,sun)
    ref=contains_xy(expected,x,y)
    core=contains_xy(expected.buffer(-1.5),x,y)
    outside=~contains_xy(expected.buffer(1.5),x,y)
    east=contains_xy(expected.buffer(-1.5),x-20,y)
    assert np.any(core)
    count=lambda b:int(np.count_nonzero(b))
    change=np.max(dif,axis=2)
    # Local shadow darkness proxy. No level threshold drives the frozen check.
    maximum=change.max()
    frac=lambda n,d:dec(count(n)/max(1,count(d)))
    item=dict(changed=count(changed),night=False,forecast=count(ref),intersection=count(ref&changed),
          core=count(core),missing_core=count(core&~changed),core_recall=frac(core&changed,core),
          extraneous=count(changed&outside),iou=frac(ref&changed,ref|changed),
          change_max=int(maximum),brightening=count(np.any(dif<0,axis=2)),
          plus20_core=count(east),plus20_recall=frac(east&changed,east),
          plus20_extraneous=count(changed&~contains_xy(expected.buffer(1.5),x-20,y)))
    if np.any(changed):
        dark=change>=maximum/2
        item['half_intensity_iou']=frac(dark&ref,dark|ref)
        item['half_intensity_recall']=frac(dark&core,core)
        item['pixel_distance_to_forecast_m']=dec(distance_transform_edt(~ref)[changed].max()*.25)
        item['darkest_band_pct']=dec(100*frac(change>=maximum*.95,changed))
    return item


def verify(full,folder,tmp):
    info=read(folder/'report.json')
    assert not info['errors']
    assert pin(folder.parent/'site/probe.html')==info['probe']
    base=read(R1/'twentythird/a.json')
    lon,lat,rows=clock(full)
    assert info['context']['lon']==lon and info['context']['lat']==lat
    root=full/'tilesets/pilot_zone_b_eastern_pkwy/meshes/bldg_bk_gap_arch_1892.glb'
    assert pin(root)==pin(folder.parent/'site'/root.relative_to(full))
    arch=mesh(root)
    center=np.array(info['context']['center'])[[0,2,1]]*[1,-1,1]
    assert np.allclose(center,[-118.79,-55.941,0])
    box=np.array([center+[x,y,z] for x in [-5,5] for y in [-5,5] for z in [0.,20.]])
    x,y=np.meshgrid(center[0]+(np.arange(640)-319.5)*.25,center[1]+12-(np.arange(640)-319.5)*.25)
    out=dict(public=False,accepted=False,probe=info['probe'],report=pin(folder/'report.json'),
             prior=pin(R1/'twentythird/a.json'),cases={})
    sheet=Image.new('RGB',(1440,720),'white')
    for i,(key,views) in enumerate(info['captures'].items()):
        row=next(r for r in rows if r['key']==('midnight' if key=='80-0' else key))
        assert views['aerial']==views['return']==base['captures'][key]['aerial']
        assert views['plane']==views['stress']
        assert np.allclose(row['xyz'],views['plane']['dir'],atol=1.e-12,rtol=0)
        for stage in views:
            for label in ('empty','box','arch'):
                hash_=views[stage][label]
                assert pin(folder/(hash_+'.png'))==hash_
        assert views['aerial']['empty']==views['aerial']['box']==views['aerial']['arch']
        sun=np.array(row['xyz'])[[0,2,1]]*[1,-1,1]
        diff=actual(folder,views)
        case=out['cases'][key]={}
        for j,(obj,triangles) in enumerate([('box',box),('arch',arch)]):
            case[obj]=test_mask(sun,triangles,x,y,diff[obj])
            assert case[obj]['changed']==views['plane'][obj+'Pixels']
            im=Image.open(folder/(views['plane'][obj]+'.png')).convert('RGB')
            sheet.paste(im.resize((240,240)),(i*240,j*240))
        mask=np.zeros((640,640,3),dtype=np.uint8)
        if sun[2]>0:
            expected=projected(arch,sun)
            cx=contains_xy(expected,x,y)
            observed=np.any(diff['arch']!=0,axis=2)
            mask[cx&observed]=[220,220,220]
            mask[cx&~observed]=[255,80,0]
            mask[observed&~cx]=[70,170,255]
        sheet.paste(Image.fromarray(mask).resize((240,240)),(i*240,480))
    sheet.save(tmp/('study-'+folder.parent.name+'.png'))
    return out


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),indent=2))

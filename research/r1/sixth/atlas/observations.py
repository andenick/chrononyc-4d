"""Score the optical transects and screen NGS mark eligibility. Never adjust imagery."""
from sections import names,root,offset,digest
from pathlib import Path
import csv,json,math,re,sys
from shapely.geometry import Polygon,LineString,Point,box
from pyproj import Geod,Transformer
import numpy as np

FROZEN={
 'plan.json':'b4fb680bddfac9471ab1a474ab20fbd85a937345d02ef29bd39a9fbb64d07f66',
 'sections.py':'851690340463ee517596a91c68b3a507e61ed6703eafaf12a99058d92f798e83',
 'stations.csv':'d4800457035848a55b8dbaab96a13bb3023972f479cb7d980d9733364c8bafda',
 'reads.csv':'aa42102012d6d347b6e7dd4a85504b9582dd1aca687ff35449e2f483b62d046b'}
for file,h in FROZEN.items():
    assert digest(root/file)==h

def write(name, rows):
    with (root/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))

def find_marks(folder,review):
    info=json.loads((root.parents[1]/'fifth/atlas/summary.json').read_text())
    receipts=json.loads((root/'receipts.json').read_text())
    receipts={r['key']:r for r in receipts}
    def raw(key):
        assert digest(folder/key)==receipts[key]['sha256']
        return (folder/key).read_text(encoding='latin1')
    out=[]
    # Explicit identity stress test in the local projection. No datum transfer for fitting.
    project=Transformer.from_pipeline('+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad +step +proj=utm +zone=18 +ellps=GRS80')
    geod=Geod(ellps='GRS80')
    for area,key in [('MN','MAN'),('QN','QUE')]:
        slug=names[area]
        window=box(*json.loads((review/slug/'scene.json').read_text())['box'])
        origin=info[slug]['origin_utm_m']
        for v in sorted(json.loads(raw(key)),key=lambda v:v['pid']):
            pid=v['pid']
            sheet=raw(pid)
            first=re.search(r'HISTORY\s*- (\d{4})\s+(?:MONUMENTED|FIRST OBSERVED)\s+CGS',sheet)
            assert first and pid in sheet and v['posSource'] in sheet
            lon,lat=float(v['lon']),float(v['lat'])
            xy=project.transform(lon,lat)
            p=Point(np.array(xy)-origin)
            inv=project.transform(*xy,direction='INVERSE')
            err=geod.inv(lon,lat,*inv)[2]
            assert err<.001
            if v['posSource']=='ADJUSTED':
                proj_delta=math.dist(xy,[float(v['utmEasting']),float(v['utmNorthing'])])
                assert proj_delta<.005
                corner=0
                reason='elevated_target'
            else:
                assert '+/- 6 seconds' in sheet and first.group(1)=='1952'
                proj_delta=''
                corner=max(geod.inv(lon,lat,lon+i/600,lat+j/600)[2] for i in (-1,1) for j in (-1,1))
                reason='post_epoch_map_scaled'
            out.append(dict(area=area,pid=pid,first_cgs=first.group(1),type=v['monumentType'],datum=v['posDatum'],
                source=v['posSource'],utm18_check_m=round(proj_delta,6) if proj_delta!='' else '',
                nominal_x_m=round(p.x,2),nominal_y_m=round(p.y,2),
                to_window_m=round(window.distance(p),2),six_arcsec_corner_m=round(corner,2) if corner else '',
                reason=reason,eligible='no'))
    assert len(out)==11
    return out

def measure(review):
    stations={r['code']:r for r in read('stations.csv')}
    observations=read('reads.csv')
    assert len(observations)==len({(r['code'],r['year']) for r in observations})==80
    plan=json.loads((root/'plan.json').read_text())
    rows=[]
    for r in observations:
        code=r['code']
        year=r['year']
        station=stations[code]
        slug=names[code[:2]]
        scene=json.loads((review/slug/'scene.json').read_text())
        assert plan['references'][slug+'/'+year]==digest(review/slug/(year+'.webp'))
        x,y,nx,ny=[float(station[k]) for k in ['x','y','nx','ny']]
        quadrant=('N' if y>=0 else 'S')+('E' if x>=0 else 'W')
        width=float(station['width_ft'])*1200/3937
        result=dict(code=code,year=year,quad=quadrant,eligibility='development_only',
            grade=r['class'],u0='',v0='',u1='',v1='',mid_axis_m='',east_m='',north_m='',
            apparent_width_m='',nominal_width_m=round(width,3),overspill_m='',stress_m='',negative_m='')
        if r['lo_px']:
            jitter,flip=offset(code,year)
            left,right=[(int(r[k])-150-jitter)*flip/5 for k in ['lo_px','hi_px']]
            endpoints=[(x+a*nx,y+a*ny) for a in (left,right)]
            assert box(*scene['box']).covers(LineString(endpoints))
            masks=scene['masks'].get(year,{}).get('rings',[])
            if any(Polygon(ring).intersects(LineString(endpoints)) for ring in masks):
                result.update(grade='mask')
            else:
                mid=(left+right)/2
                gap=max(abs(left),abs(right))-width/2
                w,s,e,n=scene['box']
                cols,lines=scene['images'][year]['size']
                for i,(a,b) in enumerate(endpoints):
                    result['u'+str(i)]=round((a-w)*cols/(e-w)-.5,3)
                    result['v'+str(i)]=round((n-b)*lines/(n-s)-.5,3)
                result.update(mid_axis_m=round(mid,3),east_m=round(nx*mid,3),north_m=round(ny*mid,3),
                    apparent_width_m=round(abs(right-left),3),overspill_m=round(max(0,gap),3),
                    stress_m=round(max(0,gap-2),3),negative_m=round(mid+20,3))
        rows.append(result)
    return rows

def summarize(rows):
    stats=[]
    for a in names:
        for y in ['1924','1951']:
            for q in ['all','NE','NW','SE','SW']:
                group=[r for r in rows if r['code'].startswith(a) and r['year']==y and q in ['all',r['quad']]]
                for grade in ['read','rough','both']:
                    sample=[r for r in group if r['mid_axis_m']!='' and grade in ['both',r['grade']]]
                    f=lambda k:np.array([r[k] for r in sample])
                    d=f('mid_axis_m')
                    rms=lambda d:round(float(np.sqrt(np.mean(d*d))),3)
                    avg=lambda k:round(float(f(k).mean()),3)
                    summary=dict(area=a,year=y,quad=q,grade=grade,attempts=len(group),count=len(d),
                        rms_m='',abs_med_m='',abs_p95_m='',abs_max_m='',mean_projected_e_m='',mean_projected_n_m='',
                        negative_rms_m='',stress_violations='')
                    if len(d):
                        summary.update(rms_m=rms(d),abs_med_m=round(float(np.median(abs(d))),3),
                            abs_p95_m=sorted(abs(d))[math.ceil(.95*len(d))-1],abs_max_m=max(abs(d)),
                            mean_projected_e_m=avg('east_m'),mean_projected_n_m=avg('north_m'),
                            negative_rms_m=rms(f('negative_m')),stress_violations=sum(f('stress_m')>0))
                    stats.append(summary)
    return stats

if __name__=='__main__':
    cache,review=map(Path,sys.argv[1:])
    write('marks.csv',find_marks(cache,review))
    samples=measure(review)
    write('distances.csv',samples)
    write('groups.csv',summarize(samples))

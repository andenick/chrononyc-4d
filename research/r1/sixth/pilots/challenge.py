"""Replay the DCP street-axis development challenge without changing registration."""
import argparse
import csv
import json
import math
from collections import defaultdict
from hashlib import sha256
from io import StringIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from pyproj import Geod, Transformer
from station import test as station_test

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
G = Geod(ellps='WGS84')
project = Transformer.from_crs(4326,3857,always_xy=True).transform
inverse = Transformer.from_crs(3857,4326,always_xy=True).transform
read = lambda f: json.loads(f.read_text())
digest = lambda f: sha256(f.read_bytes()).hexdigest()


def en(a,b):
    az,_,length = G.inv(*a,*b)
    theta = math.radians(az)
    return np.array([math.sin(theta),math.cos(theta)])*length


def group_summary(delta):
    norms = np.linalg.norm(delta,axis=1)
    return dict(n=len(norms), mean_e=float(np.mean(delta[:,0])),mean_n=float(np.mean(delta[:,1])),
                median=float(np.median(norms)),p95=float(np.sort(norms)[math.ceil(0.95*len(norms))-1]),
                maximum=float(np.max(norms)),rmse=float(np.sqrt(np.mean(norms**2))))


class Scene:
    def __init__(self, review, area):
        self.folder = review/area
        scene = read(self.folder/'scene.json')
        assert scene['crs']==3857 and scene['public'] is False
        assert scene['registration_accepted'] is False
        self.images = scene['images']
        self.w,self.h = self.images['1924']['size']
        self.l,self.b,self.r,self.t = scene['extent']
        self.area = area
        self.controls = read(ROOT/'data/curated/aerial_gcps.json')[area]
        for year in ['1924','1951','1996','2024']:
            assert self.images[year]['size']==[self.w,self.h]
            assert digest(self.folder/(year+'.webp'))==self.images[year]['sha256']

    def uv(self,ll):
        x,y=project(*ll)
        return np.array([(x-self.l)*self.w/(self.r-self.l),(self.t-y)*self.h/(self.t-self.b)])

    def ll(self,p):
        x,y=p
        return inverse(self.l+x*(self.r-self.l)/self.w,self.t-y*(self.t-self.b)/self.h)

    def meters(self,p):
        return max(math.dist([0,0],en(self.ll(p),self.ll(np.array(p)+q))) for q in ([1,0],[0,1]))


def challenge(scenes,sources,scratch):
    assert digest(HERE/'frozen.json')=='d5f5d5a82281fc46c05533a69af394c51a539b7dd9ace0220ada6647bad8f5fe'
    assert digest(HERE/'readings.txt')=='14ebd84ce32341810d7d529e1a2d259db5d213e79867622eab0c8b6d532b12b3'
    probes=read(HERE/'frozen.json')['probes']
    reads=(HERE/'readings.txt').read_text().splitlines()
    rows=[]
    groups=defaultdict(list)
    boards={}
    for v,line in zip(probes,reads,strict=True):
        key=v['point'][:2]
        scene=scenes[key]
        target=v['ll']
        arm_records=[sources[key+'DC'][a] for a,_,_ in v['arms']]
        streets=sorted({f['street_nm'] for f in arm_records})
        assert len(streets)>=2
        assert all(any(target in [p[0],p[-1]] for p in f['the_geom']['coordinates']) for f in arm_records)
        roadbed=[(f['physicalid'],ll) for f in sources[key+'CS'] for p in f['the_geom']['coordinates']
                 for ll in (p[0],p[-1])]
        pid,rd=min(roadbed,key=lambda v:np.linalg.norm(en(target,v[1])))
        year=str(v['year'])
        assert scene.images[year]['sha256']==v['source']
        x,y,r,note=line.split(' ',3)
        i=v['panel']
        local=np.array([int(x)%256,int(y)%276])
        assert int(x)//256==i%4 and int(y)//276==(i%12)//4
        assert (local<256).all()
        picked=local/2+np.array(v['top_left'])
        actual=scene.ll(picked)
        uv=scene.uv(target)
        assert np.linalg.norm(scene.uv(actual)-picked)<1e-5
        e,n=en(target,actual)
        nearest=min(np.linalg.norm(en(g['wgs84'],target)) for g in scene.controls)
        assert nearest>15
        quadrant=('N' if uv[1]<scene.h/2 else 'S')+('W' if uv[0]<scene.w/2 else 'E')
        tag=key+'-'+year
        rows.append(dict(panel=i,point=v['point'],year=year,roads=' / '.join(streets),quadrant=quadrant,
                         lon=target[0],lat=target[1],dcp_u=uv[0],dcp_v=uv[1],observed_u=picked[0],
                         observed_v=picked[1],east_m=e,north_m=n,radial_m=math.hypot(e,n),
                         pick_sensitivity_m=int(r)*scene.meters(picked),operator_note=note,
                         nearest_prior_gcp_m=nearest,nearest_cscl_id=pid,cscl_gap_m=np.linalg.norm(en(target,rd))))
        groups[tag].append([e,n])
        groups[tag+'-'+quadrant].append([e,n])
        groups[tag+'-offset'].append([e+20,n])
        groups[tag+'-mirror'].append(en(target,scene.ll([scene.w-picked[0],picked[1]])))
        if scratch:
            if tag not in boards:
                boards[tag]=Image.new('RGB',(scene.w,scene.h),'#1f2630')
            draw=ImageDraw.Draw(boards[tag])
            q=uv+(picked-uv)*4
            draw.line([tuple(uv),tuple(q)],fill='#f7ac41',width=3)
            draw.ellipse([tuple(uv-5),tuple(uv+5)],fill='#90d7e7')
            draw.ellipse([tuple(q-4),tuple(q+4)],fill='#f7ac41')
            draw.text(tuple(uv+[7,7]),v['point'],fill='white')
    for tag,board in boards.items():
        board.save(scratch/(tag+'.png'))
    report={k:group_summary(np.array(v)) for k,v in sorted(groups.items())}
    assert all(v['p95']>7 for k,v in report.items() if k.endswith(('-mirror','-offset')))
    assert len(rows)==60 and len(set((r['point'],r['year']) for r in rows))==60
    return sorted(rows,key=lambda r:(r['point'],r['year'])),report


def corridor(scene,sources):
    study=read(HERE/'corridor.json')
    dcm=[v for v in sources['BXDC'] if v.get('street_nm')=='Charlotte Street'][0]
    line=dcm['the_geom']['coordinates'][1]
    cs=[v for v in sources['BXCS'] if v.get('physicalid')=='98924'][0]['the_geom']['coordinates'][0][::-1]
    test={'dcp_length_m':np.linalg.norm(en(line[0],line[-1])),
          'cscl_length_m':np.linalg.norm(en(*cs)),'readings':{}}
    for year,x0,y0,x1,y1,radius in study['reads']:
        a=np.array([520+x0,605+y0])
        b=np.array([520+x1,605+y1])
        start,stop=scene.ll(a),scene.ll(b)
        bearing,_,length=G.inv(*start,*stop)
        test['readings'][year]=dict(length_m=length,bearing_deg=bearing,
            sensitivity_m=radius*(scene.meters(a)+scene.meters(b)),
            north_end_delta_en_m=en(line[0],start).tolist(),south_end_delta_en_m=en(line[-1],stop).tolist())
    return test


def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('review',type=Path)
    arg.add_argument('--raw',type=Path)
    arg.add_argument('--diagnostics',type=Path)
    arg.add_argument('--write',action='store_true')
    args=arg.parse_args()
    if args.diagnostics:
        if args.diagnostics.resolve().is_relative_to(ROOT):
            raise ValueError('Diagnostics must stay outside the checkout')
        args.diagnostics.mkdir(exist_ok=False,parents=True)
    def output(name,d):
        text=d if isinstance(d,str) else json.dumps(d,indent=2)+'\n'
        if args.write: (HERE/name).write_text(text)
        assert (HERE/name).read_text()==text,name
    sources=read(HERE/'axes.json')
    if args.raw:
        receipts=read(HERE/'receipts.json')
        for item in receipts:
            if item['sha256']: assert digest(args.raw/item['id'])==item['sha256']
        for key in sources: assert read(args.raw/key)==sources[key]
    scenes={k:Scene(args.review,v) for k,v in [('BX','charlotte_st'),('BK','eastern_pkwy')]}
    rows,report=challenge(scenes,sources,args.diagnostics)
    csvdata=StringIO()
    writer=csv.DictWriter(csvdata,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    output('residuals.csv',csvdata.getvalue())
    station=station_test(sources)
    for v in station['variants'].values():
        v['BK_pixel']=scenes['BK'].uv(v['lon_lat']).tolist()
    output('results.json',dict(axis=report,station=station,corridor=corridor(scenes['BX'],sources)))
    print('60 diagnostic readings. No fit. No acceptance.')

if __name__=='__main__':
    main()

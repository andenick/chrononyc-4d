"""Compare the actual 28 plan captures with a separate projection, with no pose fit."""
import argparse
import base64
import csv
from hashlib import sha256
import json
from pathlib import Path

import cv2
import numpy as np

from r1_pilots_bounds import require

# A priori camera magnifications and reasons to keep the evidence open.
CASES={
    '2009865':(4,'P.S. 61','Compare the north edge. The 1919 proposal specifies five stories. Roof relief and shadow preclude wall control.'),
    '2117970':(7,'Bristow & Jennings','Roof in 1996, courts in 2024. The building stays hidden. Date of change unknown.'),
    '3347227':(14,'Memorial Arch','Inspect the piers apart from the dark shadow. No independent exposure or receiver plane.'),
    '3029665':(4,'Central Library','Site before and after the 1941 opening. The later outline can include additions.'),
    '1017788':(7,'20 Union Square','Rear extension in 1955. The current outline is withheld in 1951. The earlier boundary is unresolved.'),
    '4008898':(7,'33-02 31st Avenue','Construction and imagery both dated 1924. The order is unknown. Doors remain unlocated.'),
    '4009053':(1.8,'Across 31st Avenue','The 1947 street symbols are displaced by tens of metres. No parcel, curb, grade or rail placement from this map.'),
}


def image(data):
    # Browser copy only. All measurements use the original PNG and local source.
    ok,encoded=cv2.imencode('.webp',data,[cv2.IMWRITE_WEBP_QUALITY,94])
    require(ok,'WebP encode')
    return 'data:image/webp;base64,'+base64.b64encode(encoded).decode()


def project(scene, row, zoom, source, w, h):
    points=np.array([p for part in row['parts'] for ring in part for p in ring])
    cx,cy=(points.min(axis=0)+points.max(axis=0))/2
    left,bottom,right,top=scene['box']
    scale=1.06*max((right-left)/w,(top-bottom)/h)/zoom
    x=(np.arange(w,dtype='float32')+.5-w/2)*scale+cx
    y=(h/2-.5-np.arange(h,dtype='float32'))*scale+cy
    u=(x-left)*source.shape[1]/(right-left)-.5
    v=(top-y)*source.shape[0]/(top-bottom)-.5
    u,v=np.meshgrid(u.astype('float32'),v.astype('float32'))
    return cv2.remap(source,u,v,cv2.INTER_LINEAR,borderValue=(43,32,18))


def compare(frame, ref):
    # Exclude the caption and controls, keep linework in the measured region.
    def strip(a):
        n=len(a)
        return cv2.cvtColor(a[n*29//100:n*78//100,::3],cv2.COLOR_BGR2GRAY).ravel()
    a=strip(frame)
    corr=lambda x:round(float(np.corrcoef(a,strip(x))[0,1]),5)
    return corr(ref),corr(ref[::-1])


def make(root, frames, out):
    rows=[]
    gallery=[]
    for shot in json.loads((frames/'studies.json').read_text()):
        if shot['phase']:
            continue
        slug,uid,year=shot['area'],shot['bin'],shot['year']
        scene=json.loads((root/'review'/slug/'scene.json').read_text())
        record,=[r for r in scene['records'] if r['id']==shot['record']]
        require(record['bin']==uid and scene['public'] is False,'Identity')
        asset=scene['images'][year]
        file=root/asset['path']
        png=frames/shot['frame']
        require(sha256(file.read_bytes()).hexdigest()==asset['sha256']==shot['reference'],'Source changed')
        require(sha256(png.read_bytes()).hexdigest()==shot['sha256'],'Capture changed')
        full=cv2.imread(str(png))
        stage=full[67:900,:1092] if shot['width']==1440 else full[:810,:780]
        zoom,title,note=CASES[uid]
        ref=project(scene,record,zoom,cv2.imread(str(file)),stage.shape[1],stage.shape[0])
        correct,flipped=compare(stage,ref)
        stats=dict(area=slug,bin=uid,year=year,width=shot['width'],frame=png.name,
                   frame_sha256=shot['sha256'],source_sha256=shot['reference'],zoom=zoom,
                   correlation=correct,inverted=flipped,accepted=False)
        print(png.name,correct,flipped)
        rows.append(stats)
        gallery.append(dict(**stats,stage=image(stage),reference=image(ref),title=title,note=note))
    out.mkdir(parents=True,exist_ok=True)
    with (out/'pairs.csv').open('w') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    require(len({(r['bin'],r['year'],r['width']) for r in rows})==28 and
            all(r['correlation']>.86 and r['correlation']>r['inverted']+.2 for r in rows),'Review divergent frames')
    template=(Path(__file__).parents[1]/'docs/program/pairs.html').read_text()
    (out/'Pairs.html').write_text(template.replace('/*PAIRS*/[]',json.dumps(gallery).replace('<',r'\u003c')))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','frames','out'):
        cli.add_argument(arg,type=Path)
    make(**vars(cli.parse_args()))

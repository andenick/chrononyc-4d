"""Private side-by-side patches. Crosses mark nominal positions, never offsets."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

import cv2
import numpy as np

from transfer import Site, DESIGN, HERE, digest, patch


def pair(site,row,wide=False):
    dim=472 if wide else 218
    h=round((50 if wide else 14)/np.mean(site.pitch))
    preview=[]
    for year in ('2024','1996'):
        pic=patch(site.rasters[year],row['pixel'],h)
        scaled=cv2.resize(pic,(dim,dim),interpolation=cv2.INTER_CUBIC)
        cv2.drawMarker(scaled,(dim//2,dim//2),(0,175,255),cv2.MARKER_CROSS,12,1)
        preview.append(scaled)
    return np.hstack(preview)


def label(img,text):
    strip=np.full((26,img.shape[1],3),25,np.uint8)
    cv2.putText(strip,text,(8,18),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv2.LINE_AA)
    return np.vstack([strip,img])


def render(review,curbs,folder):
    assert not folder.resolve().is_relative_to(HERE.parents[3])
    design=json.loads(DESIGN.read_text())
    summary=json.loads((folder/'summary.json').read_text())
    choices=[]
    broad=[]
    all_rows=[]
    for slug in design['centers_m']:
        site=Site(review,slug,curbs)
        area=summary['areas'][slug]
        assert site.receipts==area['hashes']
        assert digest(folder/(slug+'.json'))==area['row_digest']
        rows=json.loads((folder/(slug+'.json')).read_text())
        all_rows+=rows
        keep=[r for r in rows if not r['match']['reject']]
        curb=max(rows[25:],key=lambda r:r['match']['forward']['score'])
        for r in keep+[curb]:
            m=r['match']
            print(slug,r['id'],r['xy'],r['curb_m'],m['delta_m'],m['forward'],m['cycle_m'],m['scale_m'],m['reject'])
            tag=f"{slug} {r['id']}  2024 / 1996   score {m['forward']['score']:.3f}"
            choices.append(label(pair(site,r),tag))
        center=rows[12]
        broad.append(label(pair(site,center,True),slug+'  G13 2024 / 1996'))
        cv2.imwrite(str(folder/(slug+'.jpg')),broad[-1])
    print('rejects',Counter(code for row in all_rows for code in row['match']['reject']))
    print('fraction',[(r['id'],r['controls']['fraction']['reject'])
          for r in all_rows if r['controls']['fraction']['reject']])
    cv2.imwrite(str(folder/'cases.jpg'),np.vstack([np.hstack(choices[i:i+2]) for i in range(0,len(choices),2)]))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ['review','curbs','out']:p.add_argument(name,type=Path)
    args=p.parse_args()
    render(args.review,args.curbs,args.out)

"""Compare the first wet-glare and shadow failures with the revised browser captures."""
import argparse
import json
from PIL import Image
import numpy as np
from pathlib import Path
from r1h_light import digest,require


def sample(path,slug,number):
    row=json.loads((path/slug/'frames.json').read_bytes())[number]
    src=path/slug/row['frame']
    require(digest(src.read_bytes())==row['sha256'],'Changed image')
    return np.array(Image.open(src).convert('RGB')),row


def audit(before,after):
    record=dict(accepted=False,pairs=[])
    for slug,indices in [('eastern_pkwy',[108,132,161,185]),('astoria_33_31',[26])]:
        for num in indices:
            pair=[]
            for folder in (before,after):
                im,r=sample(folder,slug,num)
                require(r['condition']=='rain' and r['hour']==9,'Wrong test')
                pair.append(dict(filename=r['frame'],sha256=r['sha256'],white=int((im==255).all(axis=2).sum())))
            require(pair[0]['filename']==pair[1]['filename'] and pair[0]['white']>0 and not pair[1]['white'],'Glare')
            record['pairs'].append(pair)
    for slug,num,x,y,w,h in [('charlotte_st',57,236,240,40,66),('charlotte_st',87,236,240,40,66),
                             ('union_square',0,602,289,163,1)]:
        test=dict(samples=[])
        for folder in (before,after):
            im,r=sample(folder,slug,num)
            require(r['view']=='detail','Camera')
            left=205 if folder==before and slug=='charlotte_st' else x
            patch=im[y:y+h,left:left+w,0]
            test['samples'].append(dict(box=[left,y,w,h],filename=r['frame'],sha256=r['sha256'],red=[int(patch.min()),int(patch.max())]))
        record.setdefault('flat_sections',[]).append(test)
        a,b=[v['red'] for v in test['samples']]
        require(a[1]>a[0] and b[0]==b[1],'Striping')
    return record


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('before','after'):
        cli.add_argument(key,type=Path)
    print(json.dumps(audit(**vars(cli.parse_args())),indent=2))

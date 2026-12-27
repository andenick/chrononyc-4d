"""Compare four dated sets of candidate views against expected camera inputs and depth controls."""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
manifest=json.loads((root/'run.json').read_text())
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not manifest['errors'] and manifest['app']==digest(root/'pack/index.html')
profiles=json.loads((here/'profiles.json').read_text())
poses={p['key']:p for p in json.loads((here/'poses.json').read_text())}
report={'app':manifest['app'],'cases':{}}
for area,bin_id in [('bx','2009865'),('bk','3029665')]:
    for key in ['eye']+[k for k in poses if k.startswith(area)]:
        sheet=Image.new('RGB',(1500,4*220))
        draw=ImageDraw.Draw(sheet)
        for i,year in enumerate(['1924','1951','1996','2024']):
            name=f'{area}-{year}-07-01-{key}'
            path=root/'frames'/(name+'.json')
            r=json.loads(path.read_text())
            assert digest(path)==manifest['frames'][name]
            if key!='eye':
                assert all(r[k]==poses[key][k] for k in ['eye','target','key','area'])
            assert r['stable']==3 and r['hfov']==55
            code={v['code']:v['bin'] for v in r['rows']}
            for j,kind in enumerate(['color','id','depth','map','trace']):
                image=root/'frames'/(name+'-'+kind+'.png')
                assert digest(image)==r['sha256'][kind]
                frame=Image.open(image).convert('RGB')
                if kind in ['id','depth']:
                    num=np.asarray(frame,dtype='int32')@[65536,256,1]
                    if kind=='id':
                        ids=num
                        frame=Image.fromarray(np.uint8(np.where(ids,ids*79%215+40,0))).convert('RGB')
                    else:
                        z=num
                        frame=Image.fromarray(np.uint8(np.clip(z/600,0,255))).convert('RGB')
                sheet.paste(frame.resize((300,200)),(j*300,i*220))
            draw.text((0,i*220+200),name,fill='white')
            assert np.array_equal(z>0,ids>0)
            assert {str(int(a)):int(n) for a,n in zip(*np.unique(ids,return_counts=True))}==r['counts']
            center=code.get(ids[240,360])
            if year=='2024':
                assert center==bin_id
            row={'center':center,'depth_m':int(z[240,360])/1000,'target_pixels':0,'edge_LTRB':None}
            for k,v in code.items():
                if v==bin_id:
                    mask=ids==k
                    row.update(target_pixels=int(mask.sum()),edge_LTRB=[int(edge.sum()) for edge in [mask[:,0],mask[0],mask[:,-1],mask[-1]]])
            if key in profiles and row['target_pixels']:
                d=profiles[key]
                row['aim_depth_m']=round(float(np.hypot(d['first_face_m'],d['axis_face_z']-1.65)),3)
            print(name,row)
            report['cases'][name]=row
        if len(sys.argv)>3:
            sheet.save(Path(sys.argv[3])/(area+key+'.jpg'),quality=94)
s=json.dumps(report,indent=2)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(s)
else:
    assert s==(here/'frames.json').read_text()

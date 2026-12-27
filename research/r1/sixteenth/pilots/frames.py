"""Recheck B sidecars against PNGs. Optional argument 2 is an existing private scratch directory."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import binary_fill_holes
from PIL import Image, ImageDraw

root = Path(sys.argv[1])
manifest = json.loads((root/'run.json').read_text())
assert manifest['app'] == hashlib.sha256((root/'pack/index.html').read_bytes()).hexdigest()
checked = set()
out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
for key, timeline in [('bx', ['1924-07-01', '2017-07-01', '2026-12-26']), ('bk', ['1941-01-31', '1941-02-01','1951-07-01','2017-07-01'])]:
    poses = ['eye', 'street'+('2009865' if key == 'bx' else '3029665'), 'plan']
    poses += [prefix+str(a) for prefix in ('orbit','wide') for a in range(0,360,30)]
    seen = {}
    for date in timeline+['survey']:
        directory = root/('survey' if date == 'survey' else 'frames')
        if out:
            sheet = Image.new('RGB',(1080,7*198))
            pen = ImageDraw.Draw(sheet)
        gaps = {}
        hits = {}
        hashes = []
        for i, pose in enumerate(poses):
            base = f'{key}-{date}-{pose}'
            sidecar = (directory/f'{base}.json').read_bytes()
            assert hashlib.sha256(sidecar).hexdigest() == manifest['frames'][base]
            checked.add(base)
            row = json.loads(sidecar)
            for kind in ('color','depth','id'):
                digest = hashlib.sha256((directory/f'{base}-{kind}.png').read_bytes()).hexdigest()
                assert digest == row['sha256'][kind], base
            hashes.append(row['sha256']['color'])
            im = Image.open(directory/f'{base}-id.png').convert('RGB')
            assert im.size == (720,480)
            if date in ('survey','2017-07-01'):
                mask = np.asarray(im)[:,:,0] != 0
                voids = binary_fill_holes(mask) ^ mask
                if voids.any():
                    gaps[pose] = int(voids.sum())
            box = im.getbbox()
            occupied = sum(n for n,c in im.getcolors() if c != (0,0,0))
            assert occupied == sum(row['pixels'].values())
            assert bool(box) == (date != '1941-01-31')
            if box:
                x,y,u,v=box
                hits[pose]=(min(x,y,720-u,480-v),occupied)
            if out:
                a,b=(i%4)*270,(i//4)*198
                sheet.paste(Image.open(directory/f'{base}-color.png').resize((270,180)),(a,b))
                pen.text((a,b+180),pose,fill='white')
        if out:
            sheet.save(out/f'{key}-{date}.jpg',quality=90)
        print(key,date,'identical to',seen.get(tuple(hashes)),'eye/street/plan',list(hits.values())[:3])
        for prefix in ('orbit','wide'):
            margins=[m for k,(m,n) in hits.items() if k.startswith(prefix)]
            if margins:
                print(prefix,'minimum',min(margins),'touches',margins.count(0))
        if gaps:
            print("enclosed background pixels", gaps)
        seen[tuple(hashes)]=date
    base = root/'frames'/f'{key}-2017-07-01-plan'
    study = root/'survey'/f'{key}-survey-plan'
    a,b = (json.loads(p.with_suffix('.json').read_text()) for p in (base,study))
    assert all(a[t]==b[t] for t in ['projection','eye','target','up','width','matrix'])
    pair = []
    for p in (base,study):
        im = Image.open(p.with_name(p.name+'-id.png')).convert('RGB')
        y,x = np.where(np.asarray(im)[:,:,0] != 0)
        mask = set(zip(x,y))
        pair.append(mask)
        print(key,p.name,im.getbbox(),'column 360 extent',min(y for x,y in mask if x==360),max(y for x,y in mask if x==360))
    old,new = pair
    print(key,'IoU',len(old&new)/len(old|new),'only pilot',len(old-new),'only stepped',len(new-old))

assert len(checked) == 243
assert checked == {k for k in manifest['frames'] if k.startswith(('bx-', 'bk-'))}

# Verify which side receives the entrance rectangle, independently of camera appearance.
import struct
mesh, = (root/'pack/tilesets').glob('*/meshes/*2009865.glb')
raw = mesh.read_bytes()
length, = struct.unpack_from('<I', raw, 12)
data = json.loads(raw[20:20+length])
assert data['nodes'] == [{'mesh': 0}]
door, = (p for p in data['meshes'][0]['primitives'] if 'dark' in data['materials'][p['material']]['name'])
a = data['accessors'][door['attributes']['POSITION']]
assert a['componentType']==5126 and a['type']=='VEC3'
v = data['bufferViews'][a['bufferView']]
assert v.get('byteStride',12)==12
coords = np.frombuffer(raw,dtype='<f4',count=a['count']*3,
                       offset=28+length+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
scene_xyz = coords[:,[0,2,1]] * np.array([1,-1,1])
print('school dark primitive',hashlib.sha256(raw).hexdigest(),scene_xyz.min(0),scene_xyz.max(0))
print('launcher',hashlib.sha256((root/'pack/index.html').read_bytes()).hexdigest())
if (root.parent/'a/frames').is_dir():
    for slug in ['bx','bk']:
        pairs = [(f,root/'frames'/f.name) for f in (root.parent/'a/frames').glob(slug+'-*.png')
                 if (root/'frames'/f.name).is_file()]
        print(slug,'common PNGs',len(pairs),'identical',sum(f.read_bytes()==g.read_bytes() for f,g in pairs))

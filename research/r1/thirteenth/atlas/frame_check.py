"""Replay observed B to C canvas changes for the two atlas sites."""
from pathlib import Path
import sys
from PIL import Image, ImageChops

for site in ('union_square','astoria_33_31'):
    first,last=(Path(f)/site for f in sys.argv[1:])
    assert {p.name for p in first.glob('*.jpg')}=={p.name for p in last.glob('*.jpg')}
    for key in ['photo','plan','profile']:
        glob=key+'-*.png'
        before=sorted(first.glob(glob))
        after=sorted(last.glob(glob))
        assert len(before)==len(after)>0
        if key!='profile':
            assert all(a.read_bytes()==b.read_bytes() for a,b in zip(before,after))
        else:
            originals=[Image.open(p).convert('RGB') for p in before]
            for p in after:
                im=Image.open(p).convert('RGB')
                assert im.size==(800,800)
                diffs=[ImageChops.difference(im,x).getbbox() for x in originals]
                assert any(box and box[1]>=746 and box[3]<=770 for box in diffs),p.name
        print(site,key,len(after))

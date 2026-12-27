"""Optional, read-only public NOAA downloads, under 7 MB on disk."""
from study import *
from datetime import datetime,timezone
from urllib.request import urlopen

def acquire(pack,scratch,dest):
    src=sources(scratch)
    missing=[]
    for area in AREAS:
        a=Study(pack,area)
        for k in a.keys:
            g=a.p[k]
            a.roi=g.buffer(9)
            for key,n in plan(a,src,'9306'):
                if key not in src and key not in missing:missing.append(key)
    assert len(missing)<=40
    budget=6900000
    rows=[]
    for key in missing:
        url='https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/9306/ept-data/'+key[6:]+'.laz'
        path=dest/key
        if not path.exists():
            with urlopen(url,timeout=15) as resp:b=resp.read(min(800000,budget)+1)
            assert b[:4]==b'LASF'
            if len(b)>budget:break
            assert len(b)<=800000
            path.write_bytes(b)
        budget-=path.stat().st_size
        assert budget>=0
        rows.append(dict(key=key,url=url,sha256=pin(path),utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(),
            bytes=path.stat().st_size,public_export=False))
        (dest/'receipts.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(len(rows),budget)
if __name__=='__main__':acquire(*(Path(s) for s in sys.argv[1:]))

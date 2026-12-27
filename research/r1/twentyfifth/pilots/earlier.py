"""Fill the 4920 gap at Bristow first, spend at most 1.45 MB on the three UIDs."""
from acquire import *

def earlier(pack,scratch,dest):
    src=sources(scratch)
    area=Study(pack,'BX')
    rows=[]
    budget=1450000
    for name in ('2117970','2088011','2127567'):
        area.roi=area.shapes[name].buffer(9)
        while len(rows)<18:
            keys=[key for key,n in plan(area,src,'4920') if key not in src]
            if not keys:break
            key=keys[0]
            hierarchy=key.startswith('H4920_')
            assert hierarchy or key.startswith('L4920_')
            path=dest/key
            url='https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/4920/'+('ept-hierarchy/' if hierarchy else 'ept-data/')+key[6:]+('.json' if hierarchy else '.laz')
            if not path.exists():
                with urlopen(url,timeout=15) as resp:b=resp.read(budget+1)
                if len(b)>budget:break
                if hierarchy:assert isinstance(json.loads(b),dict)
                else:assert b[:4]==b'LASF'
                path.write_bytes(b)
            budget-=path.stat().st_size
            assert budget>=0
            src[key]=path
            rows.append(dict(key=key,url=url,sha256=pin(path),utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(),
                bytes=path.stat().st_size,public_export=False))
            (dest/'earlier.json').write_text(json.dumps(rows,indent=2)+'\n')
        print(name,budget,len(rows),len(keys))
        if keys:break
if __name__=='__main__':earlier(*(Path(s) for s in sys.argv[1:]))

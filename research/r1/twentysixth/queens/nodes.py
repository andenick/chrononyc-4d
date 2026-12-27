"""Discover the two bounded EPT windows. Reads historic receipts and never overwrites old caches."""
import concurrent.futures
import datetime
from hashlib import sha256
import json
from pathlib import Path
import sys
from threading import Lock

PACKETS=('r1h-atlas','r1l-atlas','r1m/raw','r1n-atlas','r1j-atlas','r1r/raw','r1t/raw','r1z-qn')
SCRATCH=Path(sys.argv[1])
OUT=SCRATCH/'r1z-qn'
OUT.mkdir(exist_ok=True)
ACCESS=Lock()
AREAS=[((-130,161,-3),(-82,205,55)),((167,-284,-3),(215,-238,55))]
record={}


def find(k):
    for folder in PACKETS:
        if (SCRATCH/folder/k).is_file() and (SCRATCH/folder/(k+'.json')).is_file():
            return SCRATCH/folder/k
    return OUT/k


def cache(key,url):
    import requests
    name=OUT/key
    with requests.get(url,timeout=24,stream=True) as reply:
        reply.raise_for_status()
        blob=next(reply.iter_content(2500000))
        if key.startswith('L'):
            assert blob.startswith(b'LASF') and len(blob)<2500000
        else:
            json.loads(blob)
        with ACCESS:
            if sum(f.stat().st_size for f in OUT.iterdir())+len(blob)>12800000:
                raise RuntimeError('scratch budget')
            name.write_bytes(blob)
            (OUT/(key+'.json')).write_text(json.dumps(dict(url=url,sha256=sha256(blob).hexdigest(),
                utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),http=reply.status_code)))
            print(key,len(blob),flush=True)


def pin(k):
    p=find(k)
    rec=json.loads((p.parent/(k+'.json')).read_bytes())
    digest=sha256(p.read_bytes()).hexdigest()
    assert rec['sha256']==digest
    record[k]=dict(cache=str(p.relative_to(SCRATCH)),sha256=digest,url=rec['url'],utc=rec['utc'])
    return p


def run(code):
    root='https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/'+code+'/'
    pin('XML'+code)
    j=json.loads(pin('EPT'+code).read_bytes())
    assert j['srs']['horizontal']=='6347' and j['srs']['vertical']=='5703'
    b=j['bounds']
    scene=json.loads((SCRATCH/'r1y/viewer/pack/review/astoria_33_31/scene.json').read_bytes())
    origin=[v-w for v,w in zip(scene['extent'][:2],scene['box'][:2])]+[0]
    todo=['H'+code]
    nodes={}
    for key in todo:
        if not find(key).exists():
            if '--fetch' not in sys.argv:
                print('missing hierarchy',key)
                continue
            cache(key,root+'ept-hierarchy/'+key.split('_')[1]+'.json')
        for part,n in json.loads(pin(key).read_bytes()).items():
            d,i,j,k=map(int,part.split('-'))
            w=(b[3]-b[0])/2**d
            low=[v-o+a*w for v,o,a in zip(b,origin,[i,j,k])]
            if not any(all(v+w>m and v<M for v,m,M in zip(low,mn,mx)) for mn,mx in AREAS):
                continue
            if n==-1:
                if 'H'+code+'_'+part not in todo:
                    todo.append('H'+code+'_'+part)
            elif n>0:
                nodes['L'+code+'_'+part]=n
    fresh={k:n for k,n in nodes.items() if not find(k).exists()}
    print(code,len(nodes),len(fresh),sum(fresh.values()),flush=True)
    if fresh and '--fetch' in sys.argv:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda k:cache(k,root+'ept-data/'+k.split('_')[1]+'.laz'),fresh))
    for k,n in sorted(nodes.items()):
        if find(k).exists():
            pin(k)
            record[k]['n']=n
        else:
            print(k,n)


if __name__=='__main__':
    for code in ['4920','9306']:
        run(code)
    (OUT/'nodes.json').write_text(json.dumps(record,indent=1,sort_keys=True)+'\n')

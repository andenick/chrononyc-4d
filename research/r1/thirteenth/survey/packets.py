"""Reconcile the fixed target windows against the NOAA public EPT octree."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import requests

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
URL='https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/'


def run(folder,prior,fetch):
    assert not folder.resolve().is_relative_to(ROOT)
    folder.mkdir(exist_ok=True)
    targets=json.loads((HERE/'design.json').read_bytes())['areas']
    windows=[v['window'] for s in targets.values() for v in s['targets'].values()]
    manifest=HERE/'packets.json'
    pins=json.loads(manifest.read_bytes()) if manifest.exists() else {}
    receipts={}

    def get(layer,key,relative,n=None):
        url=URL+layer+'/'+relative
        output=folder/key
        assert not output.is_symlink() and not output.with_suffix('.json').is_symlink()
        for d in (folder,*prior):
            path=d/key
            if path.is_file():
                doc=json.loads(path.with_suffix('.json').read_bytes())
                raw=path.read_bytes()
                assert doc['url']==url and doc['sha256']==sha256(raw).hexdigest()
                stamp=doc['utc']
                break
        else:
            if not fetch:
                raise FileNotFoundError(key)
            with requests.get(url,stream=True,allow_redirects=False,timeout=30) as r:
                if r.status_code!=200:
                    raise RuntimeError((key,r.status_code))
                raw=r.raw.read(5000001,decode_content=True)
            stamp=datetime.now(timezone.utc).isoformat()
        assert 0<len(raw)<=5000000
        if n is not None:
            assert raw[:4]==b'LASF'
        else:
            json.loads(raw)
        record=dict(url=url,sha256=sha256(raw).hexdigest(),bytes=len(raw),count=n,utc=stamp)
        if pins:
            assert all(pins[key][k]==v for k,v in record.items() if k!='utc')
        if not output.exists():
            output.write_bytes(raw)
            output.with_suffix('.json').write_text(json.dumps(record))
        receipts[key]=record
        return raw

    for layer in ('9306','4920'):
        b=json.loads(get(layer,'EPT'+layer,'ept.json'))['bounds']
        todo=['0-0-0-0']
        jobs=[]
        for idx in todo:
            key='H'+layer+('_'+idx if idx!='0-0-0-0' else '')
            data=json.loads(get(layer,key,'ept-hierarchy/'+idx+'.json'))
            for k,n in data.items():
                d,i,j,z=map(int,k.split('-'))
                r=(b[3]-b[0])/2**d
                x,y,h=b[0]+i*r,b[1]+j*r,b[2]+z*r
                if h>120 or h+r<=-3 or not any(x<=X and x+r>a and y<=Y and y+r>c for a,c,X,Y in windows):
                    continue
                if n==-1:
                    todo.append(k)
                elif n>0:
                    jobs.append((layer,'L'+layer+'_'+k,'ept-data/'+k+'.laz',n))
        assert len(jobs)<400 and len(set(jobs))==len(jobs) and sum(job[-1] for job in jobs)<12000000
        print(layer,len(jobs),sum(job[-1] for job in jobs),flush=True)
        with ThreadPoolExecutor(4) as pool:
            for start in range(0,len(jobs),12):
                assert sum(a['bytes'] for a in receipts.values())<225000000
                list(pool.map(lambda j:get(*j),jobs[start:start+12]))
    assert not pins or pins.keys()==receipts.keys()
    (folder/'packets.json').write_text(json.dumps(receipts,sort_keys=True,indent=2)+'\n')
    print(len(receipts),sum(v['bytes'] for v in receipts.values()))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('prior',type=Path,nargs='*')
    cli.add_argument('--fetch',action='store_true')
    run(**vars(cli.parse_args()))

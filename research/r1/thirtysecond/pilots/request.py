"""Cache public-domain historical references outside the tree, same-origin read only."""
import hashlib, json, requests,sys,datetime
from pathlib import Path
from urllib.parse import urlencode
cache=Path(sys.argv[1])
assert cache.resolve()==Path('/workspace/scratch/r1af-pilots')
def collect(id,url):
    out=cache/id
    log=cache/(id+'.jsonlog')
    if log.exists():
        return
    cap=min(19500000,38000000-sum(x.stat().st_size for x in cache.iterdir()))
    assert cap>0 and out.parent==cache
    row=dict(id=id,url=url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),public=False,sha256=None)
    try:
        with requests.get(url,timeout=12,stream=True) as h:
            row['status']=h.status_code
            h.raise_for_status()
            b=h.raw.read(cap+1,decode_content=True)
            if len(b)>cap:raise ValueError('Exceeds budget')
            out.write_bytes(b)
            row.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    except (requests.RequestException,ValueError) as exc:
        row['error']=type(exc).__name__
    print(id,row.get('status'),row.get('bytes'),flush=True)
    log.write_text(json.dumps(row)+'\n')
if __name__=='__main__':
    for arg in sys.argv[2:]:
        id,src=arg.split('=',1)
        url='https://archive.org/'
        if src.startswith('?'):
            url+='advancedsearch.php?'+urlencode({'q':src[1:],'fl[]':'identifier,title,date','rows':75,'output':'json'})
        else:
            url+='download/'+src
        collect(id,url)

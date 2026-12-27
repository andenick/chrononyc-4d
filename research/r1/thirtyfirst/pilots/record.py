"""Review US periodical OCR in memory, keep digests and line offsets only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import re,json,sys,hashlib,requests
cache=Path(sys.argv[1]).resolve()
assert cache==Path('/workspace/scratch/r1ae-pilots')
def probe(n):
    name=f'realestaterecord{n}newy'
    url=f'https://archive.org/download/{name}/{name}_djvu.txt'
    path=cache/f'journal{n}.jsonlog'
    if path.exists():return
    out={'id':f'journal{n}','url':url,'utc':datetime.now(timezone.utc).isoformat(),'public':False,'sha256':None}
    try:
        with requests.get(url,stream=True,timeout=25) as res:
            out['status']=res.status_code
            res.raise_for_status()
            raw=res.raw.read(28000001,decode_content=True)
            if len(raw)>28000000:raise ValueError
        out.update(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
        lines=raw.decode(errors='replace').splitlines()
        found=[]
        for i,line in enumerate(lines):
            t=' '.join(' '.join(lines[i:i+2]).split())
            if (re.search(r'(?i)b[o0]st[o0]n (?:r.|road)[,.;: ]+1[5s][0o]0\b',t)
                or (re.search(r'(?i)Boston|2966',t) and re.search(r'(?i)Charlotte|2966|70[1i]\.10',t) and re.search(r'(?i)Boston',t))):
                if not found or i+1>found[-1]+1:
                    found.append(i+1)
                    print(n,i+1,flush=True)
        out['lines']=found
    except (requests.RequestException,ValueError) as e:out['error']=type(e).__name__
    path.write_text(json.dumps(out)+'\n')
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(probe,sys.argv[2:]))

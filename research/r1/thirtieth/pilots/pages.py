"""Selected historical sources from public-domain US periodicals. Keep scans private."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,sys,requests,datetime,hashlib
scratch=Path(sys.argv[1]);assert not scratch.resolve().is_relative_to(Path(__file__).resolve().parents[4])
def one(key):
    volume,leaf=key.split('-')
    base='realestaterecord'+volume+'newy'
    url='https://archive.org/download/'+base+'/'+(base+'_page_numbers.json' if leaf=='index' else 'page/n'+leaf+'.jpg')
    dst=scratch/key;receipt=dst.with_suffix('.jsonlog')
    if receipt.exists():return json.loads(receipt.read_text())
    out=dict(key=key,url=url,public=False,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=None)
    try:
        with requests.get(url,stream=True,timeout=24) as r:
            out['http']=r.status_code
            r.raise_for_status()
            data=r.raw.read(2400001,decode_content=True)
            assert len(data)<=2400000
            dst.write_bytes(data)
            out.update(sha256=hashlib.sha256(data).hexdigest(),size=len(data))
    except (requests.RequestException,AssertionError) as e:
        out.update(error=type(e).__name__)
    receipt.write_text(json.dumps(out)+'\n')
    print(key,out.get('http'),out.get('size'),flush=True)
    return out
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(one,sys.argv[2:]))
    (scratch/'pages.json').write_text(json.dumps(rows,indent=2)+'\n')

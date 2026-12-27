"""Verify line context in memory. Print page markers and legal dimensions only."""
from pathlib import Path
import requests,json,hashlib,sys,re
from concurrent.futures import ThreadPoolExecutor
def examine(pair):
    n,marks=pair
    row=json.loads((Path(sys.argv[1])/f'journal{n}.jsonlog').read_text())
    with requests.get(row['url'],timeout=22,stream=True) as res:
        raw=res.raw.read(28000001,decode_content=True)
        assert row['sha256']==hashlib.sha256(raw).hexdigest()
    lines=raw.decode(errors='replace').splitlines()
    for i in marks:
        text=' '.join(' '.join(lines[i-1:i+11]).split())
        pages=[z.strip() for z in lines[max(0,i-950):i+950] if re.fullmatch(r' *\d{1,3} *',z) or re.fullmatch(r' *[A-Za-z]+ +\d{1,2}, +191[56] *',z)]
        print(n,i,pages[:16],text.split(';')[0].split('va-')[0][:140],flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(examine,[(95,[121237,123736,123743,124054]),(98,[4706,107386]),(97,[357729,426115])]))

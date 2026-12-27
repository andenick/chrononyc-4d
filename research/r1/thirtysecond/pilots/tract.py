"""Read public 1916 property journal OCR in memory to locate dates and boundary terms."""
import sys,hashlib,json,requests,re
from pathlib import Path
info=json.loads((Path(sys.argv[1])/'journal98.jsonlog').read_text())
with requests.get(info['url'],timeout=24,stream=True) as r:
    r.raise_for_status()
    raw=r.raw.read(17000000,decode_content=True)
    assert hashlib.sha256(raw).hexdigest()==info['sha256']
lines=raw.decode(errors='replace').splitlines()
for i in info['lines']:
    labels=[k.strip() for k in lines[i-560:i+600] if re.fullmatch(r' *\d{1,3} *| *[a-zA-Z]+ +\d{1,2}, +1916 *',k)]
    t=' '.join(' '.join(lines[i-1:i+4]).split())
    print(i,labels[:14],t.split(';')[0][:110] if 'Boston' in t else '-')

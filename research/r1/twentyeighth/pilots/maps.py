"""NOAA Historical Map and Chart Collection Deep Zoom controls. Metadata and private review only."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import sys,json,requests,concurrent.futures,math,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent
R=D.parents[1]
read=lambda p:json.loads(p.read_bytes())
pin=lambda p:sha256(p.read_bytes()).hexdigest()
design=read(D/'design.json')
assert pin(D/'design.json')=='2744cd0a26bb0eef195461fdabb7a5a1a95ffbb8fe11d603fb51282d8dfb71db'
codes={'brook':'T00789-00-1859','will':'T00917-00-1863','har':'T00658B-00-1859','isle':'T00675-00-1857','bay':'369-00-1845'}
root='https://historicalcharts.noaa.gov/preview/'
def get(item):
    label,url=item; path=s/label
    if not path.exists():
        assert '--fetch' in sys.argv
        r=requests.get(url,timeout=20)
        assert len(r.content)<1250000
        path.write_bytes(r.content)
        (s/(label+'.code')).write_text(str(r.status_code))
    return dict(key=label,url=url,bytes=path.stat().st_size,sha256=pin(path),status=int((s/(label+'.code')).read_text()),utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())
if __name__=='__main__':
    s=Path(sys.argv[1]);assert not s.resolve().is_relative_to(R.parents[1])
    scopes=read(D/'panels.json')
    entries=[]
    for name in ['TNY','NY']:
        chart=s.parent/'r1u-atlas'/name
        meta=read(chart.with_suffix('.json'))
        assert pin(chart)==meta['sha256'];entries.append(meta)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        entries.extend(pool.map(get,[(k+'.dzi',root+v+'.dzi') for k,v in codes.items()]))
        todo=[]
        for k,ref in codes.items():
            if ref not in (s.parent/'r1u-atlas'/('NY' if k=='bay' else 'TNY')).read_text():raise ValueError(k)
            try:
                xml=ET.parse(s/(k+'.dzi')).getroot(); print(k,xml.attrib,xml[0].attrib)
            except ET.ParseError:continue
            for z,x,y in scopes[k]:todo.append((f'{k}-{z}-{x}_{y}.jpg',f'{root}{ref}_files/{z}/{x}_{y}.jpeg'))
        entries.extend(pool.map(get,todo))
    assert sum(r['bytes'] for r in entries)<17000000
    (s/'maps.json').write_text(json.dumps(dict(public=False,source='NOAA Historical Map and Chart Collection. Historical use only. Never for navigation.',entries=entries),indent=2)+'\n')

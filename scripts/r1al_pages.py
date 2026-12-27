"""Bind the current batch of observations to private captures and verified public-domain scans."""
from pathlib import Path
import io
import gzip
import sys
import json
import base64
from hashlib import sha256

from PIL import Image
from qa_r1al_ground import DATA
from r1ah_catalog import GROUPS, locations

AREAS={'charlotte_st':'Charlotte Street','eastern_pkwy':'Eastern Parkway',
       'union_square':'Union Square','astoria_33_31':'Astoria · 33rd St & 31st Ave'}


def jpg(data,digest):
    if sha256(data).hexdigest()!=digest:
        raise ValueError('Page digest')
    with Image.open(io.BytesIO(data)) as image:
        if image.format!='JPEG':
            raise ValueError('Expected JPEG')
        image.verify()
    return 'data:image/jpeg;base64,'+base64.b64encode(data).decode()


def assemble(site,areas,cache,output):
    if output.resolve().is_relative_to(DATA.parents[2]):
        raise ValueError('Use an unsynced directory outside Git')
    proof=json.loads((areas/'report.json').read_bytes())
    if proof['index']!=sha256((site/'index.html').read_bytes()).hexdigest() or proof['errors']:
        raise ValueError('Viewer mismatch')
    links=locations(DATA/g/'trace.csv' for g in GROUPS)
    scans={t['sha256'] for group in links.values() for t in group if
           t['url'].startswith('https://archive.org/download/') and t['url'].endswith('.jpg')}
    if len(scans)!=32:
        raise ValueError('Scan inventory')
    records=json.loads((DATA/'manhattan/receipts.json').read_bytes())['sources']
    paths=[cache/t['cache'] for t in records.values() if t.get('sha256') in scans]
    paths.extend((cache/'al-pilots').glob('*.jpg'))
    paths.extend((cache/'al-qn/retry').glob('*'))
    images={}
    for p in paths:
        if not p.is_file() or p.stat().st_size>2000000:
            continue
        data=p.read_bytes()
        if data.startswith(b'\x1f\x8b'):
            data=gzip.decompress(data)
        h=sha256(data).hexdigest()
        if h in scans:
            images[h]=jpg(data,h)
    if images.keys()!=scans:
        raise ValueError('Missing printed page')
    doc={}
    for area,name in AREAS.items():
        path=site/'review/archive'/(area+'.json')
        catalog=json.loads(path.read_bytes())
        if catalog['public'] is not False or sha256(path.read_bytes()).hexdigest() not in (site/'index.html').read_text():
            raise ValueError(area)
        capture=area+'-1924-1924.jpg'
        shot=jpg((areas/capture).read_bytes(),proof['items'][capture]['sha256'])
        items=[]
        for q in catalog['rows']:
            for n in q['notes']:
                if n['report'].startswith('R1AL_'):
                    if n['trace']!=links.pop((q['id'],n['observation'])) or n['status']!='open':
                        raise ValueError(q['id'])
                    items.append(dict(n,period=q['period'],category=catalog['scopes'][n['scope']]))
        doc[area]=dict(name=name,shot=shot,notes=items)
    if links:
        raise ValueError('Unmatched readings')
    template=(DATA.parents[2]/'viewer/pages.template.html').read_text()
    payload=json.dumps(dict(areas=doc,images=images),separators=(',',':'),sort_keys=False).replace('<','\\u003c')
    output.write_text(template.replace('/*RECORDS*/',payload))
    print(sha256(output.read_bytes()).hexdigest(),output.stat().st_size)


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

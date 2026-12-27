"""Bind OCR citations to printed pages in the same edition without replacing earlier records."""
from pathlib import Path
import csv
import io
from hashlib import sha256
import json
import re
import sys
from r1al_pages import AREAS,jpg
from r1ah_catalog import GROUPS,locations,sha,ROOT

DATA=ROOT/'research/r1/thirtyninth'
OLD=DATA.parent/'thirtyeighth'
PAGE=re.compile(r'https://archive\.org/download/([A-Za-z0-9_.-]+)/page/[A-Za-z0-9_.-]+\.jpg')


# Pin the reviewed OCR-to-page tables, including exact keys, locators, URLs
# and scan hashes. An edition alone cannot distinguish two valid leaves.
REVIEWED={
    'manhattan':'8efc333508091a1907e5c5f21d1a5efc703168d6f875519050a6f1b61e84e336',
    'queens':'035181629c5aefd5ad76c927683f5671a91d682bcdfd95ffcbd8a654fd5e3471',
}


def add_page(trace,row):
    row=dict(row)
    previous=row.pop('previous')
    match=PAGE.fullmatch(row['url'])
    if (not match or not row['locator'].strip() or not re.fullmatch('[0-9a-f]{64}',row['sha256'])):
        raise ValueError('Unverified page')
    item=match[1]
    ocr=f'https://archive.org/download/{item}/{item}_djvu.txt'
    if (not any(t['url']==ocr and t['sha256']==previous for t in trace)
            or any(t['sha256']==row['sha256'] or t['url']==row['url'] for t in trace)):
        raise ValueError('Unrelated edition or repeated page')
    trace.append(dict(row,previous=previous))


def supplement(registry,folder):
    # Several notes can point to different passages in the same OCR file.
    notes={(n['id'],n['observation']):n for group in registry.values()
           for q in group for n in q['notes'] if n['report'].startswith('R1AL_')}
    for name,prefix in [('queens','QN'),('manhattan','MN')]:
        payload=(folder/name/'upgrades.csv').read_bytes()
        if sha256(payload).hexdigest()!=REVIEWED[name]:
            raise ValueError('Page mapping needs independent review')
        with io.StringIO(payload.decode('utf-8'),newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!='id observation previous url locator sha256'.split():
                raise ValueError('Page fields')
            for row in reader:
                key=row.pop('id'),row.pop('observation')
                if None in row or key not in notes or not key[0].startswith(prefix+'/'):
                    raise ValueError('Unbound page')
                add_page(notes[key]['trace'],row)


def assemble(site,areas,previous,cache,output):
    if output.exists() or output.resolve().is_relative_to(ROOT):
        raise ValueError('Choose a new private output')
    proof=json.loads((areas/'report.json').read_bytes())
    index=(site/'index.html').read_text()
    if (proof['index']!=sha(site/'index.html') or proof['errors'] or
            sha(previous)!=json.loads((OLD/'verification.json').read_bytes())['pages']):
        raise ValueError('Unverified viewer or earlier book')
    old=json.JSONDecoder().raw_decode(previous.read_text().split('const {areas,images}=',1)[1])[0]
    common=locations(OLD/g/'trace.csv' for g in GROUPS)
    new=locations(DATA/g/'trace.csv' for g in GROUPS)
    if not common.keys().isdisjoint(new):
        raise ValueError('Repeated reading')
    images=dict(old['images'])
    doc={}
    registry={}
    for area,name in AREAS.items():
        path=site/'review/archive'/(area+'.json')
        catalog=json.loads(path.read_bytes())
        if catalog['public'] is not False or catalog['area']!=area or sha(path) not in index:
            raise ValueError('Unverified catalog')
        capture=area+'-1924-1924.jpg'
        shot=jpg((areas/capture).read_bytes(),proof['items'][capture]['sha256'])
        if shot!=old['areas'][area]['shot']:
            raise ValueError('Revisit the area comparison')
        items=[]
        registry[area]=[]
        for q in catalog['rows']:
            for n in q['notes']:
                if not n['report'].startswith(('R1AM_','R1AL_')):
                    continue
                key=q['id'],n['observation']
                traces=(new if n['report'].startswith('R1AM_') else common).pop(key)
                registry[area].append({'notes':[dict(n,trace=traces)]})
                if n['status']!='open' or n['id']!=q['id']:
                    raise ValueError(q['id'])
                for t in n['trace']:
                    h=t['sha256']
                    if h in images:continue
                    if not PAGE.fullmatch(t['url']):
                        if t['url'].endswith('.jpg'):
                            raise ValueError('Unexpected image route')
                        continue
                    group={'BX':'pilots','BK':'pilots','MN':'manhattan','QN':'queens'}[key[0][:2]]
                    images[h]=jpg((cache/('am-'+group)/(h+'.jpg')).read_bytes(),h)
                items.append(dict(n,period=q['period'],category=catalog['scopes'][n['scope']]))
        doc[area]=dict(name=name,shot=shot,notes=items)
    supplement(registry,DATA)
    if common or new:
        raise ValueError('Missing records')
    for area,part in doc.items():
        for n,expected in zip(part['notes'],registry[area],strict=True):
            if n['trace']!=expected['notes'][0]['trace']:
                raise ValueError('Modified catalog locator')
    count=sum(len(d['notes']) for d in doc.values())
    citations=sum(len(n['trace']) for d in doc.values() for n in d['notes'])
    template=(ROOT/'viewer/pages.template.html').read_text()
    template=template.replace('37 open readings',f'{count} open readings').replace(
        'R1AL_PILOTS, R1AL_MANHATTAN and R1AL_QUEENS','the R1AL and R1AM pilot, Manhattan and Queens reports')
    payload=json.dumps(dict(areas=doc,images=images),separators=(',',':')).replace('<','\\u003c')
    output.write_text(template.replace('/*RECORDS*/',payload))
    print(count,'readings',citations,'citations',len(images),'scans',sha(output))


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

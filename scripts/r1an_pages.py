"""Extend the pinned private reader with reviewed control pages and offline integrity checks."""
import json
from pathlib import Path
import sys
from r1al_pages import AREAS,jpg
from r1am_readings import DATA as PREVIOUS, PAGE, ROOT, GROUPS, sha, locations

DATA=PREVIOUS.parent/'fortieth'
SOURCE={'BX':'pilots','BK':'pilots','MN':'manhattan','QN':'queens'}


def template():
    original=(ROOT/'viewer/pages.template.html').read_text()
    # The earlier reader is a reproducible control. Replace its rendering hooks only.
    start=original.index(' sheet.hidden=!images')
    end=original.index('\n}\nfunction show(i)',start)
    text=original[:start]+' showScan(item);'+original[end:]
    line=next(x for x in text.splitlines() if x.startswith(' $("map").src=current.shot;'))
    hooks=[(line,' showMap(current);'),('images[t.sha256]?','isPlate(t)?'),
           ('!images[item.sha256]','!isPlate(item)'),
           ('let current;', (ROOT/'viewer/verified-scans.js').read_text()+'\nlet current;'),
           ('R1AL_PILOTS, R1AL_MANHATTAN and R1AL_QUEENS','the R1AL, R1AM and R1AN pilot, Manhattan and Queens reports')]
    for old,new in hooks:
        if text.count(old)!=1:
            raise ValueError('Reader template changed')
        text=text.replace(old,new)
    return text


def assemble(site,areas,previous,cache,output):
    if output.exists() or output.resolve().is_relative_to(ROOT):
        raise ValueError('Use a fresh private path')
    proof=json.loads((areas/'report.json').read_bytes())
    index=(site/'index.html').read_text()
    if (proof['index']!=sha(site/'index.html') or proof['errors'] or
            sha(previous)!=json.loads((PREVIOUS/'verification.json').read_bytes())['pages']):
        raise ValueError('Unverified app or prior reader')
    old=json.JSONDecoder().raw_decode(previous.read_text().split('const {areas,images}=',1)[1])[0]
    pages=locations(DATA/g/'trace.csv' for g in GROUPS)
    images=dict(old['images'])
    doc={}
    for area,name in AREAS.items():
        path=site/'review/archive'/(area+'.json')
        catalog=json.loads(path.read_bytes())
        if catalog['public'] is not False or catalog['area']!=area or sha(path) not in index:
            raise ValueError('Unverified catalog')
        filename=area+'-1924-1924.jpg'
        key=proof['items'][filename]['sha256']
        shot=jpg((areas/filename).read_bytes(),key)
        if shot!=old['areas'][area]['shot']:
            raise ValueError('Revisit mapped area')
        prior=[]
        items=[]
        for q in catalog['rows']:
            for n in q['notes']:
                if not n['report'].startswith(('R1AN_','R1AM_','R1AL_')):
                    continue
                if n['id']!=q['id'] or n['status']!='open':
                    raise ValueError(q['id'])
                item=dict(n,period=q['period'],category=catalog['scopes'][n['scope']])
                if n['report'].startswith('R1AN_'):
                    traces=pages.pop((q['id'],n['observation']))
                    if n['trace']!=traces:
                        raise ValueError('Modified control')
                    for t in traces:
                        if not PAGE.fullmatch(t['url']):
                            raise ValueError('Expected reviewed public page')
                        h=t['sha256']
                        file=cache/('an-'+SOURCE[q['id'][:2]])/(h+'.jpg')
                        images[h]=jpg(file.read_bytes(),h)
                else:
                    prior.append(item)
                items.append(item)
        if prior!=old['areas'][area]['notes']:
            raise ValueError('Previous readings changed')
        doc[area]=dict(name=name,shot=shot,mapDigest=key,notes=items)
    if pages:
        raise ValueError('Omitted control')
    count=sum(len(d['notes']) for d in doc.values())
    citations=sum(len(n['trace']) for d in doc.values() for n in d['notes'])
    payload=json.dumps(dict(areas=doc,images=images),separators=(',',':')).replace('<','\\u003c')
    output.write_text(template().replace('37 open readings',f'{count} open readings').replace('/*RECORDS*/',payload))
    print(count,'readings',citations,'citations',len(images),'scans',sha(output))


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

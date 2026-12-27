"""Private supplemental reader. Resolve each observation and each of five views back to receipts."""
from r1an_pages import (AREAS,jpg,GROUPS,locations,sha,template,ROOT,SOURCE,PAGE,Path,json,sys)
DATA=ROOT/'research/r1/fortyfirst'
PAIRS=[(1924,1924),(1924,2026),(1951,2026),(1996,2026),(2024,2026)]


def layout():
    html=template()
    start=html.index('<small>Viewer capture')
    end=html.index('<button id="open"',start)
    options=''.join(f'<option value="{i}">Imagery {y} · Records {r}</option>' for i,(y,r) in enumerate(PAIRS))
    html=html[:start]+f'<label for="epoch">App view</label><select id="epoch">{options}</select>\n'+html[end:]
    updates=[
        ('The 1924 views use','The comparison views use'),
        (' showScan(item);',' preview(item);'),
        ('Reading the records','Read the early sources'),
        ('the R1AL, R1AM and R1AN pilot, Manhattan and Queens reports','the R1AO pilot, Manhattan and Queens reports'),
        ('<p>The 1924 map','<p id="context" role="status">The 1924 map'),
        ('let current;', (ROOT/'viewer/period-views.js').read_text()+'\nlet current;'),
        (' showMap(current);',' view.selectedIndex=0;displayEpoch();'),
        ('async function showMap(area){','let mapGeneration=0;\nasync function showMap(area){\n const sequence=++mapGeneration;'),
        ('if(current!==area)return;', 'if(sequence!==mapGeneration)return;'),
        ('"1924 viewer state for "+area.name','area.image+" imagery and "+area.year+" records for "+area.name'),
        ('Checking the 1924 view','Checking the view'),
        ('1924 view unavailable','Map unavailable')]
    for old,new in updates:
        if old not in html:
            raise ValueError(old)
        html=html.replace(old,new)
    return html


def assemble(site,areas,cache,output,*,extra=None):
    if output.exists() or output.resolve().is_relative_to(ROOT):
        raise ValueError('Use an empty private path')
    proof=json.loads((areas/'report.json').read_bytes())
    index=(site/'index.html').read_text()
    if proof['index']!=sha(site/'index.html') or proof['errors']:
        raise ValueError('Unverified app')
    dirs=[DATA,DATA.parent/'fortysecond'] if extra else [DATA]
    pages=locations(folder/g/'trace.csv' for folder in dirs for g in GROUPS)
    images={}
    doc={}
    for area,name in AREAS.items():
        path=site/'review/archive'/(area+'.json')
        catalog=json.loads(path.read_bytes())
        if catalog['public'] is not False or catalog['area']!=area or sha(path) not in index:
            raise ValueError('Unverified catalog')
        views=[]
        for image,year in PAIRS:
            file=f'{area}-{image}-{year}.jpg'
            key=proof['items'][file]['sha256']
            views.append(dict(name=name,image=image,year=year,mapDigest=key,shot=jpg((areas/file).read_bytes(),key)))
        items=[]
        for q in catalog['rows']:
            for n in q['notes']:
                if not n['report'].startswith(('R1AO_','R1AP_') if extra else 'R1AO_'):
                    continue
                if n['id']!=q['id'] or n['status']!='open':
                    raise ValueError(q['id'])
                traces=pages.pop((q['id'],n['observation']))
                if not traces or n['trace']!=traces:
                    raise ValueError('Modified source')
                for t in traces:
                    if not PAGE.fullmatch(t['url']):
                        raise ValueError('Expected reviewed public page')
                    h=t['sha256']
                    prefix='ap-' if n['report'].startswith('R1AP_') else 'ao-'
                    file=cache/(prefix+SOURCE[q['id'][:2]])/(h+'.jpg')
                    images[h]=jpg(file.read_bytes(),h)
                items.append(dict(n,period=q['period'],category=catalog['scopes'][n['scope']]))
        if not items:
            raise ValueError(area)
        doc[area]=dict(name=name,views=views,notes=items)
    if pages:
        raise ValueError('Omitted trace')
    count=sum(len(d['notes']) for d in doc.values())
    citations=sum(len(n['trace']) for d in doc.values() for n in d['notes'])
    payload=json.dumps(dict(areas=doc,images=images),separators=(',',':')).replace('<','\\u003c')
    output.write_text((extra or layout)().replace('37 open readings',f'{count} open readings').replace('/*RECORDS*/',payload))
    print(count,'readings',citations,'citations',len(images),'scans',sha(output))


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

"""Assemble local four-area catalogs from pinned records, observations and scans."""
import csv
import json
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urlsplit

from PIL import Image

from r1af_field import register,sha,ROOT
from r1ag_field import attach,traces
from r1u_coverage import build

DATA=ROOT/'research/r1/thirtyfourth'
GROUPS=('manhattan','queens','pilots')


def locations(paths):
    out={}
    for path in paths:
        with path.open(newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=['id','observation','url','locator','sha256']:
                raise ValueError('Source fields '+str(path))
            for line in reader:
                key=line.pop('id'),line.pop('observation')
                url=urlsplit(line['url'])
                remote=url.scheme=='https' and url.netloc and not url.username and not url.password
                local=(not url.scheme and not url.netloc and url.path.startswith(('docs/program/','research/r1/'))
                       and '..' not in Path(url.path).parts and (ROOT/url.path).is_file())
                if (not (remote or local) or not line['locator'].strip() or
                        not re.fullmatch('[0-9a-f]{64}',line['sha256'])):
                    raise ValueError((path,key))
                entries=out.setdefault(key,[])
                if line in entries:
                    raise ValueError('Duplicate citation')
                entries.append(line)
    return out


def link(registry,links,legacy,report='R1AH_'):
    pending=links.copy()
    old=legacy.copy()
    for group in registry.values():
        for row in group:
            for note in row['notes']:
                key=row['id'],note['observation']
                if note['report'].startswith(report):
                    note['trace']=pending.pop(key)
                elif key in old:
                    note.setdefault('trace',[]).extend(old.pop(key))
    if pending or old:
        raise ValueError(('Unmatched observation',list(pending),list(old)))
    return registry


SCOPES={'site':'Site evidence','district':'District context','proposal':'Proposal',
        'rejected':'Rejected match','unresolved':'Unresolved'}


def classify(registry,folder,*other):
    pending={}
    for folder in (folder,*other):
        for area,prefixes in [('manhattan',{'MN'}),('queens',{'QN'}),('pilots',{'BK','BX'})]:
            with (folder/area/'scope.csv').open(newline='') as f:
                reader=csv.DictReader(f)
                if reader.fieldnames!=['id','observation','scope','reason']:
                    raise ValueError('Scope fields')
                for r in reader:
                    key=r['id'],r['observation']
                    if (None in r or key in pending or r['scope'] not in SCOPES or
                            not (r['reason'] or '').strip() or (r['id'] or '').split('/')[0] not in prefixes):
                        raise ValueError(('Invalid classification',key))
                    pending[key]=r
    for rows in registry.values():
        for row in rows:
            for n in row['notes']:
                key=row['id'],n['observation']
                if key not in pending:
                    raise ValueError(('Unclassified or ambiguous',key))
                r=pending.pop(key)
                n.update(scope=r['scope'],reason=r['reason'])
    if pending:
        raise ValueError(('Unmatched classification',list(pending)))



def correct(registry,changes):
    for item in changes:
        row,=[q for rows in registry.values() for q in rows if q['id']==item['id']]
        old,=[n for n in row['notes'] if n['observation']==item['earlier']]
        revised,=[n for n in row['notes'] if n['observation']==item['replacement']]
        if old is revised or 'correction' in old or not revised.get('trace'):
            raise ValueError('Missing source or duplicate correction')
        old.update(correction=revised['observation'],correction_report=revised['report'],
                   reason='The pedestrian observations and later shopper survey are separate records.')


def regional_reading(folder):
    context=json.loads((folder/'regional.json').read_bytes())
    captured=json.loads((folder/'regional-search.json').read_bytes())['pages']
    if context['level']!='regional' or context['spatial'] is not False or not context['limit'].strip():
        raise ValueError('Regional context cannot assign a location')
    sources=context['sources']
    if len(sources)!=3 or len({s['url'] for s in sources})!=len(sources):
        raise ValueError('Missing or repeated context source')
    for source in sources:
        if (not all(source[k].strip() for k in ('note','publisher','locator'))
            or not re.fullmatch('[a-f0-9]{64}',source['sha256'])
            or {k:source[k] for k in ('url','sha256')} not in captured.values()):
            raise ValueError('Unverified regional citation')
    return context


def generate(qa,work,draft=False,orbit=False,arch=None,scope=False,eagle=None,relief=False,rand=None,early=False,readings=False,controls=False,periods=False,followups=False):
    periods=periods or followups
    controls=controls or periods
    readings=readings or controls
    early=early or readings
    relief=relief or early
    scope=scope or relief
    orbit=orbit or scope
    if work.resolve().is_relative_to(ROOT):
        raise ValueError('Use a private directory outside the checkout')
    out=work/'catalog'
    out.mkdir(parents=True,exist_ok=False)
    build(work/'registry',snow=True,light=not draft,orbit=orbit,scope=scope,relief=relief,early=early,readings=readings,controls=controls,periods=periods,followups=followups)
    registry=register(work/'registry','R1AP' if followups else 'R1AO' if periods else 'R1AN' if controls else 'R1AM' if readings else 'R1AL' if early else 'R1AK' if relief else 'R1AJ' if scope else 'R1AI' if orbit else 'R1AG' if draft else 'R1AH')
    attach(registry,traces((DATA.parent/'thirtythird').glob('*/trace.csv')))
    if not draft:
        link(registry,locations(DATA/g/'trace.csv' for g in GROUPS),
             locations([DATA/'supplement.csv',*(DATA/g/'legacy.csv' for g in GROUPS)]))
    if orbit:
        current=DATA.parent/'thirtyfifth'
        link(registry,locations(current/g/'trace.csv' for g in GROUPS),
             locations(current/g/'legacy.csv' for g in GROUPS),'R1AI_')
    cards=json.loads((DATA/'cards.json').read_bytes())
    if orbit:
        reservoir=next(c for c in cards['eastern_pkwy'] if c['key']=='w294')
        reservoir['text']='Find the gate house inside Mount Prospect Reservoir near Flatbush and Underhill. The plan labels the line along Underhill “Connecting pipe.”'
        reservoir['limit']='The line does not establish a walking route. This gate house cannot identify the later shelters at Grand Army Plaza. The survey date remains open.'
        cards['eastern_pkwy'].append(json.loads((current/'arch.json').read_bytes()))
        for group in registry.values():
            for q in group:
                for note in q['notes']:
                    if not note['report'].startswith('R1AI_'):
                        continue
                    tag,era,_=q['id'].split('/')
                    if (tag=='BX' or (tag=='QN' and era in ('E04','E05')) or
                            (tag=='BK' and q['id']=='BK/E06/T11') or
                            (tag=='MN' and era in ('E02','E03'))):
                        note['context']=True
    if scope:
        new=DATA.parent/'thirtysixth'
        link(registry,locations(new/g/'trace.csv' for g in GROUPS),
             locations(new/g/'legacy.csv' for g in GROUPS),'R1AJ_')
        if not relief:
            classify(registry,new)
        cards['eastern_pkwy'].append(json.loads((new/'eagle.json').read_bytes()))
    if relief:
        latest=DATA.parent/'thirtyseventh'
        link(registry,locations(latest/g/'trace.csv' for g in GROUPS),
             locations(latest/g/'legacy.csv' for g in GROUPS),'R1AK_')
        if early:
            current=DATA.parent/'thirtyeighth'
            link(registry,locations(current/g/'trace.csv' for g in GROUPS),
                 locations(current/g/'legacy.csv' for g in GROUPS),'R1AL_')
            if readings:
                from r1am_readings import supplement
                extra=DATA.parent/'thirtyninth'
                link(registry,locations(extra/g/'trace.csv' for g in GROUPS),{},'R1AM_')
                supplement(registry,extra)
                if controls:
                    check=DATA.parent/'fortieth'
                    link(registry,locations(check/g/'trace.csv' for g in GROUPS),{},'R1AN_')
                    if periods:
                        period=DATA.parent/'fortyfirst'
                        link(registry,locations(period/g/'trace.csv' for g in GROUPS),{},'R1AO_')
                        more=[]
                        if followups:
                            later=DATA.parent/'fortysecond'
                            link(registry,locations(later/g/'trace.csv' for g in GROUPS),{},'R1AP_')
                            more.append(later)
                        classify(registry,new,latest,current,extra,check,period,*more)
                    else:
                        classify(registry,new,latest,current,extra,check)
                else:
                    classify(registry,new,latest,current,extra)
            else:
                classify(registry,new,latest,current)
        else:
            classify(registry,new,latest)
        correct(registry,json.loads((latest/'corrections.json').read_bytes()))
        cards['eastern_pkwy'].append(json.loads((latest/'rand.json').read_bytes()))
    assert set(cards)==set(registry)
    for area,rows in registry.items():
        notes=[n for q in rows for n in q['notes']]
        for card in cards[area]:
            key=card.pop('key')
            if Path(key).name!=key:
                raise ValueError('Invalid key')
            path=qa/key if key in ('comparison.jpg','Street.png') else qa/'references'/key
            if key=='arch1894.jpg' and arch is not None:
                path=arch
            if key=='eagle1893.jpg' and eagle is not None:
                path=eagle
            if key=='rand1895.jpg' and rand is not None:
                path=rand
            if not path.exists():
                # Recreate the catalogs directly from a delivered private viewer.
                ext='.png' if key.endswith('.png') else '.jpg'
                path=qa/'review/archive'/(card['sha256']+ext)
            if sha(path)!=card['sha256']:
                raise ValueError('Incorrect scan '+key)
            with Image.open(path) as image:
                native,x,y,w,h=card['box']
                width,height=image.size[::-1] if key in ('arch1894.jpg','rand1895.jpg') else image.size
                if width!=native or x+w>native or y+h>height or min(w,h)<=0 or min(x,y)<0:
                    raise ValueError('Invalid crop')
                ext={'PNG':'.png','JPEG':'.jpg'}[image.format]
                image.verify()
            file=card['sha256']+ext
            shutil.copyfile(path,out/file)
            card.update(key=key,path='review/archive/'+file)
            card.setdefault('witnesses',[card['sha256']])
            count=sum(any(t['sha256'] in card['witnesses'] for t in n.get('trace',[])) for n in notes)
            if not count and not draft:
                raise ValueError('Missing page trace for '+key)
            print(area,key,count)
        data=dict(area=area,public=False,rows=rows,cards=cards[area])
        if early:
            data['regional']=regional_reading(current)
        if relief and area=='eastern_pkwy':
            from r1ak_pier import package
            data['pier']=package(qa/'review/studies/bldg_bk_gap_arch_1892-1892.glb',out)
        if scope:
            data['scopes']=SCOPES
        (out/(area+'.json')).write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n')


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("qa",type=Path)
    cli.add_argument("work",type=Path)
    versions=cli.add_mutually_exclusive_group()
    versions.add_argument("--draft",action="store_true")
    versions.add_argument("--orbit",action="store_true")
    versions.add_argument("--early",action="store_true")
    versions.add_argument("--followups",action="store_true")
    versions.add_argument("--periods",action="store_true")
    versions.add_argument("--controls",action="store_true")
    versions.add_argument("--readings",action="store_true")
    versions.add_argument("--relief",action="store_true")
    cli.add_argument("--rand",type=Path)
    versions.add_argument("--scope",action="store_true")
    cli.add_argument("--eagle",type=Path)
    cli.add_argument("--arch",type=Path,help="Additional original Arch plate, otherwise use the viewer's pinned scan")
    generate(**vars(cli.parse_args()))

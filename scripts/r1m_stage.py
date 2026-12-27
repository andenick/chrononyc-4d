"""Stage the private plan/elevation test, without altering source geometry."""
import argparse
import base64
import json
from pathlib import Path
from hashlib import sha256
import math
from PIL import Image
from r1h_light import ROOT, require
from r1m_roof import build

HERE=ROOT/'research/r1/thirteenth'


def read(name):
    return json.loads((HERE/(name+'.json')).read_bytes())


DESIGN=read('survey/design')
QUADS={'4008898':'SE · 33-02 31 Avenue','4009053':'NE · 33-01 31 Avenue','4008438':'SW · 31-04 33 Street',
       '4430932':'NW · 32-17 31 Avenue','4430931':'NW lot · 30-94 33 Street','4008581':'NW neighbor · check gap'}
OTHERS={'1078690':'Lower roof · 17.53 m','1078701':'Tower · 60.71 m','3347227':'Memorial Arch','3029665':'Central Library',**QUADS}


def plates(slug):
    folder={'charlotte_st':'bronx','union_square':'atlas'}.get(slug)
    return [{**p,'path':f'review/{slug}/'+p['id']} for p in read(folder+'/plates')] if folder else []


def verify_group(slug,doc):
    g=doc['sections']
    spec=DESIGN['areas'][slug]['targets']
    require(not g['public'] and not g['accepted'] and not g['doors'] and not g['vacancies'],'Unsupported claim')
    seen={t['bin']:t for t in g['cases']}
    require(len(seen)==len(g['cases']) and seen.keys()>=spec.keys(),'Missing identity')
    actual={r['id']:r for r in doc['records']}
    for b,t in spec.items():
        require(t['uid'] in actual,'Missing model identity')
        row=actual[t['uid']]

        require(row['bin']==b and seen[b]['uid']==t['uid'],'Wrong target')
        study=read('survey/pitch-out').get(b)
        require(seen[b].get('pitch')==(build(row,study) if study else None),'Unexpected roof')
        for s in seen[b]['flights'].values():
            for key,n in [('roof','nDisplay'),('ground','nPlaza')]:
                require(len(base64.b64decode(s.get(key,''),validate=True))==6*s.get(n,0),'Packet length')
    if slug=='charlotte_st':
        require([{k:v for k,v in c.items() if k not in ['flights','pitch']} for c in g['cases']]==read('bronx/targets') and g['plates']==plates(slug),'Block coverage')
        for r in g['cases']:
            require((r['uid'] in actual)==(r['bin'] not in ['2010523','2010525','2128619']),'Missing case state')
    if slug=='union_square':
        roofs=[(r.get('bin'),r.get('height')) for r in doc['records'] if r.get('bbl')=='1008440017']
        require(sorted(roofs)==[('1078690',17.53),('1078701',60.71)],'Collapsed roofs')
    if slug=='astoria_33_31':
        axes={'9130':'31 AVE','9131':'31 AVE','190748':'33 ST','24511':'33 ST'}
        require(len(g['segments'])==4 and {s['id']:s['name'] for s in g['segments']}==axes,'Wrong intersection')
        for edge in g['segments']:
            require([0,0] in (edge['line'][0],edge['line'][-1]),'Broken segment')
    if slug=='eastern_pkwy':
        for mode,bases in g['piers'].items():
            control=read('brooklyn/ends') if mode=='ends' else read('brooklyn/bases')[mode]
            require(len(bases)==len(control)==2,'Pier pair')
            for base,ref in zip(bases,control):
                require(base['id']==ref['id'] and len(base['parts'])==len(ref['parts']),'Pier identity')
                for pt,anchor in zip(base['parts'][0][0],ref['parts'][0][0],strict=True):
                    require(math.dist(pt,anchor)<=3,'Displacement exceeds 3 m')
            require(bases==control,'Pier source drift')
    for k in ['segments','returns','contacts']:
        expect=[s for s in read('atlas/plan')[k] if (slug=='astoria_33_31' if k=='segments' else s['bin'] in spec)]
        require(g[k]==expect,'Overlay inventory')


def verify_cloud(groups):
    stats=read('survey/readings')
    raw={}
    for group in groups:
        for case in group['cases']:
            if 'flights' not in case:
                continue
            b=case['bin']
            raw[b]={}
            for layer,sample in case['flights'].items():
                fields=stats['targets'][b][layer]
                require(all(sample[k]==v for k,v in fields.items()),'Point statistics')
                raw[b][layer]={k:v for k,v in sample.items() if k not in fields}
    require(sha256(json.dumps(raw,separators=(',',':'),sort_keys=True).encode()).hexdigest()==stats['sha256'],'Point drift')


def stage(source,site,cloud,cache):
    require(not site.resolve().is_relative_to(ROOT) and source.resolve()!=site.resolve(),'Private build only')
    payload=json.loads(cloud.read_bytes())
    readings=read('survey/readings')
    require(readings['sha256']==sha256(cloud.read_bytes()).hexdigest(),'Altered point set')
    plan=read('atlas/plan')
    groups=[]
    pending=[]
    for slug,area in DESIGN['areas'].items():
        rel=Path('review')/slug/'scene.json'
        raw=(source/rel).read_bytes()
        path=site/rel
        require(sha256(raw).hexdigest()==area['sha256'] and json.loads(path.read_bytes())==json.loads(raw),'Unexpected source')
        doc=json.loads(raw)
        targets=area['targets']
        bx=slug=='charlotte_st'
        qn=slug=='astoria_33_31'
        cases=read('bronx/targets') if bx else [dict(bin=b,label=OTHERS[b],uid=t['uid']) for b,t in targets.items()]
        for t in cases:
            if slug=='union_square':
                t['box']=plates(slug)[0]['box']
            b=t['bin']
            if b in read('survey/pitch-out'):
                (r,)=[v for v in doc['records'] if v['id']==t['uid']]
                t['pitch']=build(r,read('survey/pitch-out')[b])
            if b in targets:
                t['flights']={layer:{**v,**payload[b][layer]} for layer,v in readings['targets'][b].items()}
        piers={**read('brooklyn/bases'),'ends':read('brooklyn/ends')} if slug=='eastern_pkwy' else {}
        group=doc['sections']=dict(public=False,accepted=False,doors=[],vacancies=[],cases=cases,plates=plates(slug),
                          piers=piers,segments=plan['segments'] if qn else [],
                          contacts=[v for v in plan['contacts'] if v['bin'] in targets],
                          returns=[v for v in plan['returns'] if v['bin'] in targets])
        verify_group(slug,doc)
        groups.append(group)
        for item in group['plates']:
            p=cache/item['id']
            require(p.parent.resolve()==cache.resolve() and not p.is_symlink(),'Linked image')
            jpg=p.read_bytes()
            require(sha256(jpg).hexdigest()==item['sha256'] and 'U.S. public domain' in item['rights'],'Image pin')
            with Image.open(p) as im:
                for case in cases:
                    if case['bin'] in item['bins']:
                        x,y,w,h=case['box']
                        require(im.format=='JPEG' and 0<=x<w<=im.width and 0<=y<h<=im.height,'Plate crop')
            pending.append((site/item['path'],jpg))
        pending.append((path,json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()))
        print(slug,len(cases),len(pending[-1][1]))
    verify_cloud(groups)
    for path,raw in pending:
        require(not path.is_symlink() and path.resolve().is_relative_to(site.resolve()),'Path escape')
        if path.suffix=='.jpg':
            require(not path.exists() or path.read_bytes()==raw,'Changed plate')
    for path,raw in pending:
        path.write_bytes(raw)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ['source','site','cloud','cache']:
        cli.add_argument(k,type=Path)
    stage(**vars(cli.parse_args()))

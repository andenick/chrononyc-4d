"""Reconcile a private four-area comparison pack with its full audited source."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from r1_candidate_audit import audit
from r1_pilots_bounds import arrays, require

MIB=1024**2
PHASES={'3347227':{1892:23.6,1898:29.6,1900:29.6,1901:29.6},'3029665':{1941:29.3}}


def inventory(root):
    files={}
    for path in root.rglob('*'):
        require(not path.is_symlink(),'Link in pack')
        if not path.is_file():
            continue
        size=path.stat().st_size
        require(0<size<=10_000_000,'Unexpected file size')
        files[path.relative_to(root).as_posix()]={'bytes':size,'sha256':sha256(path.read_bytes()).hexdigest()}
    return files


def check_phase(path,bin_id,year):
    low,high=float('inf'),-float('inf')
    for vertices,_,colors in arrays(path.read_bytes()):
        if bin_id=='3347227':
            require((colors[:,3]==0).all(),'Arch windows')
        low=min(low,float(vertices[:,1].min()))
        high=max(high,float(vertices[:,1].max()))
    span=high-low
    require(abs(span-PHASES[bin_id][year])<.001,'Study height')
    return round(span,3)


def reconcile(full, root, baseline):
    files=inventory(root)
    match=re.search(r'^const revisions=(\{[^\n]+\});$',(root/'index.html').read_text(),re.M)
    require(match,'No embedded manifest')
    pins=json.loads(match[1])
    require(set(pins)==set(baseline['layers']) and len(pins)==5,'Area inventory')
    seen={'index.html'}
    art_count=0
    stats={}
    spans={}
    def size(paths):
        return sum(files[p]['bytes'] for p in paths)
    date_areas=[]
    sections=[]
    for slug,pin in pins.items():
        scene=f'review/{slug}/scene.json'
        require(files[scene]['sha256']==pin,'Scene pin')
        doc=json.loads((root/scene).read_bytes())
        require(doc==json.loads((full/scene).read_bytes()) and doc['public'] is False,'Different data')
        subset={'index.html',scene}
        def verify(path,sha):
            require(files[path]['sha256']==sha==baseline['files'][path],'Payload mismatch')
            subset.add(path)
        for layer in doc['images'].values():
            verify(layer['path'],layer['sha256'])
        if 'dates' in doc:
            from r1n_stage import verify_dates
            date_areas.append(slug)
            for frame in verify_dates(slug,doc):
                verify(frame['path'],frame['sha256'])
                art_count+=1
        if 'sections' in doc:
            from r1m_stage import verify_group, verify_cloud, plates
            verify_group(slug,doc)
            sections.append(doc['sections'])
            require(doc['sections']['plates']==plates(slug),'Plate inventory')
            for item in plates(slug):
                verify(item['path'],item['sha256'])
                art_count+=1
        if 'street' in doc:
            from r1l_street import library, studies, DESIGN
            items=[item for group in library().values() for item in group]
            cases=doc['street']['cases']
            require([c['bin'] for c in cases]==list(DESIGN['targets'][slug]),'Street targets')
            for case in cases:
                require({k:case[k] for k in ('variant','split') if k in case}==studies(case['bin']),'Unexpected revision')
                if 'variant' in case:
                    v=case['variant']
                    verify(v['path'],v['sha256'])
                    require(check_phase(root/v['path'],'3347227',1901)==29.6,'Study variation')
                    art_count+=1
                expected=[{**i,'path':f"review/{slug}/street-{i['sha256'][:16]}.jpg"}
                          for i in items if i['bin']==case['bin']]
                require(case['plates']==expected,'Street image inventory')
                for plate in expected:
                    verify(plate['path'],plate['sha256'])
                    art_count+=1
        if 'bankPhoto' in doc:
            from r1o_stage import PLATE
            require(slug=='union_square' and doc['bankPhoto']==PLATE,'Bank plate')
            verify(PLATE['path'],PLATE['sha256'])
            art_count+=1
        if 'illustrations' in doc:
            from r1j_stage import PLATES
            require(slug=='union_square' and len(doc['illustrations'])==len(PLATES),'Illustration inventory')
            for item,(accession,sha) in zip(doc['illustrations'],PLATES.items()):
                require(item==dict(id=accession,path=f'review/union_square/{accession}.jpg',sha256=sha),'Unverified plate')
                verify(item['path'],sha)
                art_count+=1
        for r in doc['records']:
            if not r.get('mesh'):
                continue
            verify(r['mesh'],r['mesh_sha256'])
            if 'studies' in r:
                uid=r['bin']
                require(uid in PHASES and uid not in spans,'Unexpected study')
                require([v['year'] for v in r['studies']]==list(PHASES[uid]),'Milestone order')
                spans[uid]={}
                for v in r['studies']:
                    verify(v['path'],v['sha256'])
                    spans[uid][v['year']]=check_phase(root/v['path'],uid,v['year'])
        first=size({'index.html',scene,doc['images']['1924']['path']})
        require(first<=6*MIB and size(subset)<=25*MIB,'Area budget')
        stats[slug]=dict(cold_body_bytes=first,all_files_bytes=size(subset),records=len(doc['records']))
        seen.update(subset)
    require(len(date_areas) in (0,4),'Missing chronology')
    if sections:
        require(len(sections)==4,'Missing study area')
        verify_cloud(sections)
    require(set(files)==seen and len(files)==45+art_count,'Unreferenced or missing content')
    require(spans==PHASES and size(seen)<=45*MIB,'Incomplete studies or aggregate over budget')
    return dict(public=False,historical_approval=False,total_bytes=size(seen),areas=stats,
                study_spans_m=spans,source_sha256=baseline['sha256'],files=files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('full',type=Path)
    cli.add_argument('pack',type=Path)
    cli.add_argument('out',type=Path)
    a=cli.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    baseline=audit(a.full)
    result=reconcile(a.full,a.pack,baseline)
    for name,body in [('full',baseline),('comparison',result)]:
        (a.out/f'{name}.json').write_text(json.dumps(body,indent=2)+'\n')
    print('Full default tree',baseline['default_tree_bytes'],'bytes')
    print({k:v for k,v in result.items() if k!='files'})

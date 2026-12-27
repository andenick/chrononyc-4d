"""Audit the private review tree independently from r2_dist. No approval path."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from r1_pilots_bounds import arrays, measure, require, ZONES
from validate_reconstruction_policy import ZERO_WINDOW_CATEGORIES


def check_minimap_worker(root: Path):
    """The full pilot uses a separate same-origin MapLibre worker."""
    rel=Path('assets/maplibre-gl-worker.mjs')
    source=Path(__file__).resolve().parents[1]/'viewer/public'/rel
    worker=root/rel
    require(worker.is_file() and not worker.is_symlink() and worker.resolve().is_relative_to(root.resolve())
            and worker.read_bytes()==source.read_bytes(), 'Missing or changed minimap worker')


def audit(root: Path):
    def read(path):
        return json.loads((root/path).read_bytes())
    def digest(path):
        return sha256(path.read_bytes()).hexdigest()
    root = root.resolve()
    check_minimap_worker(root)
    proofs = read('review/ranches.json')['proofs']
    report = dict(public=False, historical_approval=False, geometry={}, protected={}, layers={})
    seen = set()
    for slug,zone in ZONES.items():
        rel=Path('tilesets')/zone
        tree = read(rel/'tileset.json')['root']
        parent = np.array(tree['boundingVolume']['box'])
        uids=set()
        stats=dict(leaves=0,bytes=0,primitives=0,triangles=0)
        for child in tree['children']:
            ex = child['extras']
            uid = ex['building_uid']
            require(uid not in uids and ex['policy_version']=='2.0.0',uid)
            uids.add(uid)
            filename = root/rel/child['content']['uri']
            payload = filename.read_bytes()
            overflow,box = measure(child,payload)
            require(overflow.max()==0,uid)
            for axis in range(3):
                k=3+4*axis
                require(abs(parent[axis]-box[axis])+box[k]<=parent[k],uid)
            if uid in proofs:
                require(proofs[uid]['sha256']==digest(filename),uid)
                seen.add(uid)
            locked=ex['structure_category'] in ZERO_WINDOW_CATEGORIES
            for _,faces,colors in arrays(payload):
                stats['primitives']+=1
                stats['triangles']+=len(faces)
                if locked:
                    require(ex['allow_shader_windows'] is False and ex['fenestration_style']==0,uid)
                    require((colors[:,3]==0).all(),uid)
                    report['protected'][uid]=0
            stats['leaves']+=1
            stats['bytes']+=len(payload)
        report['geometry'][slug]=stats
    require(len(report['protected'])==5 and sum(s['leaves'] for s in report['geometry'].values())==279,'Inventory')
    require(seen==set(proofs) and len(seen)==144,'Ranch proofs')
    subjects=[*ZONES,'union_square','astoria_33_31']
    expanded='prior_box' in read('review/eastern_pkwy/scene.json')
    if expanded:
        subjects.append('separate_3029669')
    for slug in subjects:
        doc=read(f'review/{slug}/scene.json')
        require(doc['public'] is False and doc['slug']==slug and
                set(doc['images'])=={'1924','1947','1951','1996','2024'},slug)
        for r in doc['records']:
            require(r.get('source')!='i9wp-a4ja' and (not r.get('mesh') or (root/r['mesh']).is_file()), r['id'])
        for year,layer in doc['images'].items():
            require(digest(root/layer['path'])==layer['sha256'],year)
        report['layers'][slug]=dict(records=len(doc['records']),images=len(doc['images']))
    if expanded:
        require([report['layers'][s]['records'] for s in subjects]==[183,95,313,799,1],'Expanded inventory')
        separate,=read('review/separate_3029669/scene.json')['records']
        require(separate['bin']=='3029669' and separate['kind']=='context'
                and not {'mesh','start','stop','height'}.intersection(separate),'Detached study')
    files=[p for p in root.rglob('*') if p.is_file()]
    inventory={p.relative_to(root).as_posix():digest(p) for p in sorted(files)}
    report['sha256']=sha256(json.dumps(inventory,sort_keys=True).encode()).hexdigest()
    report['total_bytes']=sum(p.stat().st_size for p in files)
    report['default_tree_bytes']=sum(p.stat().st_size for p in files if 'materials_ktx2_2k' not in p.parts)
    report['above_release_budget']=report['default_tree_bytes']>45*1024**2
    report['files']=inventory
    return report


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('report',type=Path)
    args=cli.parse_args()
    data=audit(args.root)
    print({k:v for k,v in data.items() if k!='files'})
    args.report.write_text(json.dumps(data,indent=2)+'\n')

"""Rebuild local path sets and independently restore archives against the source."""
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip,json,re,sys
from trial import HERE,MIB,d,inventory,read,safe,opt,report

def descend(obj):
    if isinstance(obj,list):
        for v in obj:yield from descend(v)
    if isinstance(obj,dict):
        yield obj
        for v in obj.values():yield from descend(v)

def refs(doc):
    return {safe(v[2:]) for r in descend(doc) for k,v in r.items()
            if (k=='url' or k.endswith('_url')) and isinstance(v,str) and v.startswith('./')}

def archive_bytes(root,source):
    raw=(root/'manifest.json').read_bytes()
    data=json.loads(raw)
    assert data['version']==1 and not data['public'] and set(data['files'])==set(source)
    paths={'manifest.json'}
    for k,row in data['files'].items():
        safe(k)
        expected=source[k]
        path='blobs/'+safe(row['blob'])
        coded=(root/path).read_bytes()
        assert d(coded)==row['blob'] and d(expected)==row['sha256']
        assert len(coded)==row['stored'] and len(expected)==row['bytes']
        assert row['coding'] in ['gzip','identity']
        assert (gzip.decompress(coded) if row['coding']=='gzip' else coded)==expected
        paths.add(path)
    assert paths=={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    total=sum((root/k).stat().st_size for k in paths)
    return dict(pin=d(raw),index=len(raw),paths=len(source),blobs=len(paths)-1,raw=sum(map(len,source.values())),
        bodies=sum(r['stored'] for r in data['files'].values()),bytes=total,deficit=total-45*MIB)

def delivery(app,out,*archives):
    result={}
    for label in ['site','pack']:
        source={k:v for k,v in inventory(app/label).items() if not k.startswith(opt)}
        if archives:
            desc=archive_bytes(archives[0 if label=='site' else 1],source)
        else:
            sys.path.insert(0,str(HERE.parents[3]/'scripts'))
            import r1o_delivery
            with TemporaryDirectory(dir=out) as folder:
                target=Path(folder)/label
                pin=r1o_delivery.build(app/label,target)
                desc=archive_bytes(target,source)
                assert desc['pin']==pin
        print(label,desc,flush=True)
        result[label+'_archive']=desc
    return result

def static(app,qa,out,*archives):
    full={k:v for k,v in inventory(app/'site').items() if not k.startswith(opt)}
    pack=inventory(app/'pack')
    costs=read(out/'costs.json')
    assert {k:d(v) for k,v in full.items()}=={k:r['digest'] for k,r in costs.items()}
    bodies={k:min(len(gzip.compress(b,mtime=0)),len(b)) for k,b in pack.items()}
    def summary(keys):
        r=report(costs,keys,True)
        return {k:r[k] for k in ['files','bytes','gzip','best','excess_vs_25MiB']}
    def short(keys):
        return dict(files=len(keys),bytes=sum(len(pack[k]) for k in keys),gzip=sum(bodies[k] for k in keys))
    before=read(out/'delivery.json')
    manifest=read(qa/'comparison.json')
    assert d((qa/'comparison.json').read_bytes())==before['source']['comparison']
    assert {k:d(b) for k,b in pack.items()}=={k:v['sha256'] for k,v in manifest['files'].items()}
    result=dict(public=False,accepted=False,full=before['inventory'],areas={},pilot={})
    entry={'index.html'}|{k for k in full if k.startswith('assets/') and k.encode() in full['index.html']}
    runtime,=[k for k in entry if k.endswith('.js')]
    js=full[runtime]
    assert all(Path(k).name.encode() in js for k in full if k.startswith('assets/') and k not in entry)
    review=entry|{k for k in full if k.startswith(('assets/HistoricalReview-','assets/MapReader-'))}
    assert len(review)>len(entry)
    labs={k for k in full if k.startswith('labs/')}
    assert all(k.encode() in full['index.html'] for k in labs)
    revisions=json.loads(re.search(rb'const revisions=(\{[^\n]+\});',pack['index.html'])[1])
    assert len(revisions)==5
    routes={}
    for area,pin in revisions.items():
        scene=f'review/{area}/scene.json'
        doc=json.loads(full[scene])
        assert not doc['public'] and doc['slug']==area
        assert doc==json.loads(pack[scene]) and d(pack[scene])==pin
        keys={scene}
        for row in descend(doc):
            for field,hash_key in [('mesh','mesh_sha256'),('path','sha256')]:
                if field in row and hash_key in row:
                    k=safe(row[field])
                    assert d(full[k])==d(pack[k])==row[hash_key]
                    keys.add(k)
        paths={'index.html'}|keys
        assert short(paths)['bytes']==manifest['areas'][area]['all_files_bytes']
        core={scene,doc['images']['1924']['path']}
        reader={scene}|{item['path'] for item in doc['images'].values()}
        routes[area]=keys|review
        result['areas'][area]=dict(full=summary(routes[area]),compact=short(paths),
            full_scene_and_1924=summary(core|review),compact_scene_and_1924=short(core|{'index.html'}),
            full_five_rasters=summary(reader|review),compact_five_rasters=short(reader|{'index.html'}))
    combined=set.union(*routes.values())
    assert set(pack)==(combined-review)|{'index.html'}
    result['all_review']=summary(combined)
    result['all_compact']=short(set(pack))
    material='materials_ktx2_1k/materials_manifest.json'
    mats=json.loads(full[material])
    textures=refs(mats)
    result['materials']=dict(manifest=mats['total_bytes'],true=sum(len(full[k]) for k in textures))
    pilot={'data/pilots_manifest.json',material,'data/usw00094728_daily_1869_2026.json.gz',
           'assets/maplibre-gl-worker.mjs','basis/basis_transcoder.wasm','basis/basis_transcoder.js'}|textures|entry
    optional={k for k in full if k.startswith(('assets/basis_','assets/spark.'))}
    assert all(k.encode() in js for k in ('./basis/',material,'data/pilots_manifest.json'))
    all_files=combined|labs|optional
    pilots=[]
    assignment={k:set(v) for k,v in routes.items()}
    for p in json.loads(full['data/pilots_manifest.json'])['pilots']:
        slug=p['pilot_slug']
        keys=refs(p)
        for key in ['terrain_meta_url','maps_manifest_url']:keys|=refs(json.loads(full[p[key][2:]]))
        tileset=p['tileset_url'][2:]
        leaves=json.loads(full[tileset])['root']['children']
        tiles={safe(str(Path(tileset).parent/safe(r['content']['uri']))) for r in leaves}
        assert len(tiles)==len(leaves)==p['mesh_count']
        every=keys|pilot|tiles
        base={k for k in every if not k.startswith('orthos/') and not k.endswith('_z20_patch.ktx2')}
        result['pilot'][slug]=dict(advertised_glb=p['total_glb_bytes'],actual_glb=sum(len(full[k]) for k in tiles),
              leaves=len(tiles),pilot=summary(base),including_fallback=summary(every),all_optional=summary(every|optional),
              pilot_and_review=summary(base|routes[slug]),all_modes=summary(every|optional|routes[slug]))
        assignment[slug].update(every|optional)
        pilots.append(base)
        all_files|=every
    result['both_pilots']=summary(set.union(*pilots))
    result['unassigned']={k:len(full[k]) for k in sorted(set(full)-all_files)}
    result['labs']=summary(labs)
    # Assign each path once. Charge an unassigned diagnostic or a multi-area
    # dependency to shared. Keep the detached record with the Brooklyn review.
    assignment['eastern_pkwy'] |= assignment.pop('separate_3029669')
    groups={k:set() for k in [*assignment,'shared']}
    for key in full:
        owners=[area for area,paths in assignment.items() if key in paths]
        groups[owners[0] if len(owners)==1 else 'shared'].add(key)
    assert sum(map(len,groups.values()))==len(full)
    result['partition']={label:summary(group) for label,group in groups.items()}
    result['with_shared']={label:summary(group|groups['shared']) for label,group in groups.items() if label!='shared'}
    result.update(delivery(app,out,*archives))
    assert result['site_archive']['bodies']==before['full']['gzip']
    assert result['pack_archive']['bodies']==result['all_compact']['gzip']
    (out/'reach.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':static(*map(Path,sys.argv[1:]))

"""Make and verify private chronological comparisons. Keep the underlying record dates."""
from argparse import ArgumentParser
from pathlib import Path
import json
from PIL import Image
from shapely.geometry import box
from r1n_windows import fixed, read, HERE, DESIGN, YEARS, windows, ROOT, digest

SOURCES=read(HERE/'sources.json')
BASE=read(ROOT/'research/r1/thirteenth/survey/compact.json')['files']


def encode(cache):
    folder=cache/'dates'
    folder.mkdir(exist_ok=True)
    report={}
    for bn,t in SOURCES['cases'].items():
        page=Image.new('RGB',(1792,512))
        for i,year in enumerate(YEARS):
            file=cache/'crops'/bn/(str(year)+'.png')
            if digest(file)!=t['frames'][str(year)]['sha256']:raise ValueError('Changed crop')
            with Image.open(file) as crop:page.paste(crop,(i%7*256,i//7*256))
        path=folder/f'dates-{bn}.webp'
        page.save(path,quality=90,method=6)
        report[bn]=dict(sha256=digest(path),bytes=path.stat().st_size)
    (cache/'dates.json').write_text(json.dumps(report,indent=2)+'\n')
    print(sum(v['bytes'] for v in report.values()))


def frame(scene,bn):
    data=SOURCES['cases'][bn]
    info,_=fixed(scene,bn)
    if any(data[k]!=v for k,v in info.items()):raise ValueError('Changed subject')
    left,top=data['origin']
    a,b,c,d=scene['box']
    w,s,e,n=scene['extent']
    to=windows.project(scene['crs'],3857)
    res=windows.aerial.RES
    def local(point):
        u,v=point
        x,y=to(w+(u-a)*(e-w)/(c-a),s+(v-b)*(n-s)/(d-b))
        return [round(x/res+2**25-left,3),round(2**25-y/res-top,3)]
    subject,=[r for r in scene['records'] if r['id']==data['uid']]
    region=box(*windows.geometry(subject).bounds).buffer(103)
    neighbors=[]
    for r in scene['records']:
        if r.get('parts') and region.intersects(windows.geometry(r)):
            shape=[[[local(p) for p in ring] for ring in part] for part in r['parts']]
            if box(0,0,256,256).intersects(windows.geometry(dict(parts=shape))):
                neighbors.append(dict(uid=r['id'],parts=shape))
    masks={year:[[local(p) for p in ring] for ring in m['rings']] for year,m in scene.get('masks',{}).items()}
    if next(r['parts'] for r in neighbors if r['uid']==data['uid'])!=info['outlines']:
        raise ValueError('Changed frame')
    return dict(bin=bn,uid=data['uid'],neighbors=neighbors,masks=masks,
                path=f"review/{scene['slug']}/dates-{bn}.webp",sha256=read(HERE/'dates.json')[bn]['sha256'])


def group(doc):
    slug=doc['slug']
    return dict(public=False,accepted=False,years=YEARS,cases=[frame(doc,bn) for bn in DESIGN['targets'][slug]])


def verify_dates(slug,doc):
    if doc['slug']!=slug or group(doc)!=doc.get('dates'):raise ValueError('Unverified chronology')
    return doc['dates']['cases']


def stage(source,site,cache):
    if site.resolve().is_relative_to(ROOT) or source.resolve()==site.resolve():raise ValueError('Use private outputs')
    for slug in DESIGN['targets']:
        rel=f'review/{slug}/scene.json'
        scene=read(source/rel)
        if digest(source/rel)!=BASE[rel]['sha256'] or scene!=read(site/rel):raise ValueError('Unverified source')
        scene['dates']=group(scene)
        for item in verify_dates(slug,scene):
            file=cache/Path(item['path']).name
            dest=site/item['path']
            if digest(file)!=item['sha256'] or dest.is_symlink() or not dest.resolve().is_relative_to(site.resolve()):
                raise ValueError('Changed image or path')
            dest.write_bytes(file.read_bytes())
        if (site/rel).is_symlink() or not (site/rel).resolve().is_relative_to(site.resolve()):raise ValueError('Invalid site')
        (site/rel).write_text(json.dumps(scene,separators=(',',':'),ensure_ascii=False,allow_nan=False))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('cache',type=Path)
    cli.add_argument('--stage',type=Path,nargs=2,metavar=('SOURCE','SITE'))
    args=cli.parse_args()
    if args.stage:stage(*args.stage,args.cache)
    elif not args.cache.resolve().is_relative_to(ROOT):encode(args.cache)
    else:raise ValueError('Use private cache')

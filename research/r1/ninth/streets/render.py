"""Compare screenshot marks against source WGS84 points, independently of the app projection."""
from argparse import ArgumentParser
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image

from acquire import AREAS, HERE, digest
from extract import frame

ORDINARY = json.loads((HERE/'outputs.json').read_bytes())
PINS = json.loads((HERE/'../view/inputs.json').read_bytes())
SOURCES = json.loads((HERE/'frames.json').read_bytes())


def check(root,build,capture,slug):
    path=capture/slug
    stamp=json.loads((path/'browser.json').read_bytes())
    assert stamp['app']==digest((build/'Sightlines.html').read_bytes()) and not stamp['errors']
    records=json.loads((path/'frames.json').read_bytes())
    forward,_=frame(AREAS[slug])
    def projected(kind):
        name=slug+'-'+kind+'.geojson'
        data=(root/name).read_bytes()
        assert digest(data)==ORDINARY[slug]['hashes'][name]==PINS['areas'][slug]['streets'][name]
        points={}
        for f in json.loads(data)['features']:
            x,y=forward(*f['geometry']['coordinates'])
            points[f['id']]=(450+x*900/220,280-y*900/220)
        return points
    ramps={k:(x,y) for k,(x,y) in projected('ramps').items() if 9<x<891 and 9<y<551}
    spots={k:(x,y) for k,(x,y) in projected('spots').items()
           if abs(x-450)<.485*900 and abs(y-280)<.294*900}
    years={r['year']:r['sha256'] for r in SOURCES[slug]['prior']}
    found,original,maps,checks=[],[],{},{}
    for r in records:
        name,role,year=r['frame'],r['role'],r['year']
        if role not in ('source','map','spot','tap') and not (
          role=='pose' and r['mode'] in ('old','both') and r['id']=='9306'):
            continue
        assert r['slug']==slug and not r['accepted']
        assert digest((path/name).read_bytes())==stamp['files'][name]==r['sha256']
        checks[name]=r['sha256']
        if role=='pose':
            continue
        with Image.open(path/name) as im:
            assert im.size==(900,560)
            img=np.asarray(im.convert('RGB'))
        if role=='source':
            assert r['sha256']==years[year]
            original.append(year)
        if role=='map':
            hits=sum(img[int(y),int(x)].tolist()==[255,207,84] for x,y in ramps.values())
            assert hits == len(ramps)
            maps[year]=hits
        if role in ('spot','tap'):
            x,y=spots[r['spot']]
            sy,sx=np.nonzero(np.all(img==[147,242,255],axis=2))
            assert len(sx)>150
            observed=(float(np.mean(sx)+.5),float(np.mean(sy)+.5))
            delta=math.dist((x,y),observed)
            assert delta<1,(slug,name,delta)
            found.append(dict(id=r['spot'],role=role,offset_px=round(delta,4),
                              centers_px=[round(x,2),round(y,2)],cyan=len(sx)))
    assert sorted(original)==sorted(maps)==sorted(years)
    assert len(found)==len(spots)+1 and {v['id'] for v in found if v['role']=='spot'}==set(spots)
    return dict(app=stamp['app'],source_matches=original,gold_centers=maps,spots=found,
                max_delta_px=max(v['offset_px'] for v in found),captures=checks)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('build',type=Path)
    parser.add_argument('capture',type=Path)
    parser.add_argument('slugs',nargs='*')
    args=parser.parse_args()
    assert digest((args.build/'packet.json').read_bytes())==PINS['payload']
    print(json.dumps({slug:check(args.root,args.build,args.capture,slug)
                      for slug in (args.slugs or AREAS)},indent=2))

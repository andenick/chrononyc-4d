"""Score complete subject projection, keyboard return and diagnostic camera identity."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion
from r1am_subjects import read,pin,camera,PLAN,ZONES,arrays,bounds,measure,mask
from qa_r1an_resize import HELD,SIZES


def validate_passes(group):
    base=group[0]
    if [item['mode'] for item in group]!=['all','coded','isolated','repeat']:
        raise ValueError('Missing pass')
    for item in group:
        if (camera(base)!=camera(item) or item['inventory']!=base['inventory']
            or item['uid']!=base['uid'] or item['panels']!=base['panels']
            or item['css']!=base['css'] or item['uid'] not in item['inventory']['attached']):
            raise ValueError('Unmatched diagnostic camera or inventory')
        if item['mode'] in ('coded','isolated') and not item['hits']:
            raise ValueError('Missing diagnostic target')


def edges(raw,isolated,coded):
    # Image-space measures only. A mesh edge is not a surveyed elevation.
    s=mask(isolated,[255,0,0])
    core=binary_erosion(s,np.ones((3,3),bool))
    yy=np.where(s)[0]
    height=yy.max()-yy.min()+1
    foot=core.copy()
    foot[:int(yy.max()+1-height*.1)]=False
    crest=s.argmax(axis=0)
    x=np.where(s.any(axis=0)&(crest>=3)&(crest<yy.min()+height*.04))[0]
    x=x[s[crest[x]+3,x]]
    y=raw.astype(float)@[.2126,.7152,.0722]
    contrast=np.abs(y[crest[x]+3,x]-y[crest[x]-3,x])
    return dict(lowerInterior=int(foot.sum()),lowerTerrain=int((foot&mask(coded,[0,255,0])).sum()),
                columns=len(x),median=round(float(np.median(contrast)),2) if len(x) else None)


def evaluate(site,folder):
    doc=read(folder/'report.json')
    area=doc['area']
    if not doc['passed'] or doc['errors'] or doc['index']!=pin(site/'index.html'):
        raise ValueError('Build or browser failure')
    final=folder.name.startswith('final-')
    events=doc['events']
    result={}
    checked=set()
    for view in PLAN['views']:
        if view['area']!=area:continue
        uid=view['uid']
        path=site/'tilesets'/ZONES[area]/'meshes'/(uid+'.glb')
        vertices=np.vstack([p for p,_,_ in arrays(path.read_bytes())])
        short=uid.split('_')[-1]
        ordinary=['start','first','narrow','refit','alternate','desktop','held','open','again','back',
                  *(['phone-start'] if final else ['above','above-phone','lower']),'manual','manual-phone','restored']
        widths=dict(narrow=390,refit=390,alternate=320,manual=390 if final else 1034)
        widths.update({'above-phone':390,'manual-phone':320 if final else 390,'phone-start':390})
        dates={'held':HELD[short],'open':HELD[short]+1}
        def get(name):
            key=short+'-'+name
            checked.add(key)
            e=events[key]
            if (e['sha256']!=pin(folder/(key+'.png')) or e['uid']!=uid or not e['ground']
                or e['idle']!='yes' or e['image']!=1996 or e['clock']!='13:00'
                or e['year']!=dates.get(name,2026) or len(e['draws'])!=3):
                raise ValueError(key)
            if name in ordinary:
                width=widths.get(name,1034)
                if (e['mode']!='all' or e['page']!=pin(folder/(key+'.jpg'))
                    or e['window']!={'width':width,'height':SIZES[width]}
                    or int(e['stats'].split('Calls: ')[1])!=e['draws'][-1]):
                    raise ValueError('Page information '+key)
            return e
        r={name:get(name) for name in ordinary}
        entry=result[uid]=dict(model=pin(path),views={})
        for name in ['narrow','alternate','desktop']:
            group=[r[name],*(get(name+'-'+s) for s in ('coded','isolated','repeat'))]
            validate_passes(group)
            def image(suffix):
                with Image.open(folder/(short+'-'+name+suffix+'.png')) as f:
                    return np.array(f.convert('RGB'))
            raw,iso,coded=map(image,['','-isolated','-coded'])
            info=entry['views'][name]=dict(**bounds(vertices,r[name]),**measure(iso,coded,r[name]),
                **edges(raw,iso,coded),repeat=group[0]['sha256']==group[-1]['sha256'])
            info['passes']=info['repeat'] and info['inside'] and info['usable']>=.9
        def same(a,b):
            return (camera(r[a])==camera(r[b]) and r[a]['sha256']==r[b]['sha256'] and
                    r[a]['inventory']['attached']==r[b]['inventory']['attached'])
        def delta(a,b):
            return float(np.max(np.abs(np.array(r[a]['ground']['viewMatrix'])-r[b]['ground']['viewMatrix'])))
        def visible(name):
            return uid in r[name]['coverage']['drawn']
        entry.update(snap=same('narrow','refit'),yearReturn=same('desktop','again'),
                     back=same('back','start'),manualReturn=same('restored','start'),
                     focus=all(r[k]['focus']==uid for k in ('back','restored')),
                     held=r['held']['held'] and r['held']['other'] and
                     uid not in r['held']['inventory']['attached'] and not visible('held'),
                     open=not r['open']['held'] and not r['open']['other'] and visible('open') and
                     uid in r['open']['inventory']['attached'],openBounds=bounds(vertices,r['open']),
                     manualMove=delta('phone-start' if final else 'lower','manual'),
                     manualDrift=delta('manual','manual-phone'))
        if final:
            entry['keys']={key:r[key]['visible'] for key in ('narrow','alternate','desktop','back','restored')}
        else:
            entry['aboveDrift']=delta('above','above-phone')
            entry['lower']=same('first','lower')
        draws=[v for k in checked if k.startswith(short+'-') for v in events[k]['draws']]
        entry.update(drawRange=[min(draws),max(draws)])
    if checked!=events.keys() or not result:
        raise ValueError('Unexpected events')
    return result


if __name__=='__main__':
    print(json.dumps(evaluate(*map(Path,sys.argv[1:])),indent=2))

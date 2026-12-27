"""Package the verified plan views and local reference catalog for offline inspection."""
import json
import sys
import base64
from pathlib import Path
from r1ae_field import ROOT, sha, SITES


def make(site,qa,target,coverage=False):
    if target.exists() or target.resolve().is_relative_to(ROOT):
        raise ValueError('Use a fresh private output outside Git')
    images={}
    def add(key,path,digest):
        if key in images or sha(path)!=digest:
            raise ValueError(key)
        mime='png' if path.suffix=='.png' else 'jpeg'
        images[key]='data:image/'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
    atlas={}
    register={}
    plates={}
    maps=json.loads((qa/'report.json').read_bytes())
    if maps['index']!=sha(site/'index.html') or len(maps['items'])!=20 or maps['errors']:
        raise ValueError('Incomplete comparison')
    index=(site/'index.html').read_text()
    labels=regional=None
    for area in SITES:
        source=site/'review/archive'/(area+'.json')
        data=json.loads(source.read_bytes())
        if sha(source) not in index or data['public'] or data['area']!=area:
            raise ValueError(area)
        if register and labels!=data.get('scopes'):
            raise ValueError("Inconsistent scope labels")
        if register and regional!=data.get('regional'):
            raise ValueError('Inconsistent regional reading')
        regional=data.get('regional')
        labels=data.get('scopes')
        register[area]=data['rows']
        atlas[area]=data['cards']
        for card in data['cards']:
            key=card['key']
            plates[key]=card['sha256']
            add(key,site/card['path'],card['sha256'])
        camera=None
        for pair in ['1924-1924','1924-2026','1951-2026','1996-2026','2024-2026']:
            key=area+'-'+pair
            frame=maps['items'][key+'.jpg']
            pose=frame['state']['camera']
            if camera and camera!=pose:
                raise ValueError('Camera mismatch')
            camera=pose
            add(key,qa/(key+'.jpg'),frame['sha256'])
    data=dict(images=images,atlas=atlas,plates=plates,views={area:{} for area in SITES},study={},register=register)
    if coverage:
        data["coverage"]=True
        if regional:
            data["regional"]=regional
        if labels:
            data["scopes"]=labels
    payload=json.dumps(data,separators=(',',':')).replace('<','\\u003c')
    template=(ROOT/'viewer/field.template.html').read_text()
    if coverage:
        row=(ROOT/'viewer/src/scene/PavingRow.js').read_text().replace("export function","function")
        early=(ROOT/'viewer/src/scene/EarlyHistory.js').read_text().replace("export function","function")
        template=template.replace("/*EARLY*/",early).replace("/*PAVING*/",row).replace("/*COVERAGE*/",(ROOT/'viewer/coverage.js').read_text())
    assert template.count('/*DATA*/')==1
    target.write_text(template.replace('/*DATA*/',payload))
    print(sha(target),target.stat().st_size)


if __name__=='__main__':
    make(*map(Path,sys.argv[1:4]),coverage='--coverage' in sys.argv[4:])

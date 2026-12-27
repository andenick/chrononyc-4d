"""Build a private offline inspection book. Verify primary captures before packaging."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from base64 import b64encode
import json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


def verified(path,pin):
    blob=path.read_bytes()
    if sha256(blob).hexdigest()!=pin:
        raise ValueError(str(path))
    return blob


def collect(folder):
    manifest=json.loads((ROOT/'research/r1/seventeenth/street/final.json').read_bytes())
    if manifest!=json.loads((folder/'run.json').read_bytes()) or manifest['errors']:
        raise ValueError('Unverified capture set')
    verified(folder/'pack/index.html',manifest['app'])
    entries={}
    images={}
    def add(raw,kind):
        digest=sha256(raw).hexdigest()
        if digest not in images:
            if kind in ('map','trace'):
                # Display only. The original PNG is in the research package.
                stream=BytesIO()
                Image.open(BytesIO(raw)).convert('RGB').save(stream,format='WEBP',quality=93)
                raw=stream.getvalue()
                mime='webp'
            else:
                mime='jpeg' if kind=='photo' else 'png'
            images[digest]='data:image/'+mime+';base64,'+b64encode(raw).decode()
        return digest
    for group,n in [('frames',53),('studies',14)]:
        assert len(manifest[group])==n
        for name,pin in manifest[group].items():
            root=folder/group
            meta=json.loads(verified(root/(name+'.json'),pin))
            assert meta['stable']==3 and bool(meta['alternative'])==(group=='studies')
            item=entries.setdefault(name,dict(key=meta['key'],year=int(meta['date'][:4]),tag=name[:2],
                                             box=meta['box'],eye=meta['eye']))
            if meta['box']!=item['box'] or meta['eye']!=item['eye']:
                raise ValueError('Inconsistent map or camera')
            entry=dict(status=meta['status'],target=meta['counts'].get(str(meta['focus']),0) if meta['focus'] else 0)
            for k,p in meta['sha256'].items():
                raw=verified(root/(name+'-'+k+'.png'),p)
                if k in ('trace','map','color'):
                    entry[k]=add(raw,k)
            item[group]=entry
    source=folder/'pack/review/union_square'
    record=json.loads((source/'scene.json').read_bytes())['bankPhoto']
    photo=add(verified(folder/'pack'/record['path'],record['sha256']),'photo')
    verified(folder/'studies/Wurts.png',manifest['plate'])
    return dict(entries=entries,images=images,photo=photo,app=manifest['app'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    a=parser.parse_args()
    if a.output.resolve().is_relative_to(ROOT):
        parser.error('Use a private folder outside the repository')
    packet=json.dumps(collect(a.folder),separators=(',',':')).replace('<','\\u003c')
    template=Path(__file__).with_suffix('.html').read_text()
    a.output.write_text(template.replace('/*packet*/null',packet))
    print(a.output.stat().st_size,sha256(a.output.read_bytes()).hexdigest())

"""Compile a self-contained, private inspection book from verified browser captures."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FIRST=ROOT/'research/r1/sixteenth/camera/first.json'


def inventory(folder):
    manifest=json.loads((folder/'run.json').read_bytes())
    first=json.loads(FIRST.read_bytes())
    second=json.loads(FIRST.with_name('second.json').read_bytes())
    if manifest['errors'] or len(manifest['frames'])!=316:
        raise ValueError('Incomplete capture set')
    images={}
    def verify(path,pin,encode=True):
        raw=path.read_bytes()
        if sha256(raw).hexdigest()!=pin:
            raise ValueError('Capture mismatch '+path.name)
        if encode and pin not in images:
            images[pin]=b64encode(raw).decode()
        return raw
    verify(folder/'pack/index.html',manifest['app'],False)
    sources=manifest['sources']
    for tag,h in sources.items():
        verify(folder/(tag+'.png'),h)
    records={}
    for key,h in manifest['frames'].items():
        path=folder/('ledge' if '-ledge-' in key else 'survey' if '-survey-' in key else 'frames')
        item=json.loads(verify(path/(key+'.json'),h,False))
        for name in ('id','depth','color'):
            verify(path/(key+'-'+name+'.png'),item['sha256'][name])
        if item['stable']!=3 or item['study']!=('-survey-' in key):
            raise ValueError('Unstable or misdated output')
        if item['repaired']!=('-ledge-' in key):
            raise ValueError('Ledge variant')
        if key in second['frames']:
            before=folder.parent/'b/frames'/ (key+'.json')
            if '-survey-' in key:
                before=folder.parent/'b/survey'/(key+'.json')
            if item['sha256']!=json.loads(verify(before,second['frames'][key],False))['sha256']:
                raise ValueError('Changed B capture')
        if key in first['frames']:
            prior=folder.parent/'a/frames'/(key+'.json')
            old=json.loads(verify(prior,first['frames'][key],False))
            if item['sha256']!=old['sha256']:
                raise ValueError('Changed original view')
        if (item['key'].startswith('wide') or item['key']=='plan126') and item['border']>0:
            raise ValueError('Clipped witness')
        if not item['rows'] and (item['near_mm'] is not None or item['far_mm']):
            raise ValueError('Phantom geometry')
        records[key]=item
    if not set(first['frames'])<=set(second['frames'])<=set(records):
        raise ValueError('Unreplayed camera')
    return dict(app=manifest['app'],records=records,sources=sources,images=images)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    if args.out.resolve().is_relative_to(ROOT):
        cli.error('Use a private external directory')
    data=inventory(args.folder)
    template=Path(__file__).with_suffix('.html').read_text()
    payload=json.dumps(data,separators=(',',':')).replace('<','\\u003c')
    args.out.write_text(template.replace('/*__CAPTURES__*/null',payload))
    print(len(data['records']),'frames',len(data['images']),'unique images',args.out.stat().st_size,'bytes')

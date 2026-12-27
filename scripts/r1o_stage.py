"""Add the unchanged 1907 bank plate to a private copy of the R1N full review build."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parents[1]
BASE='e02c0122575130c1dafda8718c635aecd9e0b48771676e4b29d0008cc1479b28'
PLATE=dict(path='review/union_square/Wurts-XLI.jpg',
           sha256='28f802e3da29515bd4a954cf203ebd09422cb4ab57f8088b1dda8e1fb15f32f6')


def stage(site,plate):
    scene=site/'review/union_square/scene.json'
    image=site/PLATE['path']
    for path in (scene,image):
        if path.resolve()!=path.absolute() or path.resolve().is_relative_to(ROOT):
            raise ValueError('Choose a private directory outside the checkout')
    raw=scene.read_bytes()
    photo=plate.read_bytes()
    if sha256(raw).hexdigest()!=BASE or sha256(photo).hexdigest()!=PLATE['sha256']:
        raise ValueError('Unverified scene or photograph')
    data=json.loads(raw)
    data['bankPhoto']=PLATE
    with image.open('xb') as f:
        f.write(photo)
    tmp=scene.with_suffix('.new')
    with tmp.open('x') as f:
        json.dump(data,f,ensure_ascii=False,separators=(',',':'))
    tmp.replace(scene)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('site',type=Path)
    cli.add_argument('plate',type=Path)
    args=cli.parse_args()
    stage(args.site,args.plate)

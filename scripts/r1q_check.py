"""Verify pinned browser bytes, map source windows and near-opening proportions."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import numpy as np
from PIL import Image, ImageFilter
from r1q_book import ROOT,verified

STREET=ROOT/'research/r1/seventeenth/street'


def read(path):
    return json.loads(path.read_bytes())


def measure(folder):
    name='mn-2024-07-01-bankcorner'
    base=folder/'studies'
    meta=read(base/(name+'.json'))
    rgb=np.asarray(Image.open(base/(name+'-color.png')).convert('RGB'))
    ids=np.asarray(Image.open(base/(name+'-id.png')).convert('RGB'),int)@[65536,256,1]
    spans=[]
    for x in (383,389,394):
        face=np.flatnonzero(ids[:,x]==meta['focus'])
        gap=np.flatnonzero((ids[:,x]==meta['focus'])&(rgb[:,x,0]<100))
        assert len(gap)>60 and max(np.diff(gap))==1
        spans.append([float(len(gap)/len(face)),float((face[-1]-gap[-1])/len(face))])
    return np.round(spans,5).tolist()


def compare(img,box,meta,screen):
    left,bottom,right,top=box
    x,y,width=meta['box']
    sx,sy=img.width/(right-left),img.height/(top-bottom)
    tx,ty=x-left-width/2,top-y-width/3
    crop=img.transform((720,480),Image.Transform.AFFINE,
        (sx*width/720,0,tx*sx,0,sy*width/720,ty*sy),Image.Resampling.BILINEAR)
    def score(im):
        return np.array(im.convert('RGB').filter(ImageFilter.GaussianBlur(2)),float)[4:-4,4:-4]
    a,b=score(crop),score(screen)
    return [round(float(np.mean(abs(a-v))),4) for v in (b,b[:,::-1])]


def run(base):
    out={'builds':{},'map':{},'near':{},'held':[]}
    prior={}
    out['plate']={}
    for letter,stage in zip('abcd',['first','second','third','final']):
        directory=base/letter
        manifest=read(STREET/(stage+'.json'))
        assert read(directory/'run.json')==manifest and not manifest['errors']
        stats=out['builds'][letter]=dict(app=manifest['app'],changed={},new=[],counts={})
        for kind in ['frames','studies']:
            group=manifest.get(kind,{})
            stats['counts'][kind]=len(group)
            for key,pin in sorted(group.items()):
                folder=directory/kind
                item=json.loads(verified(folder/(key+'.json'),pin))
                identity=kind+'/'+key
                if identity not in prior:stats['new'].append(identity)
                else:
                    prev=prior[identity]
                    assert all(item[k]==prev[k] for k in ['eye','target','area','date','focus'])
                    changed=[k for k,h in item['sha256'].items() if h!=prev['sha256'][k]]
                    if changed:stats['changed'][identity]=changed
                    if kind=='frames' or not key.startswith('mn'):
                        assert set(changed)<={'map','trace'},identity
                prior[identity]=item
                for mode,h in item['sha256'].items():
                    verified(folder/(key+'-'+mode+'.png'),h)
                if letter!='d':continue
                if item['date']=='2024-07-01' and not item['key'].startswith('eye'):
                    assert item['center']==item['focus']!=0 and not item['inside']
                if kind=='studies':
                    assert item['sha256']['map']==prior['frames/'+key]['sha256']['map']
                    continue
                if not item['focus']:out['held'].append(key)
                path=directory/'pack'
                scene=read(path/'review'/item['area']/'scene.json')
                src=scene['images'][item['date'][:4]]
                raw=path/src['path']
                verified(raw,src['sha256'])
                with Image.open(raw) as bitmap,Image.open(folder/(key+'-map.png')) as screen:
                    pair=compare(bitmap.convert('RGB'),scene['box'],item,screen)
                assert pair[0]<3 and pair[1]>4*pair[0],(key,pair)
                out['map'][key]=pair
        if letter!='a':
            out['near'][letter]=measure(directory)
            plate=directory/'studies/Wurts.png'
            verified(plate,manifest['plate'])
            original=directory/'pack/review/union_square/Wurts-XLI.jpg'
            with Image.open(original) as ref,Image.open(plate) as im:
                def gray(a):
                    return np.array(a.convert('L').filter(ImageFilter.GaussianBlur(2)),float)[6:-6,6:-6]
                w=round(480*ref.width/ref.height)
                x=(720-w)//2
                actual=gray(im.crop((x,0,x+w,480)))
                predicted=gray(ref.resize((w,480),Image.Resampling.LANCZOS))
                mae,wrong=[round(float(np.mean(abs(actual-a))),4) for a in (predicted,predicted[:,::-1])]
                out['plate'][letter]=dict(source=sha256(original.read_bytes()).hexdigest(),capture=manifest['plate'],mae=mae,mirrored=wrong)
    return out


if __name__=='__main__':
    results=run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(results,indent=2)+'\n')
    print(results['near'],len(results['held']))

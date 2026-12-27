"""Check predeclared columns on context captures and compare each aerial crop, offline."""
from poses import ROOT, read, sha, Path, sys, np, values
from PIL import Image


def check(directory):
    scores={}
    measurements=read(ROOT/'results.json')['results']
    cameras={a['key']:a for a in read(ROOT/'poses.json')}
    index=read(directory/'run.json')
    assert index['app']==sha(directory/'pack/index.html')
    for name,pin in sorted(index['frames'].items()):
        path=directory/'frames'/(name+'.json')
        if name[:2] not in ['mn','qn']:
            continue
        assert sha(path)==pin
        meta=read(path)
        for pass_name,digest in meta['sha256'].items():
            assert sha(path.with_name(name+'-'+pass_name+'.png'))==digest
        scene=path.parent.parent/'pack/review'/meta['area']
        data=read(scene/'scene.json')
        year=meta['date'][:4]
        crop=Image.open(path.with_name(name+'-map.png')).convert('L')
        im=Image.open(scene/(year+'.webp')).convert('L')
        x0,y0,x1,y1=data['box']
        x,y,width=meta['box']
        assert np.allclose([x,y],np.mean([meta['eye'][:2],meta['target'][:2]],axis=0))
        extent=((x-width/2-x0)*im.width/(x1-x0),(y1-y-width/3)*im.height/(y1-y0),
                (x+width/2-x0)*im.width/(x1-x0),(y1-y+width/3)*im.height/(y1-y0))
        raw=np.asarray(im.transform(crop.size,Image.Transform.EXTENT,extent,Image.Resampling.BILINEAR),float)
        image=np.asarray(crop,float)
        err=values([np.mean(abs(test-image))for test in (raw,raw[::-1],raw[:,::-1])])
        assert err[0]<min(err[1:])
        item=scores[name]=dict(sha=pin,gray_mae=err,status=meta['status'])
        rgb=np.asarray(Image.open(path.with_name(name+'-depth.png')).convert('RGB'),int)
        depth=rgb@np.array([65536,256,1])
        item['forward_center_m']=float(depth[240,360])/1000
        if meta['focus']:
            r=data['records'][meta['focus']-1]
            points=np.vstack([v[0] for v in r['parts']])
            dx,dy=np.abs(points-[x,y]).max(axis=0)
            item['margins_xy']=values([width/2-dx,width/3-dy])
            item['width_3m_pad']=int(np.ceil(max(width,2*(dx+3),3*(dy+3))))
        key=meta['key']
        if key not in cameras:
            continue
        fixed=cameras[key]
        assert fixed['eye']==meta['eye'] and fixed['target']==meta['target']
        rgb=np.asarray(Image.open(path.with_name(name+'-id.png')).convert('RGB'),int)
        ids=rgb@np.array([65536,256,1])
        code,=[i+1 for i,r in enumerate(data['records']) if r.get('bin')==fixed['bin'] and r.get('kind')=='building']
        mask=ids==code
        expected=(fixed['bin']=='4009053' or (fixed['bin']=='4008898' and year>'1924') or year>'1955')
        item.update(code=code,count=int(mask.sum()),present=expected,levels=[])
        assert bool(mask.any())==expected and meta['focus']==(code if expected else 0)
        for face in measurements[key]['tests']:
            for level in face['levels']:
                # The image of a straight segment is a straight segment.
                x,y=np.floor(np.linspace(*level['x'],103)[1:-1]).astype(int),np.floor(np.linspace(*level['y'],103)[1:-1]).astype(int)
                item['levels'].append(int(mask[y,x].sum()))
    assert len(scores)==28
    return dict(launcher=index['app'],frames=scores,accepted=False)


if __name__=='__main__':
    import json
    doc=check(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(doc,indent=2))
    else:
        assert doc==read(ROOT/'render.json')
        print('Context frame checks reproduced.')

"""Inspect every WebP cell. Challenge time, area, offsets and neighboring sites."""
from native import *

def inspect(cache,out):
    manifest=read(cache/'dates.json')
    native=read(HERE/'native.json')
    assert set(manifest)==set(BINS)
    if (HERE.parent/'change/dates.json').exists():assert read(HERE.parent/'change/dates.json')==manifest
    result=dict(approved=False,public=False,inputs=digest(cache/'dates.json'),cases={})
    originals={bn:np.stack([cv2.imread(str(cache/'crops'/bn/(str(yr)+'.png'))) for yr in LAYERS]) for bn in BINS}
    for bn,info in manifest.items():
        path=cache/'dates'/f'dates-{bn}.webp'
        assert digest(path)==info['sha256'] and path.stat().st_size==info['bytes']
        img=cv2.imread(str(path))
        assert img.shape==(512,1792,3)
        cells=np.array_split(img,2)
        frames=result['cases'][bn]={}
        neighbor=BINS[BINS.index(bn)^1]
        for j,year in enumerate(LAYERS):
            yr=str(year)
            assert native['sites'][bn]['frames'][yr]['max_delta']==0
            cell=np.array_split(cells[j//7],7,axis=1)[j%7]
            errors=np.array([cv2.norm(cell,y,cv2.NORM_L1)/cell.size for y in originals[bn]])
            wrong=cv2.norm(cell,originals[neighbor][j],cv2.NORM_L1)/cell.size
            order=np.argsort(errors)
            assert order[0]==j and errors[j]<wrong
            r=rates(cell,originals[bn][j])
            frames[yr]=dict(**r,wrong_neighbor=round(wrong,4),next_year=LAYERS[order[1]],next_error=round(float(errors[order[1]]),4))
            assert min(r['shifts'])>r['interior']
    save(out/'webp.json',result)
    rows=[row for d in result['cases'].values() for row in d.values()]
    print(len(rows),sum(q['bytes'] for q in manifest.values()))
    for k in ['mae','p99','max_delta','next_error','wrong_neighbor']:
        print(k,min(q[k] for q in rows),np.mean([q[k] for q in rows]),max(q[k] for q in rows))
    print('min shift margin',min(min(q['shifts'])-q['interior'] for q in rows))
if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))

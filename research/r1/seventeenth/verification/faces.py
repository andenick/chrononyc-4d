"""Post-prediction follow-up. Which isolated walls are actually blocked?"""
from context import *


def faces(f):
    # The R1P extruder orders cap triangles first then two triangles per ring edge.
    _,tri=shapes({1:f})[0]
    assert len(f['parts'])==1
    rings=f['parts'][0]
    edge_count=sum(len(r)-1 for r in rings)
    first=len(tri)-edge_count*2
    codes={1:'caps'}
    parts=[(1,tri[:first])]
    for i,r in enumerate(rings):
        for j in range(len(r)-1):
            code=len(codes)+1
            assert np.allclose(tri[first][:2,:2],r[j:j+2])
            codes[code]=f'{i}/{j}'
            parts.append((code,tri[first:first+2]))
            first+=2
    return codes,parts


def inspect(root,cache):
    report={}
    for name,frame in read(HERE/'predictions.json')['frames'].items():
        q=frame['input']
        if q['date']!=SPEC['dates'][0] or 'bin' not in q:continue
        data=records(root,q['area'])
        ids=np.load(cache/(name+'.npz'))['ids']
        assert sha(ids.tobytes())==frame['ids']
        (code,target),=[(int(k),t) for k,t in frame['prediction']['targets'].items() if t['bin']==q['bin']]
        labels,parts=faces(data[code])
        individual,_=render(q,parts)
        assert (individual>0).sum()==target['alone']
        result={}
        for c in np.unique(individual[individual>0]):
            mask=individual==c
            lost=mask&(ids!=code)
            n=int(mask.sum())
            result[labels[c]]=dict(alone=n,retained=n-int(lost.sum()),blocked_by=dict(Counter(
                data[k].get('bin') or data[k]['id'] for k in ids[lost])))
        report[name]=result
        print(name,result)
    return report


if __name__=='__main__':
    out=Path(sys.argv[2])/'faces.json'
    out.write_text(json.dumps(inspect(*map(Path,sys.argv[1:])),indent=2)+'\n')

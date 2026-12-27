"""Test for collateral change in every B→C screen pair."""
from screen import Path, read, pin, sys, json, HERE, np, Image, support, route_xy, TRACKS

def compare(folder):
    result={}
    matrices=read(HERE/'geometry.json')
    b,c=[read(folder/k/'probe/report.json') for k in ('b','c')]
    for cd,slug in zip(('bx','bk'),TRACKS):
        ref=b['areas'][cd]
        pts=route_xy(TRACKS[slug],matrices['pilots'][slug]['rect'])
        spacing=ref['width']/640
        x,y=np.meshgrid(ref['x']+spacing*(np.arange(640)-319.5),ref['y']-spacing*(np.arange(480)-239.5))
        _,cap=support(pts,x,y)
        changed=[]
        for key,row in ref['cases'].items():
            test=c['areas'][cd]['cases'][key]
            assert row['params']==test['params'] and row['off']==test['off']
            def image(k,stamp):
                path=folder/k/'probe'/(stamp+'.png')
                assert pin(path)==stamp
                return np.array(Image.open(path).convert('RGB'))
            before=image('b',row['on'])
            after=image('c',test['on'])
            base=image('b',row['off'])
            delta=np.any(before!=after,axis=2)
            assert not np.any(delta&~cap) and np.array_equal(after[cap],base[cap])
            if delta.any():
                changed.append([key,int(delta.sum())])
        result[cd]=dict(unchanged_off=len(ref['cases']),on_delta_counts=changed,outside_end=0)
    return result

if __name__=='__main__':
    print(json.dumps(compare(Path(sys.argv[1])),indent=2))

"""Replay C failures and account for every differing pixel in D."""
from screens import *


def run(root,out):
    early=read(HERE/'screens_c.json')
    later=read(HERE/'screens_d.json')
    assert early['screens'].keys()==later['screens'].keys()
    result=dict(public=False,approved=False,c=early['app'],d=later['app'],changes={})
    for name,c in early['screens'].items():
        d=later['screens'][name]
        expected={(e['col'],e['row']) for e in c['failures']}
        meta=[root/k/'terrain'/(name+'.json') for k in ['c','d']]
        assert [pin(p) for p in meta]==[c['source'],d['source']]
        view=[read(path) for path in meta]
        assert all(view[0][key]==view[1][key] for key in ['eye','target','up','hfov','width','terrain','grid'])
        entry=dict(new_failures=len(d['failures']),same_plan=c['plan']['pin']==d['plan']['pin'])
        plans=[path.with_name(obs['key']+'-grid.png') for path,obs in zip(meta,view,strict=True)]
        assert [pin(path) for path in plans]==[c['plan']['pin'],d['plan']['pin']]
        early_rgb,late_rgb=[np.array(Image.open(path).convert('RGB')).astype(int) for path in plans]
        delta=np.abs(early_rgb-late_rgb).max(axis=2)
        entry['plan_rgb']=dict(changed=int((delta>0).sum()),above8=int((delta>8).sum()),largest=int(delta.max()))
        for kind in ['id','depth','color','map','trace']:
            a,b=[decode(path,kind,obs['sha256']) for path,obs in zip(meta,view,strict=True)]
            yy,xx=np.where(a!=b)
            diff=set(zip(xx,yy))
            report=dict(different=len(diff),outside_failures=len(diff-expected),in_failures=len(diff&expected))
            if kind in ('id','depth') and expected:
                report['changes']=[[x,y,int(a[y,x]),int(b[y,x])] for x,y in sorted(expected)]
            entry[kind]=report
        result['changes'][name]=entry
        print(name,entry['id']['different'],entry['id']['outside_failures'],entry['new_failures'])
    out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))

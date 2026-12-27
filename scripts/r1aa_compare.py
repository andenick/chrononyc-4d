"""Measure return images and compare unchanged sides of two lens layouts."""
from r1z_ground import Path,sys,project,read,Image,np,map_coordinates,pin
import json

def common(full,folder):
    events=read(folder/'report.json')['events']
    first,second=[events[k] for k in ('split','loupe')]
    assert first['ground']['viewMatrix']==second['ground']['viewMatrix']
    assert first.get('inventory')==second.get('inventory')
    u,v,r,c=project(full,'charlotte_st',first)
    def sample(k):
        path=folder/(k+'.jpg')
        assert pin(path)==events[k]['sha256']
        return map_coordinates(np.asarray(Image.open(path).convert('L'),float),(r,c),order=1)
    diff=abs(sample('split')-sample('loupe'))
    x=u-first['ground']['uSwipePos']
    d=.19-np.hypot(u-second['ground']['uSwipePos'],v-.5)
    result={}
    for name,mask in [('primary',(x<-.012)&(d<-.012)),('comparison',(x>.012)&(d>.012)),
                      ('enter',(x<-.012)&(d>.012)),('leave',(x>.012)&(d<-.012))]:
        change=mask&(diff>12)
        result[name]=dict(n=int(mask.sum()),changed=int(change.sum()),
                          bounds=[round(t,2) for t in [c[change].min(),r[change].min(),c[change].max(),r[change].max()]] if change.any() else [])
    return result

def restore(folder):
    report=read(folder/'report.json')
    assert not report['errors']
    out=[]
    for name,e in report['events'].items():
        if name.endswith(('-return','-image')):continue
        mid,after=[report['events'][name+tag] for tag in ('-image','-return')]
        assert all(d['idle']=='yes' and d['frames']>=3 and d['span']>=300 and d['inventory']==e['inventory']
                   and d['image']==e['image'] and d['year']==e['year'] for d in [e,mid,after])
        assert not e['inspect'] and mid['inspect'] and not after['inspect']
        assert e['ground']==after['ground']
        assert [k for k in e['ground'] if e['ground'][k]!=mid['ground'][k]]==['uInspectAerial']
        def pixels(tag):
            p=folder/(name+tag+'.jpg')
            assert pin(p)==report['events'][name+tag]['sha256']
            return np.asarray(Image.open(p).convert('L'),float)[int(e['top'])+178:-131,16:int(e['width'])-16]
        delta=abs(pixels('')-pixels('-return'))
        out.append(dict(frame=name,loaded=len(e['inventory']['loaded']),attached=len(e['inventory']['attached']),
                        maximum=int(delta.max()),mean=round(float(delta.mean()),6),above12=int((delta>12).sum())))
    return out

def compare(root,old,out):
    data={'lens':{'prior':common(root/'a/full',old)}}
    for k in ('lens','both'):data['lens'][k]=common(root/'a/full',root/'a'/k)
    for k in ['winter','matrix','reserve']:
        data[k]=restore(root/('c' if k=='reserve' else 'a')/k)
    trial=read(root/'a/delay/report.json')
    before,after=[trial['events'][k] for k in ('delayed','released')]
    assert trial['rejected'] and before['idle']=='no' and after['idle']=='yes'
    gained=sorted(set(after['inventory']['loaded'])-set(before['inventory']['loaded']))
    assert trial['blocked'][:-4] in gained
    data['delay']=dict(held=trial['blocked'],gained=gained)
    assert len(data['matrix'])==14 and len(data['reserve'])==1
    out.write_text(json.dumps(data,indent=2)+'\n')
    print(data['lens'],data['delay'])
    print('Changed past tolerance',[(r['frame'],r['above12']) for k in ('matrix','winter','reserve') for r in data[k] if r['above12']])

if __name__=='__main__':compare(*map(Path,sys.argv[1:]))

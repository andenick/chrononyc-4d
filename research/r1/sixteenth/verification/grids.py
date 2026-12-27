"""Post-A raster sensitivity, applied without altering primary geometry."""
from compare import *

def snap(q,shapes,scale):
    origin,rotation=basis(q)
    pixels=W/2/math.tan(math.radians(q['hfov']*.5))
    snapped=[]
    for code,v in shapes:
        local=(v-origin)@rotation
        assert np.all(local[:,:,2]>NEAR)
        units=local[:,:,2,None]/(scale*pixels)
        local[:,:,:2]=np.round(local[:,:,:2]/units)*units
        snapped.append((code,(local@rotation.T)+origin))
    return snapped


def diagnose(root,folder,out):
    report=read(out/'report.json')
    result={'accepted':False,'public':False,'cases':{},'totals':{}}
    used=set()
    for name,r in report['frames'].items():
        path=folder/(name+'.json')
        q=read(path)
        if not q['rows'] or not q['key'].startswith(('orbit','wide')) or q['area'] not in ORBIT or q['width']:continue
        marker=q['area'],q['key']
        if marker in used:continue
        used.add(marker)
        shapes,_,_=objects(root,q)
        real=get_rgb(folder/(name+'-id.png'),q['sha256']['id'])
        distance=get_rgb(folder/(name+'-depth.png'),q['sha256']['depth'])
        a,b=render(q,shapes)
        core=(a>0)&(a==real)&(edge(a)==0)&(edge(b)<=1000)
        tests={}
        for factor in (0,16,256):
            i,z=render(q,snap(q,shapes,factor)) if factor else (a,b)
            delta=np.abs(distance[core]-z[core])
            counts=Counter(wrong_ids=int((i!=real).sum()),common_core=int(core.sum()),
                dropped_core=int((i[core]!=real[core]).sum()),absolute_mm=int(delta.sum()),over_2=int((delta>2).sum()))
            result['totals'].setdefault(factor,Counter()).update(counts)
            tests[factor]=counts
        result['cases'][name]=tests
    print(result['totals'])
    (out/'grids.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':diagnose(*map(Path,sys.argv[1:]))

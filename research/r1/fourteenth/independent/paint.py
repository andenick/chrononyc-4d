"""Read model interior colors independently from reported identity, excluding outlines."""
from view import *
from shapely.geometry import box
from shapely import contains_xy
from shapely.ops import unary_union
from collections import Counter

def admitted(r,yr):
    # June 15 only, local inventory only. R1M pre-existing holds for these eight windows.
    if r.get('bin')=='1085790' and 2000<=yr<=2003:return False
    if r.get('bin') in {'2010271','2010272'} and yr==2005:return False
    if r.get('bin') in {'2117970','2088011','3029669','2127567'}:return False
    if r.get('bin')=='2010282' and yr<1986:return False
    if r.get('bin')=='1017788' and yr<=1955:return False
    if r.get('start'):
        return r['start']<=str(yr)+'-06-15'<=r['stop']
    if r['kind']=='historic':return bool(r.get('built') and r.get('end') and r['built']<yr<r['end'] and yr!=2026)
    return yr==2026 or bool(r.get('built') and r['built']<yr)

def trial(root,old,out,revision="a"):
    bounds=box(0,0,256,256)
    with browser(root,out) as (p,url,q):
        q.update(accepted=False,public=False,years=YEARS,sites={})
        for i,bn in enumerate(BINS):
            s=identity[bn]
            slug=s['area']
            if i%2==0:p.goto(url+slug+'&changes=1');ready(p)
            p.select_option('#n-case',bn);ready(p)
            raw=read(old/'review'/slug/'scene.json')
            subject,=[r for r in raw['records'] if r['id']==s['source']['id']]
            u,v,fn=local(raw,subject)
            rows={}
            for r in raw['records']:
                if not r.get('parts'):continue
                shape=pixel(polygon(r),fn)
                if shape.intersects(bounds):rows[r['id']]=(r,shape)
            # 4 px buffer on the 512px plan, more than the 3px guide stroke.
            yp,xp=np.mgrid[3:512:8,3:512:8]
            x=(xp+.5)/2;y=(yp+.5)/2
            margin=unary_union([g.boundary.buffer(2) for r,g in rows.values()])
            use=~contains_xy(margin,x,y)
            x=x[use];y=y[use]
            xy=np.column_stack((xp[use],yp[use])).tolist()
            ids=list(rows)
            mask=np.array([contains_xy(rows[id][1],x,y) for id in ids])
            colors=p.evaluate("""([ys,xy])=>{
              const d=document.querySelector('#n-date'),c=document.querySelector('#n-plan');
              return ys.map(y=>{
                d.value=y;d.dispatchEvent(new Event('change'));
                const b=c.getContext('2d').getImageData(0,0,512,512).data;
                return xy.map(([x,y])=>{
                    const i=(y*512+x)*4,rgb=b[i]*65536+b[i+1]*256+b[i+2];
                    return ({[0x0d1c2a]:0,[0x243b4c]:1,[0x2a958e]:2,[0x9278bd]:3})[rgb]??4;
                }).join('')
              })
            }""",[YEARS,xy])
            result=q['sites'][bn]=dict(grid_size=len(xy),classes={},different={})
            counts=Counter()
            for yr,line in zip(YEARS,colors,strict=True):
                actual=np.frombuffer(line.encode(),dtype=np.uint8)-48
                counts.update(map(int,actual))
                expected_px=np.zeros(len(x),dtype=int)
                for j,key in enumerate(ids):
                    r=rows[key][0]
                    if admitted(r,yr) and not held(r['bin'],yr,str(revision)):
                        target=(key==s['source']['id'])
                        k=2 if target else 3 if r.get('bin')==bn else 1
                        expected_px[mask[j]]=np.maximum(expected_px[mask[j]],k)
                changes=np.where(actual!=expected_px)[0]
                if len(changes):
                    result['different'][yr]=dict(count=len(changes),transitions=dict(Counter(
                        str(expected_px[j])+'->'+str(actual[j]) for j in changes)),
                        affected=sorted({ids[j] for j in range(len(ids)) if np.any(mask[j,changes])}))
            result['classes']=dict(sorted(counts.items()))
            print(bn,result['classes'],str(result['different'])[:450],flush=True)
            save(out/'paint.json',q)
if __name__=='__main__':trial(*map(Path,sys.argv[1:4]),*sys.argv[4:])

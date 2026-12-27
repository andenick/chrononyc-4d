"""After A, probe sensitivity of one Manhattan ID strip and the largest depth disagreement."""
from score import *


def offsets(q,rows,x,y):
    eye,rot=basis(q)
    step=math.tan(math.radians(27.5))/360
    result={}
    for dx,dy in [(0,0),(-1/16,0),(1/16,0),(0,-1/16),(0,1/16)]:
        pixel=np.array([(x+.5+dx-360)*step,(240-y-.5-dy)*step,1.])
        direction=rot@pixel
        ray=dict(q,target=(eye+direction).tolist())
        hits=axis(ray,rows)
        if hits:
            distance,k=hits[0]
            result[f'{dx},{dy}']=dict(code=k,bin=rows[k].get('bin'),depth_mm=round(1000*distance/np.linalg.norm(direction)))
        else:result[f'{dx},{dy}']=dict(code=0,depth_mm=0)
    return result


def inspect(folder,cache):
    out={}
    for key,px in [('mn-2024-07-01-eye',(711,225)),('bk-1924-07-01-bkFront',(273,308))]:
        frame=read(folder/(key+'.json'))
        check(sha((folder/(key+'.json')).read_bytes())==read(HERE/'a.json')['frames'][key]['capture'],'Capture changed')
        rows={k:r for k,r in records(folder.parent/'pack',frame['area']).items() if eligible(r,frame['date'])}
        ids,z=(get_rgb(folder/(key+'-'+layer+'.png'),frame['sha256'][layer]) for layer in ['id','depth'])
        with np.load(cache/(key+'.npz')) as raw:
            expected,depth=raw['ids'],raw['mm']
        x,y=px
        local=offsets(frame,rows,x,y)
        check(local['0,0']['code']==expected[y,x] and local['0,0']['depth_mm']==depth[y,x],'Center conflict')
        result=out[key]=dict(pixel=[x,y],observed=[int(ids[y,x]),int(z[y,x])],predicted=local)
        if key.startswith('mn'):
            a,b=polygons(rows[104])[0],polygons(rows[135])[0]
            edge=a.intersection(b)
            check(edge.geom_type=='LineString','Expected shared wall line')
            eye,rot=basis(frame)
            points=(np.c_[edge.xy[0],edge.xy[1],[0,0]]-eye)@rot
            result['wall_x_px']=(360+points[:,0]/points[:,2]*360/math.tan(math.radians(27.5))).tolist()
            yy,xx=np.where((expected==104)&(ids!=104))
            result['bounds']=[int(v) for v in (xx.min(),yy.min(),xx.max(),yy.max())]
            result['replacement_counts']=dict(Counter(map(str,ids[yy,xx])))
    print(json.dumps(out,indent=2))
    (cache/'edges.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))

"""Trace expected terrain paint at pixel centers from site geometry and probe camera."""
from rails import HERE, TRACKS, read, pin, route_xy, Path, sys, json, np, Image, m


def support(pts,x,y):
    ds=np.full_like(x,np.inf)
    for start,end in zip(pts,pts[1:]):
        delta=end-start
        rx,ry=x-start[0],y-start[1]
        t=(rx*delta[0]+ry*delta[1])/(delta@delta)
        dx=rx-np.clip(t,0,1)*delta[0]
        dy=ry-np.clip(t,0,1)*delta[1]
        ds=np.minimum(ds,np.hypot(dx,dy))
    h=np.minimum(abs(ds-.9325),abs(ds-2.3675))
    def outside(a,b):
        return (x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1])<0
    return h,outside(pts[0],pts[1])|outside(pts[-1],pts[-2])


def audit(folder,tmp):
    origin=read(folder/'report.json')
    assert not origin['errors']
    result=dict(public=False,approved=False,report=pin(folder/'report.json'),sites={})
    baseline=read(HERE/'geometry.json')
    for cd,slug in [('bx','charlotte_st'),('bk','eastern_pkwy')]:
        r=origin['areas'][cd]
        w,s,e,n=rect=baseline['pilots'][slug]['rect']
        pts=route_xy(TRACKS[slug],rect)
        center=pts[5 if cd=='bx' else 0]
        assert np.linalg.norm(center-[r['x'],r['y']])<1.e-6 and r['width']==(260 if cd=='bx' else 300)
        spacing=r['width']/640
        x,y=np.meshgrid(center[0]+(np.arange(640)-319.5)*spacing,center[1]-(np.arange(480)-239.5)*spacing)
        head,cap=support(pts,x,y)
        limit=.055+spacing/np.sqrt(2)
        possible=head<=limit
        core=head<.055
        alt,_=support(pts+[20,0],x,y)
        ant,_=support(pts*[1,-1]+[0,n+s],x,y)
        site=result['sites'][cd]=dict(sample_m=spacing,outer_m=m(limit),plausible=int(possible.sum()),
                                              core=int(core.sum()),caps=int((cap&possible).sum()),cases={})
        def image(key):
            path=folder/(key+'.png')
            assert pin(path)==key
            return np.array(Image.open(path).convert('RGB'),dtype=int)
        for label,row in r['cases'].items():
            a,b=image(row['off']),image(row['on'])
            diff=np.abs(a-b).max(axis=2)
            changed=diff>0
            year,base,swipe,lens,mix,reset=row['params']
            uv_x=(x-w)/(e-w)
            uv_y=(y-s)/(n-s)
            comparison=np.hypot(uv_x-swipe,uv_y-.5)<=.19 if lens else uv_x>=swipe
            paint=bool(1900<=year<=1950 and base==1924 and mix and reset in ('','clock'))
            allowed=possible&(~comparison)&paint
            def count(values):
                return int(np.count_nonzero(values))
            item=dict(changed=count(changed),out_of_support=count(changed&~possible),
                       leaked=count(changed&comparison),forbidden=count(changed&~((~comparison)&paint)),caps=count(changed&cap),
                       body=count(changed&~cap),strong=count(diff>4),body_core=count(core&changed&~cap),
                       expected_core=count(core&allowed&~cap),peak=int(diff.max()))
            fringe=changed&~possible
            item['outside_mm']=m((head[fringe]-limit).max()*1000) if np.any(fringe) else 0
            item['outside_peak']=int(diff[fringe].max()) if np.any(fringe) else 0
            assert item['changed']==row['changed'] and item['leaked']==row['comparison']
            if label=='1924':
                item.update(plus20E=count(changed&(alt<=limit)),flippedNS=count(changed&(ant<=limit)))
                # Left pane is the original. Right emphasizes only nonzero RGB changes.
                marks=a.copy()
                marks[changed]=[255,208,8]
                marks[changed&cap]=[255,25,0]
                Image.fromarray(np.hstack([b,marks]).astype('uint8')).save(tmp/(cd+'-'+folder.parent.name+'.png'))
            site['cases'][label]=item
    return result


if __name__=='__main__':
    print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=2))

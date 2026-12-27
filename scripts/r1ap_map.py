"""Measure the outline on top of the actual map, including the pre-declared miss."""
from qa_r1ap_map import BX,BK,HOUSE,NEAR,ARCH,LIB,point,Path,Image,np
from r1an_audit import read,pin


def canvas(image):
    # Chromium rounds the fractional sidebar crop outward. Identify the one
    # enclosing CSS border row by color alone, without fitting the map scene.
    def trim(a,sizes):
        if len(a) in sizes:return a
        if len(a)-1 not in sizes:raise ValueError('Unexpected crop size')
        edge=np.all(a[[0,-1],8:-8,:3]==[38,50,77],axis=2).mean(axis=1)>.95
        if edge.tolist()==[True,False]:return a[1:]
        if edge.tolist()==[False,True]:return a[:-1]
        raise ValueError('Ambiguous border')
    return trim(trim(image,(193,)).swapaxes(0,1),(323,354)).swapaxes(0,1)


def outline(base,selected,position):
    high=(selected[:,:,:3]>=235).all(axis=2)
    if high.sum()<18 or (base[:,:,:3]>=235).all(axis=2).any():
        raise ValueError('Missing or pre-existing outline')
    y,x=np.where(high)
    left,top,right,bottom=map(int,(x.min(),y.min(),x.max(),y.max()))
    u,v=position
    if not (left-1<=u<=right+1 and top-1<=v<=bottom+1):
        raise ValueError('Outline misses the selected footprint')
    delta=np.abs(base.astype(int)-selected).max(2)>8
    outside=delta.copy()
    outside[max(0,top-6):bottom+7,max(0,left-6):right+7]=False
    if outside.any():
        raise ValueError('Unrelated map change')
    return dict(white=int(high.sum()),box=[left,top,right,bottom],changed=int(delta.sum()))


def measure(site,folder):
    data=read(folder/'report.json')
    events=data['events']
    mobile=data['mobile']
    if not data['passed'] or data['errors'] or data['requests']!=[BX,BK,BK,BX]:
        raise ValueError('Pilot transfer or browser failure')
    if data['index']!=pin(site/'index.html'):
        raise ValueError('Pilot mismatch')
    def rgb(name):
        p=folder/(name+'.png')
        if pin(p)!=events[name]['sha256']:raise ValueError('Changed image')
        with Image.open(p) as image:return canvas(np.asarray(image.convert('RGB')))
    def same(k,l):
        if events[k]['sha256']!=events[l]['sha256']:raise ValueError('Different maps '+k+' '+l)
    expectation={'near':NEAR,'house':HOUSE,'arch':ARCH,'arch-center':ARCH,'library':LIB}
    if not mobile:
        expectation['clicked']=NEAR
        same('clicked','near')
        same('frame-clear','initial')
    same('cleared','initial')
    same('returned','initial')
    stats={}
    for name,e in events.items():
        uid=expectation.get(name,'')
        if (uid!=e['inspector'] or uid!=e['picked'] or uid!=e['expected']
            or e['overflow'] or not (0<int(e['calls'].split('Calls: ')[1])<250)):
            raise ValueError('Incorrect selection or display '+name)
        for field in ('label','uid'):
            if e[field]!=('Selected · '+uid if uid else ''):raise ValueError('Stale label')
        if name=='failure':
            if e['map']!='error' or e['status']!='Unavailable':raise ValueError('Stale map')
        elif e['map']!='ready':raise ValueError('Unavailable map')
        if not uid:continue
        reference={'arch':'brooklyn','arch-center':'arch-open','library':'brooklyn'}.get(name,'initial')
        image=rgb(name)
        h,w=image.shape[:2]
        pos=point(site,uid,w,h)
        if pos!=e['xy']:raise ValueError('Wrong projection')
        stats[name]=outline(rgb(reference),image,pos)
    for a,b,year in [('withheld','eligible',1985),('arch-held','arch-open',1901)]:
        x,y=events[a]['xy']
        if events[a]['year']!=year or events[b]['year']!=year+1:
            raise ValueError('Wrong date')
        if rgb(a)[y,x].tolist()!=[11,17,32] or int(rgb(b)[y,x].max())<100:
            raise ValueError('Footprint leak or missing footprint')
    return stats

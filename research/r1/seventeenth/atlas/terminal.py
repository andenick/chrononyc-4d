"""Compare visible shaft and aperture intervals at native scale. Private context captures only."""
from poses import pose, PRIOR
from study import ROOT, readpass, read, sha, values, np, Path, FOCAL, json, sys


def interval(mask):
    x=np.flatnonzero(mask)
    return [int(x.min()),int(x.max())] if len(x) else None


def sample(folder,tag,pin):
    p=folder/'studies'/tag
    meta=read(p.with_suffix('.json'))
    assert sha(p.with_suffix('.json'))==pin
    for mode,digest in meta['sha256'].items():
        assert sha(p.with_name(tag+'-'+mode+'.png'))==digest
    assert meta['date']=='2024-07-01' and str(meta['alternative'])=='1017788'
    scene=read(folder/'pack/review/union_square/scene.json')
    ring=np.array(scene['records'][meta['focus']-1]['parts'][0][0])
    tangent=ring[14]-ring[13]
    span=np.linalg.norm(tangent)
    tangent/=span
    eye=np.array(meta['eye'])
    forward=meta['target']-eye
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1])
    right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    y,x=np.mgrid[:480,:720]
    rays=forward+((x[...,None]-359.5)*right+(239.5-y[...,None])*up)/FOCAL
    depth=readpass(p,'depth')/1000
    xyz=eye+depth[...,None]*rays
    mask=readpass(p,'id')==meta['focus']
    ink=readpass(p,'color')[:,:,0]
    delta=xyz[:,:,:2]-ring[13]
    u,v=delta@np.array([tangent[1],-tangent[0]]),delta@tangent
    z=xyz[:,:,2]
    radius=.76-.15*(z-1.26)/10.67
    shafts=[]
    for j in [7,5,3,1]:
        distance=np.hypot(u-1.11,v-span*j/8)
        min_r=radius*(1 if folder.name=='b' else .96)
        shafts.append(mask&(z>1.26)&(z<11.93)&(distance<radius+.015)&(distance>min_r-.015))
    bays=[]
    stats=[]
    for j in range(5):
        pitch=(37-3.069)/5
        center=3.069+pitch*(j+.5)
        # Exclude returns by keeping 4cm away from nominal side jamb lines.
        aperture=mask&(abs(u-center)<pitch/2-1.54)&(v>-.33)&(v<.17)&(ink<123)
        bays.append(aperture)
        if not aperture.any():
            stats.append(None)
            continue
        cols=interval(aperture.any(axis=0))
        c=sum(cols)//2
        op=interval(aperture[:,c])
        facade=interval(mask[:,c])
        stats.append(dict(cols=cols,probe_x=c,rows=op,wall=facade,z=values([z[aperture].min(),z[aperture].max()]),
                          frac=round((op[1]-op[0]+1)/(facade[1]-facade[0]+1),4)))
    levels={}
    for row in [290,300,310]:
        columns=[interval(m[row]) for m in shafts]
        light=[interval(m[row]) for m in bays]
        ratio=None
        if all(columns+light):
            ratio=round(float(np.ptp(np.mean(columns,axis=1))/np.ptp(np.mean(light,axis=1))),4)
        levels[str(row)]=dict(columns=columns,openings=light,ratio=ratio)
    seam=None
    if meta['key']=='bankcorner':
        seam=int((ink[200:280,348]<110).sum())
    return dict(pin=pin,camera=meta['eye'],visible=int(mask.sum()),slices=levels,bays=stats,old_seam_pixels=seam)


def run(q):
    out={}
    for rev in 'bcd':
        folder=q/rev
        app=read(folder/'run.json')
        assert app['app']==sha(folder/'pack/index.html')
        assert sha(folder/'pack/review/union_square/Wurts-XLI.jpg')==read(ROOT/'results.json')['results']['bankcorner']['photo_sha']
        assert app['plate']==sha(folder/'studies/Wurts.png')
        rows={name.rsplit('-',1)[-1]:sample(folder,name,pin) for name,pin in app['studies'].items() if name.startswith('mn-')}
        assert len(rows)==(4 if rev=='d' else 3)
        out[rev]=dict(app=app['app'],plate=app['plate'],rows=rows)
    obs=read(ROOT/'plate_heights.json')
    envelope=[]
    for x,a,b,c,d in obs['marks']:
        envelope.append(values([(c-b+t)/(d-a-t) for t in [-40,0,40]]))
    for row in out.values():
        for key in ['bankcorner','sensitivity']:
            if key not in row['rows']:
                continue
            apertures=row['rows'][key]['bays']
            row['rows'][key]['absolute_differences']=values([abs(bay['frac']-m[1]) for m,bay in zip(envelope,apertures)])
    new=read(q/'d/studies/mn-2024-07-01-sensitivity.json')
    assert new['target']==[63.2938,-55.0402,8.5] and new['eye']==[29,-55,1.65]
    assert [p.name for p in (q/'d/frames').glob('mn-*-sensitivity.json')]==['mn-2024-07-01-sensitivity.json']
    cam=dict(key='bankcorner',eye=new['eye'],target=new['target'],bin='1017788')
    warning=pose(cam,'union_square',q.parent,read(PRIOR/'measurements.json'),read(PRIOR/'receipts.json'))
    return dict(runs=out,plate_range=envelope,plate_marks_sha=sha(ROOT/'plate_heights.json'),
                sensitivity_ground=warning,criteria=sha(ROOT/'terminal_design.json'),accepted=False)


if __name__=='__main__':
    doc=run(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(doc,indent=2))
    else:
        assert doc==read(ROOT/'terminal.json')
        print('Manhattan elevation B/C/D controls reproduced.')

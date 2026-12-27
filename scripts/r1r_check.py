"""Compare captures across revisions. Identify near-zero world Z with GL readback."""
from qa_r1q_context import Path, json, sha, pixels, np, ArgumentParser
from r1r_section import read, E
from PIL import Image,ImageDraw

PASSES=('color','trace','map','id','depth')
MODES=('level','survey','level-study','survey-study')


def elevation(d,entry):
    inverse=np.linalg.inv(np.asarray(entry['matrix']).reshape((4,4),order='F'))
    proj=np.asarray(entry['projection']).reshape((4,4),order='F')
    h,w=d.shape
    y,x=np.ogrid[:h,:w]
    a,b,c,z=inverse[2]
    return z+d*(a*((x+.5)*2/w-1)/proj[0,0]+b*(1-(y+.5)*2/h)/proj[1,1]-c)


def measure(root,name):
    p=root/(name+'.json')
    r=read(p)
    f={k:p.with_name(p.stem+'-'+k+'.png') for k in PASSES}
    assert {k:sha(v) for k,v in f.items()}==r['sha256']
    i=pixels(f['id'].read_bytes())
    d=pixels(f['depth'].read_bytes())*.001
    mask=i==r['focus']
    assert r['focus']==r['center']==i[240,360] and not r['inside']
    z=elevation(d,r)
    # Background excluded. A near-zero reading may also be a wall edge.
    near=mask&(abs(z)<=.001)
    y,x=np.where(mask)
    info=dict(subject=len(x),base_band=int(near.sum()),center_m=round(float(d[240,360]),3),
              bounds=list(map(int,(x.min(),y.min(),x.max(),y.max()))),
              clipped=bool(min(x.min(),y.min(),719-x.max(),479-y.max())==0))
    return info,mask


def sheet(root,key,paths,out):
    board=Image.new('RGB',(1200,712),'#0c1f2e')
    pen=ImageDraw.Draw(board)
    for n,path in enumerate(paths):
        pen.text((5,n*178+1),key+' / '+path.parent.name+'      color      trace      clean      ID (false colors)      depth (near = bright)',fill='white')
        for j,k in enumerate(PASSES):
            p=root/path.with_name(path.name+'-'+k+'.png')
            im=Image.open(p).convert('RGB')
            if k=='id':
                i=pixels(p.read_bytes())
                im=Image.fromarray(np.stack([(i*q)%245 for q in (49,101,71)],-1).astype('uint8'))
            if k=='depth':
                d=pixels(p.read_bytes())*.001
                im=Image.fromarray(np.where(d>0,255/(1+d/50),0).astype('uint8'))
            im.thumbnail((238,158))
            board.paste(im,(j*240,178*n+18))
    board.save(out/(key+'.jpg'),quality=92)


def compare(root,prev,out):
    a=root/'a/grades'
    b=root/'b/grades'
    out.mkdir(parents=True,exist_ok=True)
    ar,br=[read(q/'run.json') for q in (a,b)]
    assert len(ar['captures'])==len(br['captures'])==36
    checks={}
    for key in read(E/'section/profile.json'):
        name,=[p.stem for p in (b/'level').glob('*-'+key+'.json')]
        paths=[Path(m)/name for m in MODES]
        sheet(b,key,paths,out)
        frames={}
        stats=checks[key]={}
        for path in paths:
            m=path.parent.name
            fn=str(path)+'.json'
            for folder,report in [(a,ar),(b,br)]:
                assert sha(folder/fn)==report['captures'][str(path)]
            old,new=read(a/fn),read(b/fn)
            for k,v in old['sha256'].items():
                assert sha(a/path.with_name(name+'-'+k+'.png'))==v
            info,frames[m]=measure(b,str(path))
            stats[m]=info
            changes=[k for k in PASSES if old['sha256'][k]!=new['sha256'][k]]
            assert all(k=='trace' for k in changes)
            info['revised']=changes
            if m.startswith('level') and key!='bxWalk':
                prior=read(prev/('studies' if m.endswith('study') else 'frames')/(name+'.json'))
                assert all(prior['sha256'][k]==new['sha256'][k] for k in PASSES if k!='trace')
            if m.startswith('survey'):
                info['silhouette_change']=int((frames[m]^frames[m.replace('survey','level')]).sum())
        print(key,[v['base_band'] for v in stats.values()],stats['survey-study']['silhouette_change'])
    (out/'metrics.json').write_text(json.dumps(checks,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for f in ('root','prev','out'):
        cli.add_argument(f,type=Path)
    args=cli.parse_args()
    compare(args.root,args.prev,args.out)

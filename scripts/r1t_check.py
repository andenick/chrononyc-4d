"""Verify GPU terrain readbacks against projected cells and the retained R1R controls."""
from qa_r1q_context import Path, json, pixels, sha, np, ArgumentParser
from r1r_section import E,read
from r1t_grid import ROOT
from PIL import Image,ImageDraw


def read_frame(root,ref,pin):
    path=root/(ref+'.json')
    assert sha(path)==pin
    info=read(path)
    files={k:path.with_name(path.stem+'-'+k+'.png') for k in info['sha256']}
    assert {k:sha(p) for k,p in files.items()}==info['sha256']
    i,d,c=[pixels(files[k].read_bytes()) for k in ('id','depth','color')]
    return info,i,d,c


def terrain_error(e,ids,depth,grid,base):
    j,i=np.where(ids>=10000)
    if not len(i):
        return dict(max_mm=None,edge_mm=None)
    view=np.array(e['matrix']).reshape(4,4,order='F')
    inv=np.linalg.inv(view)
    proj=np.array(e['projection']).reshape(4,4,order='F')
    z=depth[j,i]*.001
    q=np.column_stack(((2*(i+.5)/720-1)*z/proj[0,0],(1-2*(j+.5)/480)*z/proj[1,1],-z,np.ones(len(z))))
    world=q@inv.T
    g=np.asarray(grid)[ids[j,i]-10000]
    u=(world[:,0]-g[:,0]+1)/2
    v=(world[:,1]-g[:,1]+1)/2
    # The diagonal joins lower left and upper right, with x forward, y camera left.
    z00,z10,z11,z01=g[:,2:6].T
    estimate=z00*(1-np.maximum(u,v))+z11*np.minimum(u,v)+z10*np.maximum(u-v,0)+z01*np.maximum(v-u,0)
    err=np.abs(estimate-1000*(base+world[:,2]))
    edge=2000*max(0,-u.min(),-v.min(),u.max()-1,v.max()-1)
    return dict(max_mm=round(float(err.max()),4),p99_mm=round(float(np.quantile(err,.99)),4),
                edge_mm=round(float(edge),4))


def check(old,trial,grid,base):
    ref,i0,d0,c0=old
    e,i,d,c=trial
    assert all(e[k]==ref[k] for k in ['matrix','projection','eye','target','focus','center','rows','alternative','key'])
    assert e['sha256']['map']==ref['sha256']['map']
    ground=i>=10000
    assert e['terrain']==len(grid)
    assert not np.any((~ground)&((i!=i0)|(d!=d0)|(c!=c0)))
    assert not np.any(ground&(d0>0)&(d>d0))
    return dict(px=int(ground.sum()),visible=len(np.unique(i[ground])),
                covered_target=int((ground&(i0==e['focus'])).sum()),
                covered_other=int((ground&(i0!=e['focus'])&(i0>0)).sum()),
                **terrain_error(e,i,d,grid,base))


def run(src,previous,out):
    out.mkdir(parents=True,exist_ok=True)
    old=read(E/'section/b.json')['captures']
    profiles=read(E/'section/profile.json')
    results={}
    for stage in ('a','b','c','d'):
        root=src/stage/'terrain'
        report=read(root/'run.json')
        assert sha(src/stage/'pack/index.html')==report['app']
        assert len(report['captures'])==len(report['picked'])==18 and not report['errors']
        grids=read(ROOT/(('c' if stage=='d' else stage)+'.json'))
        for ref,pin in report['captures'].items():
            key=ref.split('-')[-1]
            control=read_frame(previous,ref,old[ref])
            trial=read_frame(root,ref,pin)
            r=check(control,trial,grids[trial[0]['area']],profiles[key]['base'])
            if stage=='d':
                c=read_frame(src/'c/terrain',ref,read(src/'c/terrain/run.json')['captures'][ref])
                r['changed']=[int((x!=y).sum()) for x,y in zip(c[1:],trial[1:])]
                assert r['edge_mm']<=20 and r['max_mm']<=5
                assert all(c[0]['sha256'][k]==trial[0]['sha256'][k] for k in ('trace','map'))
            print(stage,ref,r,flush=True)
            results.setdefault(ref,{})[stage]=r
    (out/'metrics.json').write_text(json.dumps(results,indent=2)+'\n')
    for key in profiles:
        board=Image.new('RGB',(1200,1110),'#081c27')
        pen=ImageDraw.Draw(board)
        for k,mode in enumerate(['survey','survey-study']):
            path,=(src/'d/terrain'/mode).glob('*-'+key+'.json')
            for j,folder in enumerate([previous,src/'a/terrain',src/'b/terrain',src/'c/terrain',src/'d/terrain']):
                im=Image.open(folder/mode/(path.stem+'-color.png')).convert('RGB')
                im.thumbnail((238,158))
                board.paste(im,(240*j,180*k+20))
                pen.text((240*j+3,180*k),key+'  '+mode+'  /  '+['no ground','A  partial','B  contained','C  wider','D  bounded rays'][j],fill='white')
            for idx,stage in enumerate(['a','b','c','d']):
                img=src/stage/'terrain'/mode
                for m,part in enumerate(('trace','map','id','depth')):
                    file=img/(path.stem+'-'+part+'.png')
                    image=Image.open(file).convert('RGB')
                    if part=='id':
                        a=pixels(file.read_bytes())
                        image=Image.fromarray(np.stack([(a*q)%245 for q in (49,101,71)],-1).astype('uint8'))
                    if part=='depth':
                        d=pixels(file.read_bytes())*.001
                        image=Image.fromarray(np.where(d>0,255/(1+d/30),0).astype('uint8'))
                    image.thumbnail((148,98))
                    board.paste(image,(150*(4*k+m),360+100*idx))
        strip=Image.open(path.parent/(key+'-grid.png')).convert('RGB')
        strip.thumbnail((1190,360))
        board.paste(strip,((1200-strip.width)//2,762))
        board.save(out/(key+'.jpg'),quality=95)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ('src','previous','out'):
        cli.add_argument(key,type=Path)
    args=cli.parse_args()
    run(args.src,args.previous,args.out)

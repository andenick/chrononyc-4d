"""Retain all study-frame occlusions of pre-existing surfaces, including tiny ones."""
from r1s_check import read_frame,read,Path,ROOT,E,np,Image,ArgumentParser


def audit(root,previous,out):
    ref=read(E/'section/b.json')['captures']
    out.mkdir(parents=True,exist_ok=True)
    for stage in ['a','b']:
        run=root/stage/'terrain'
        grids=read(ROOT/(stage+'.json'))
        for path,pin in read(run/'run.json')['captures'].items():
            old,i0,d0,_=read_frame(previous,path,ref[path])
            e,i,d,_=read_frame(run,path,pin)
            mask=(i0>0)&(i>=10000)
            if not mask.any():
                continue
            y,x=np.where(mask)
            delta=d0[mask].astype(float)-d[mask]
            key=e['key']
            cells=np.array(grids[key])[np.unique(i[mask])-10000,:2].tolist()
            print(stage,path,len(x),[x.min().item(),y.min().item(),x.max().item(),y.max().item()],
                  int(delta.min()),int(delta.max()),cells)
            area=(max(0,x.min()-15),max(0,y.min()-20),min(720,x.max()+16),min(480,y.max()+21))
            img=Image.open(run/(path+'-color.png')).convert('RGB')
            arr=np.array(img)
            arr[mask]=[255,31,119]
            for mode,im in [('raw',img),('mask',Image.fromarray(arr))]:
                crop=im.crop(area)
                crop.resize((crop.width*3,crop.height*3),Image.Resampling.NEAREST).save(
                    out/(stage+'-'+path.replace('/','-')+'-'+mode+'.png'))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ['root','previous','out']:
        cli.add_argument(k,type=Path)
    a=cli.parse_args()
    audit(a.root,a.previous,a.out)

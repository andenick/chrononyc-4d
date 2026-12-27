"""Packet plan for Warren, Stranahan, Slocum and fixed displaced disks."""
from locate import *
from io import BytesIO
import laspy
old=scratch/'r1j-pilots'
prior={r['key']:r for r in read(r1/'tenth/pilots/receipts.json')}
keys=['1648','1509','1454']
to_utm=Transformer.from_crs(4326,6347,always_xy=True).transform
win=[np.array(to_utm(*lnglat(points[k]))) for k in keys]
def path(key):return (old/key if key in prior else src/key)
def node(key):
    p=path(key)
    if key in prior:assert sha(p)==prior[key]['sha256']
    return read(p)
def plan(layer):
    bounds=node('EPT'+layer)['bounds']
    todo=['0-0-0-0']
    for idx in todo:
        key='H'+layer+('_'+idx if idx!='0-0-0-0' else '')
        for k,n in node(key).items():
            z,i,j,h=map(int,k.split('-'))
            r=(bounds[3]-bounds[0])/2**z
            x,y,a=bounds[0]+i*r,bounds[1]+j*r,bounds[2]+h*r
            if a>115 or a+r<=-3 or not any(x<=u+16 and x+r>u-16 and y<=v+10 and y+r>v-10 for u,v in win):continue
            if n==-1:todo.append(k)
            elif n>0:yield 'L'+layer+'_'+k,n

def cloud(layer):
    parts=[]
    for key,n in plan(layer):
        p=path(key)
        if key in prior:assert sha(p)==prior[key]['sha256']
        data=laspy.read(BytesIO(p.read_bytes()))
        assert len(data.points)==n
        keep=(data.withheld==0)&(data.z>=-3)&(data.z<=115)
        xy=local(np.array(utm(data.x[keep],data.y[keep])).T)
        parts.append(np.column_stack([xy,data.z[keep],data.classification[keep],data.return_number[keep]]))
    return np.concatenate(parts)
if __name__=='__main__':
    for layer in ['9306','4920']:
        jobs=dict(plan(layer))
        print(layer,len(jobs),[(k,n)for k,n in jobs.items()if k not in prior])

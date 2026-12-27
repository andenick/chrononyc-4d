"""Supplementary subject and material checks on raw uncompressed studio buffers."""
from models import *


def bronze(root,case):
    bn,date,view=case.split('-',1)[0],case[8:18],case[19:]
    if bn!='3347227' or date<'1901-01-01':return np.zeros((640,960),bool)
    slug='eastern_pkwy'
    d=read(root/'review'/slug/'scene.json')
    g=model(root,d,date,{})
    row=uid(d,bn)
    study=row['studies'][-1]
    assert study['year']==1901
    raw=(root/study['path']).read_bytes()
    doc=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
    keys=[]
    for mesh in doc['meshes'][0]['primitives']:
        bronze=doc['materials'][mesh['material']]['name']=='mat_oxidized_statuary_bronze_verdigris'
        keys.extend([row['id'] if bronze else 'other']*(doc['accessors'][mesh['indices']]['count']//3))
    assert len(keys)==g.ids.count(row['id'])
    ids=iter(keys)
    g.ids=[next(ids) if k==row['id'] else k for k in g.ids]
    return project(SimpleNamespace(model=g,d=d),view_pose(slug,bn,view,'c'),
                   view in ('study','recipeTilt'),960)[1]


def compare(folder,root=None):
    states=read(folder/'result.json')
    rows={}
    for area in states['areas'].values():
        for case,t in area['trials'].items():
            color=folder/(case+'-color.png')
            binary=folder/(case+'-all.png')
            assert digest(binary)==t['all']['digest']
            b,g,r=cv2.split(cv2.imread(str(color)).astype(np.int16))
            mask=cv2.imread(str(binary),0)>127
            # Distinct warm target. Inspect both candidate and counterexample fractions.
            kernel=np.ones((5,5),np.uint8)
            pos=cv2.erode(mask.astype('uint8'),kernel).astype(bool)
            neg=cv2.erode((~mask).astype('uint8'),kernel).astype(bool)
            warm=(r>g+4)&(g>b+4)
            rows[case]=dict(sha256=digest(color),subject_cores=int(pos.sum()),context_cores=int(neg.sum()),
                            missed=int((pos&~warm).sum()),extra=int((neg&warm).sum()))
            if root:
                metal=bronze(root,case)
                green=(g>r+15)&(b>r+15)
                bronze_core=cv2.erode(metal.astype('uint8'),kernel).astype(bool)&pos
                stone_core=cv2.erode((~metal).astype('uint8'),kernel).astype(bool)&pos
                rows[case].update(bronze=int(bronze_core.sum()),stone=int(stone_core.sum()),
                    bronze_missed=int((bronze_core&~green).sum()),stone_missed=int((stone_core&~warm).sum()),
                    cool_background=int((green&neg).sum()),cool_stone=int((green&stone_core).sum()))
    assert len(rows)==81
    return dict(app=states['app'],frames=rows)


if __name__=='__main__':
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2))

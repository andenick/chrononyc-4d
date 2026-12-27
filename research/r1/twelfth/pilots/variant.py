"""Build one opt-in, private southern support experiment. Never overwrite a GLB."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from chrononyc import hero_landmarks_lod3 as arch

BASE = '17404a79808db996e54a372bcf6c8243ce8fd8b0334c28dcc207c154d37e8519'
SITE = dict(offset_xz=(-118.79,55.941),yaw_rad=.125,study_year=1901)
ROOT = Path(__file__).resolve().parents[4]
LABEL = 'Raised side groups · 1905 comparison'
SPRING = 9.906
TOP = 16.4


class Raised(arch.GlbMeshBuilder):
    """Preserve the base mesh. Add a stepped support beneath each raised group."""
    changed = 0

    def support(self, x):
        def block(half, front, lo, hi):
            super(Raised,self).add_box(x-half,x+half,6.08,front,lo,hi,3,3,
                                       win_style=0,material_id=arch.MAT_GRANITE)
        block(1.94,8.50,3.60,3.96)
        block(1.68,8.16,3.96,8.95)
        # Engaged vertical members. Profiles and divisions are deliberately schematic.
        for side in (-1,1):
            mid=x+side*1.41
            for a,b,width,projection in [(3.96,4.25,.34,8.44),(4.25,8.56,.22,8.36),
                                         (8.56,8.95,.34,8.44)]:
                super().add_box(mid-width,mid+width,8.10,projection,a,b,3,3,
                                win_style=0,material_id=arch.MAT_GRANITE)
        block(1.95,8.54,8.95,9.29)
        block(2.15,8.82,9.29,9.57)
        block(1.79,8.47,9.57,SPRING)

    def add_box(self,xmin,xmax,zmin,zmax,y0,y1,*args,**kwargs):
        if kwargs.get('material_id')==arch.MAT_VERDIGRIS and y0<20:
            mid=(xmin+xmax)/2
            assert abs(abs(mid)-9.6)<1e-6 and zmin>6 and (y0,y1) in [(3.6,8.8),(8.8,11.4)]
            def raise_y(y):
                return SPRING+(y-3.6)*(TOP-SPRING)/(11.4-3.6)
            y0,y1=raise_y(y0),raise_y(y1)
            args=(3,3,*args[2:])
            self.changed+=1
        super().add_box(xmin,xmax,zmin,zmax,y0,y1,*args,**kwargs)

    def write_glb(self,path,material_id,extras,**kwargs):
        assert self.changed==4
        for x in (-9.6,9.6):
            self.support(x)
        extras["triangles"]=self.triangle_count
        extras.update(alternate_study=LABEL, comparison_only=True, source_publication=1905,
                      uncertainty='Height, supports and view are estimates. Existing roof direction retained.')
        return super().write_glb(path,material_id,extras,**kwargs)


def extract(raw):
    assert raw[:4]==b'glTF'
    length=struct.unpack_from('<I',raw,12)[0]
    js=json.loads(raw[20:20+length])
    extras=js['asset']['extras']
    for key in ['public','historical_approval','allow_shader_windows']:
        assert extras[key] is False
    assert extras['fenestration_style']==0 and extras['study_year']==1901
    def array(i):
        a=js['accessors'][i]
        v=js['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,dtype={5126:'<f4',5123:'<u2'}[a['componentType']],
                             count=v['byteLength']//{5126:4,5123:2}[a['componentType']],
                             offset=length+28+v['byteOffset']).reshape(a['count'],-1)
    buckets={}
    triangles=0
    for p in js['meshes'][0]['primitives']:
        fields={k:array(i) for k,i in p['attributes'].items()}
        fields['indices']=array(p['indices']).ravel()
        assert fields['indices'].max()<len(fields['POSITION'])
        assert not np.any(fields['COLOR_1'][:,3])
        assert np.isfinite(fields['POSITION']).all()
        triangles+=len(fields['indices'])//3
        buckets[js['materials'][p['material']]['name']]=fields
    assert triangles==extras['triangles']
    return extras,buckets


def build(original,output):
    if output.resolve().is_relative_to(ROOT) or output.exists():
        raise ValueError('Choose a new external private path.')
    raw=original.read_bytes()
    if sha256(raw).hexdigest()!=BASE:
        raise ValueError('Wrong 1901 input')
    with TemporaryDirectory(dir=output.parent) as temp:
        test=Path(temp)/'test.glb'
        arch.build_soldiers_sailors_arch_lod3(test,**SITE)
        assert test.read_bytes()==raw
        # Scope the builder substitution to this process and single local call.
        with patch.object(arch,'GlbMeshBuilder',Raised):
            arch.build_soldiers_sailors_arch_lod3(test,**SITE)
        trial=test.read_bytes()
    old,a=extract(raw)
    new,b=extract(trial)
    assert a.keys()==b.keys()
    for name,fields in a.items():
        for key,arr in fields.items():
            out=b[name][key]
            if name==arch.MAT_VERDIGRIS:
                if key=='indices':
                    assert np.array_equal(arr,out)
                else:
                    mask=fields['POSITION'][:,1]<20
                    assert mask.sum()==80 and np.array_equal(arr[~mask],out[~mask])
                    if key=='POSITION':
                        assert np.array_equal(arr[:,[0,2]],out[:,[0,2]])
                        assert np.allclose([out[mask,1].min(),out[mask,1].max()],[SPRING,TOP])
                continue
            assert np.array_equal(arr,out[:len(arr)])
            if name!=arch.MAT_GRANITE:
                assert arr.shape==out.shape
    assert original.read_bytes()==raw
    with output.open('xb') as f:
        f.write(trial)
    print(json.dumps(dict(original=BASE,variant=sha256(trial).hexdigest(),
                          original_triangles=old['triangles'],triangles=new['triangles'],
                          window_alpha_nonzero=0,changed_bronze_vertices=80,
                          lower=SPRING,upper=TOP,public=False,accepted=False),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.original,args.output)

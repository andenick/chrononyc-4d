"""Package a private, reversible count study. Require a byte-identical control."""
from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path

from chrononyc.hero_landmarks_lod3 import build_soldiers_sailors_arch_lod3
from r1_pilots_bounds import arrays

CONTROL='b57ff7241e6c48a2d40e576eef0a7d9a6f3872f949416f1cd7011865b4d29b48'


def package(control, out):
    base=control.read_bytes()
    if sha256(base).hexdigest()!=CONTROL:
        raise ValueError('Unexpected 1892 control')
    with TemporaryDirectory() as work:
        for alternate in (False,True):
            path=Path(work)/f'{alternate}.glb'
            build_soldiers_sailors_arch_lod3(path,offset_xz=(-118.79,55.941),
                                             study_year=1892,pier_study=alternate)
            data=path.read_bytes()
            if (base==data)==alternate:
                raise ValueError('Pier control drift or duplicate')
            buffers=list(arrays(data))
            if not buffers or any((color[:,3]!=0).any() for _,_,color in buffers):
                raise ValueError('Arch window lock violated')
    digest=sha256(data).hexdigest()
    file=digest+'.glb'
    (out/file).write_bytes(data)
    return dict(path='review/archive/'+file,sha256=digest)

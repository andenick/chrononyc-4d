"""Replay the original image metrics from read-only captures and a default viewer tree."""
from pathlib import Path
import subprocess,sys
from r1y_cases import pin,read
from r1aa_compare import compare

D=Path(__file__).resolve().parents[1]/'research/r1/twentyseventh'

def replay(site,trials,out):
    out.mkdir(parents=True,exist_ok=True)
    for version in ('a','c'):
        # Recreate inputs to the numerical scorer only. Do not serve this stub.
        stub=out/version/'full'
        stub.mkdir(parents=True)
        source=trials/version
        files=read(source/'integrity/full.json')['files']
        html=source/'full/index.html'
        assert pin(html)==files['index.html']
        (stub/'index.html').write_bytes(html.read_bytes())
        for sub in ('maps','terrain','orthos'):
            for k,v in files.items():
                if k.startswith(sub+'/'):assert pin(site/k)==v
            (stub/sub).symlink_to(site/sub,target_is_directory=True)
        for stage in (('delay','matrix','lens','both','controls','winter') if version=='a' else ('reserve',)):
            folder=source/stage
            (stub.parent/stage).symlink_to(folder,target_is_directory=True)
            if stage=='delay':continue
            target=out/(stage+'.csv')
            status=subprocess.run([sys.executable,str(Path(__file__).with_name('r1z_ground.py')),stub,folder,target]).returncode
            assert status==int(stage in ('matrix','winter','reserve'))
            assert target.read_bytes()==(D/target.name).read_bytes()
            print('Reproduced',stage,flush=True)
    compare(out,trials/'prior',out/'repeats.json')
    assert read(out/'repeats.json')==read(D/'repeats.json')
    print('Reproduced capture stability and all recorded losses')

if __name__=='__main__':replay(*(Path(x).resolve() for x in sys.argv[1:]))

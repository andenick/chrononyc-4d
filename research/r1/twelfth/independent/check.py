"""Verify the committed measurement chain with Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent

def read(file):
    return json.loads((HERE/file).read_bytes())


def check(view):
    poses=read('poses.json')
    rejected=read('rejected.json')
    designed=read('design.json')['recipes']
    assert set(poses)==set(rejected)==set(designed)
    assert sha256((HERE/'poses.json').read_bytes()).hexdigest()=='675941c87283afc959972954acb3a596920cffc0453998392271f20a9e086820'
    assert sha256((HERE/'rejected.json').read_bytes()).hexdigest()=='e898b18d6d39b56503a1127c1e549088362eb9c606437dba2fd426baa5f06bc0'
    app=json.loads(view.read_text())
    versions={read('first.json')['app']:'-a',read('b.json')['app']:'',read('final.json')['app']:'-c'}
    suffix=versions[app['app']]
    predictions=read('predictions'+suffix+'.json')
    assert not predictions['accepted']
    assert predictions['plan']==sha256((HERE/'render-plan.json').read_bytes()).hexdigest()
    assert predictions['inputs']==read('../street/design.json')['source']
    measures=read('measures.json')
    controls=read('recipes.json')
    for slug,group in designed.items():
        assert len(group)==2
        assert list(group)==[q['bin'] for q in poses[slug]]==[q['bin'] for q in rejected[slug]]
        assert controls[slug]==[item['pose'] for item in measures[slug]['rows'][2:]]
        for q,r in zip(poses[slug],measures[slug]['rows'][:2]):
            assert r['pose']==q and q['eye'][2]==q['target'][2]==1.65
            assert r['surface'] in ('sidewalk','plaza') and q['studyZ']>1.65
            assert r['nearest_mass_m']>2 and r['study']['target_fraction']>.1
        for r in measures[slug]['rows'][2:]:
            _,bearing,radius=group[r['pose']['bin']]
            assert abs(math.remainder(r['bearing']-bearing,360))<.0001
            assert abs(r['distance_m']-radius)<.0001
    assert not app['errors'] and set(app['areas'])==set(poses)
    trials=predictions['trials']
    rows=[]
    assert len(trials)==81 and sum(len(a['trials']) for a in app['areas'].values())==81
    for key,expected in trials.items():
        result=app['areas'][expected['slug']]['trials'][key]
        assert set(result)=={'all','solo'}
        for mode,m in result.items():
            assert m['passed'] and m['present']==expected['available']
            assert m['predicted']==expected[mode]['pixels']
            assert m['max_px']<=1<m['half_metre_px']
            assert m['interior']==0 and m['iou']>=.99
            if not m['predicted']:
                assert not m['observed']
            elif m['predicted']<960*640:
                assert m['shifted_iou']<m['iou']
            rows.append(m)
    assert sum(bool(m['observed']) for m in rows)==134
    assert sum(not m['present'] for m in rows)==24
    assert sum(m['observed']==614400 for m in rows)==8
    if suffix!='-a':
        colors=read('colors'+suffix+'.json')
        variants=read('variants'+suffix+'.json')
        assert app['app']==colors['app']==variants['app'] and not variants['errors']
        frames=colors['frames']
        assert set(frames)==set(trials)
        for key,frame in frames.items():
            assert len(frame['sha256'])==64 and frame['extra']==0
            if suffix=='-c':
                assert frame['stone_missed']==frame['bronze_missed']==frame['cool_stone']==0
                assert frame['bronze']+frame['stone']<=frame['subject_cores']
                assert not frame['bronze'] or (key.startswith('3347227-') and key[8:12]>='1901')
            else:assert frame['missed']==0
            mask=app['areas'][trials[key]['slug']]['trials'][key]['all']
            assert frame['subject_cores']<=mask['observed']<=614400-frame['context_cores']
        assert set(variants['areas'])=={'eastern_pkwy','union_square'}
        for slug,r in variants['areas'].items():
            assert app['areas'][slug]['scene']==r['scene'] and r['predicted_mask_change']>0
            x,y,z=r['color_digests']
            assert x==z and x!=y and r['reverted'] and r['change_total']>=r['change_8']>0
            assert r['mask_check']['iou']>=.99 and r['mask_check']['interior']==0
        print('Color cores',*[sum(f[k] for f in frames.values()) for k in ('subject_cores','context_cores')])
    print('Checked',app['app'],len(rows),'masks')
    print('Min IoU',min(m['iou'] for m in rows),'max projection px',max(m['max_px'] for m in rows))
    print('Empty masks',sum(not m['observed'] for m in rows),'nonuniform',sum(0<m['observed']<614400 for m in rows))
    print('4 px shift below .99',sum(m['shifted_iou']<.99 for m in rows))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('result',nargs='?',type=Path)
    path=p.parse_args().result
    for view in [path] if path else [HERE/f for f in ('first.json','b.json','final.json')]:
        check(view)

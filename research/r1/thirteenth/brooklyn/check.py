"""Audit stored independent Brooklyn evidence without opening private files."""
from pathlib import Path
import json
from hashlib import sha256
H=Path(__file__).resolve().parent
read=lambda n:json.loads((H/n).read_bytes())
assert sha256((H/'design.json').read_bytes()).hexdigest()=='71cc641ebcfb8f5aa1ffe46f107aacc4a4e1bc58038631fc0566348d9f8cba4b'
q=read('results.json')
assert not q['accepted'] and not q['public']
for key in ('design','marks','bases','ends'):
    assert q[key]==sha256((H/(key+'.json')).read_bytes()).hexdigest()
for layer,need in [('9306',[111,78,117,88]),('4920',[36,36,33,33])]:
    s=q['surveys'][layer]
    assert [s['sites'][name][side]['ground']['0.5'] for name in ('study','released') for side in ('west','east')]==need
    for side in ('west','east'):
        assert not s['sites']['ends'][side]['ground']['0']
        assert s['sites']['study'][side]['depth']>1.8
    assert s['inv_core']>0 and not s['approved']
    assert s['shadow']['inferred_sun'] is False
assert len(q['images'])==4 and all(f['direct_controls']==0 for f in q['images'].values())
assert [k for k,f in q['images'].items() if f['tip']]==['1924','1996']
assert all(m['clear'] and not m['undersides'] for m in q['meshes'].values())
assert q['meshes']['raised']['areas'][:2]==q['meshes']['study']['areas'][:2]
assert q['meshes']['raised']['areas'][2]!=q['meshes']['study']['areas'][2]
print('Independent Arch receipt verified. No registered base, historical validation or release.')
other=read('alternative.json')
assert not other['approved'] and other['plan']==sha256((H/'alternative-plan.json').read_bytes()).hexdigest()
assert all(v['shifted'][1]==0 for v in other['models']['9306']['ends'].values())
assert [r[0] for r in read('browser-a.json')['blockers']]==['m-profile']*4
for file in ('browser-b.json','browser-c.json'):
    v=read(file)
    assert not v['errors']
    assert v['design']==sha256((H/'view-plan.json').read_bytes()).hexdigest()
    assert [r[0] for r in v['blockers']]==['m-cloud']*4
    assert all(r[-1]=='m-'+k for k,r in [*v['narrow'].items(),*v['rects'].items()])
    assert len(v['photos'])==4 and len(v['profiles'])==8 and len(v['plan'])==6
    for r in v['profiles'].values():
        assert r['samples'][0]==r['samples'][1] and r['iou']>.99>r['wrong']
        assert abs(r['visible_top_px']-r['height_px'])<2
        assert r['dash'][0]>=30
    for r in v['plan'].values():
        assert r['points']['uncovered'][0]==r['points']['uncovered'][1]
        for side in ['west','east']:
            assert r[side]['near'][0]==r[side]['near'][1]
            assert r[side]['shift'][0]<r[side]['near'][0]*.10
    for error,left,right in v['photos'].values():assert error<1<min(left,right)
    for layer,info in v['packet'].items():
        for name,bases in info['counts'].items():
            for side,counts in bases.items():
                assert q['surveys'][layer]['sites'][name][side]['ground']['0.5']==counts[1]
    print(file,'OK')
assert len(v['frames'])==30
for layer,n in [('9306',1383),('4920',443)]:
    assert v['drum'][layer]['0']['n']==n
    assert v['drum'][layer]['0']['max']<16

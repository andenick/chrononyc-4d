import numpy as np
from check_map import energy, locate, shift, registration


def test_signed_axes():
    rng=np.random.default_rng(120)
    a=energy(rng.normal(size=(320,320)))
    for dx,dy in [(0,0),(12,7),(-9,-11),(32,-31)]:
        result=locate(a,shift(a,dx,dy))
        assert result['offset']==[dx,dy] and result['score']>.999
        assert result['boundary']==(dx==32)


def test_holes_and_alias():
    blank=np.zeros((320,320))
    assert locate(blank,blank)['offset'] is None
    a=np.tile(np.eye(12),(27,27))[:320,:320]
    found=locate(a,a)
    assert found['margin']<.05 and 'repetition' in registration(a,a,[1,1])['reject']


def test_contrast():
    rng=np.random.default_rng(121)
    g=energy(rng.normal(size=(320,320)))
    assert locate(g,2*g+7)['score']>.999


def test_transfer_and_neatlines():
    from check_map import SLUGS, HERE, read, pin
    a=read(HERE/'comparison.json')
    b=read(HERE/'wide.json')
    asserted=read(HERE.parent/'maps/b.json')
    assert not (a['approved'] or a['public'] or b['accepted'] or b['public'])
    assert set(a['areas'])==set(b['areas'])==set(SLUGS)
    assert pin(HERE/'design.json')==a['design']
    for slug in SLUGS:
        row=a['areas'][slug]
        assert row['images']['early']['sha256']==asserted[slug]['early']['sha256']
        assert b['areas'][slug]['sha256']==asserted[slug]['context']['sha256']
        for section,n in [(row['transfer'],33124),(b['areas'][slug]['wide'],46225)]:
            assert section['clearance_m']>0 and section['alpha_incomplete']==0 and section['samples']==n
            checks=section['challenges']
            assert len(checks)==6 and checks['(0, 0)']['max']==0
            assert all(v['mae']>20 for k,v in checks.items() if k!='(0, 0)')
        assert 11<b['stress'][slug]['min_m']<=b['stress'][slug]['max_m']<12


def test_do_not_promote_rejected_matching():
    from check_map import SLUGS, HERE, read
    a=read(HERE/'comparison.json')
    for i,slug in enumerate(SLUGS):
        row=a['areas'][slug]
        assert row['other']==SLUGS[(i+1)%4]
        assert set(row['controls'])=={'early','1947','2024'}
        for controls in row['controls'].values():
            assert [entry['offset'] for entry in controls]==[[0,0],[12,7],[-9,-11]]
        assert len(row['diagnostics'])==3
        for trial in row['diagnostics'].values():
            assert set(trial)=={'direct','mirror','other'}
            direct=trial['direct']
            assert direct['score']<.30 and direct['margin']<.05 and direct['spread_samples']>8
            assert set(direct['reject'])>={'low_peak','repetition','quadrant_disagreement'}

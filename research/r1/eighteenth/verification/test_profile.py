"""Analytic grade and support checks, plus offline checks of frozen survey summaries."""
from profile4920 import *

def test_circle():
    pts=np.array([[1,0,9],[0,1,9],[-1,0,9],[0,-1,9],[1,1,9],[-1,-1,9],[1.5,0,9],[1.51,0,0.]])
    observed=circle(pts,np.zeros(2),1.5)
    assert observed['n']==7 and observed['ok'] and observed['q']==4
    assert not circle(pts[:5],np.zeros(2),1.5)['ok']
    assert not circle(pts[:0],np.zeros(2),1.5)['ok']
    pts[0,2]=14
    assert not circle(pts,np.zeros(2),1.5)['ok']


def test_axes():
    p=dict(eye=[0,0,1.65],target=[14.4,0,4])
    x=np.arange(-2,16,.25)
    pts=np.array([[u,v,10+.01*u+.02*v] for u in x for v in np.arange(-3,3.1,.25)])
    v=profile(p,pts)
    assert len(v['stations'])==6 and v['stations'][0]['center']['n']==72
    assert v['stations'][0]['left']['n']==64
    assert v['stations'][0]['left']['median']>v['stations'][0]['right']['median']
    assert v['rise']>0 and v['reference']>v['eye']['median']
    assert profile(p,pts+[0,0,10])['rise']==v['rise']
    assert profile(p,pts*[1,1,-1])['rise']==-v['rise']
    assert profile(p,pts[:0])['rise'] is None


def test_source():
    assert not matches('4920','https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/9306/ept.json')
    assert not matches('9306','https://example.invalid/entwine/geoid18/9306/ept.json')


def test_locked_sources():
    report = read(HERE/'comparison.json')
    assert pin(HERE/'4920.json') == '63e91167ea1282f0dc3b1e2576bd7535a6d463684cc9d0eed59e6126df328346'
    for name, digest in report['controls'].items():
        assert digest == pin(HERE/(name+'.json'))
    for flight in ('4920', '9306'):
        data = read(HERE/(flight+'.json'))
        assert data['flight'] == flight and not data['missing']
        assert data['design'] == pin(HERE/'design.json')
        assert data['extension'] == pin(HERE/'extension.json')
        assert all(matches(flight,s['url']) for s in data['sources'].values())
        assert all(v['complete'] for v in report['extra'][flight]['rings'].values())


def test_app_support():
    # Every earlier observation shown in B must meet the original support test.
    old = read(HERE/'4920.json')['locations']
    labels = read(HERE.parent/'section/earlier.json')
    tests = read(HERE/'comparison.json')['sites']
    assert old.keys() == labels.keys() == tests.keys() and len(old) == 9
    assert {k for k,s in old.items() if not s['eye']['ok']} == {'bankfront','bkWing'}
    for k, v in old.items():
        assert labels[k]['n'] == v['eye']['n']
        assert labels[k]['eye'] == (v['eye']['median'] if v['eye']['ok'] else None)
        for row, shown, sample in zip(v['stations'], labels[k]['grade'], tests[k]['samples'], strict=True):
            accepted = sample['before'] and row['center']['ok']
            assert shown == (row['center']['median'] if accepted else None)


def test_wall_clearance():
    a,b = [read(HERE/(n+'.json')) for n in ['first','comparison']]
    assert a['fit'] == pin(HERE.parent/'section/first.json')
    assert b['fit'] == pin(HERE.parent/'section/profile.json')
    walls = read(HERE/'walls.json')['sites']
    diffs = []
    for k,v in b['sites'].items():
        assert [s['m'] for s in v['samples'] if s['before']] == walls[k]['pre_wall']
        for u,t in zip(a['sites'][k]['samples'], v['samples'], strict=True):
            if u['before'] != t['before']:
                diffs.append((k,t['m'],t['before']))
        for flight in ('4920','9306'):
            assert walls[k]['terminal'][flight] == v['reference'][flight]['last_four_pre_wall']
    assert diffs == [('bxCorner',29,False)]


def test_flags():
    data = read(HERE/'comparison.json')['sites']
    retained = [(k,s) for k,v in data.items() for s in v['samples'] if s['before']]
    assert len(retained)==146
    assert [sum(s[tag] is not None for k,s in retained) for tag in ('left','center','right')] == [99,103,99]
    alerts = [(k,s['m'],tag) for k,s in retained for tag in ('center','left','right')
              if s[tag] is not None and abs(s[tag]) > .20]
    assert alerts == [('bkFront',43,'center')]
    assert data['bkFront']['differences']['rise'] > .30

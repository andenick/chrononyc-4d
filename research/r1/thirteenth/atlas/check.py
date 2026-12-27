"""Offline challenge checks. Use unpacked, unmodified private evidence only."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from plan import ROOT, SITES, build, records, sh
from profiles import run
from pitch import compare
from rear import bands

PINS = ['d144d1d8ebefff1fdc26f074afa7340880ea3d6e17d24c1f61c815436ff30476',
        'db5c4f503a3e4babb55fc1ffc24aa8a1c5393fe4838b1fea95cb715bfabc6d02']


def load(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def check(pack,scratch,app=None):
    assert __debug__
    for site,digest in zip(SITES,PINS):
        assert sha256((pack/'review'/site/'scene.json').read_bytes()).hexdigest()==digest
    for p in load('receipts'):
        file=scratch/p.get('cache','r1m-atlas')/p['key']
        if p.get('sha256'):
            assert sha256(file.read_bytes()).hexdigest()==p.get('local_sha256',p['sha256']), p['key']
    for plate,key in [('plates','BR3-119'),('first','BR121')]:
        pin,=load(plate)
        assert sha256((scratch/'r1m-atlas'/key).read_bytes()).hexdigest()==pin['sha256']
        assert set(pin['bins'])=={'1078690','1078701'}
    plan=json.loads(json.dumps(build(pack)))
    assert plan==load('plan')
    assert len(plan['contacts'])==9 and len(plan['returns'])==12
    names={s['id']:s['name'] for s in plan['segments']}
    assert names=={'9130':'31 AVE','9131':'31 AVE','24511':'33 ST','190748':'33 ST'}
    rows,_=records(pack,SITES[1])
    polys={f['bin']:sh.Polygon(f['parts'][0][0]) for f in rows}
    assert round(polys['4430931'].distance(polys['4008581']),3)==.188
    assert round(polys['4430931'].distance(polys['4430932']),3)==9.290
    profiles=run(pack,scratch)
    assert profiles==load('profiles') and len(profiles['targets'])==15
    assert bands(pack,scratch)==load('rear')
    assert compare(pack,scratch)==load('pitch')
    hpd=json.loads((scratch/'r1m-atlas/HPD').read_bytes())
    assert {(r['buildingid'],r['legalstories']) for r in hpd if r['bin']=='1078690'}=={('805420','16'),('12176','4')}
    assert not any(r['bin'] in ('1078701','4430932') for r in hpd)
    if app:
        for site in SITES:
            series=json.loads((app/'review'/site/'scene.json').read_bytes())['sections']
            assert not any(series[k] for k in ('doors','vacancies','public','accepted'))
            for c in series['cases']:
                for layer,f in c['flights'].items():
                    p=profiles['targets'][c['bin']][layer]
                    assert f['nInside']==p['inset']['n']
                    assert f['grade']==p['ground']['median']
                    assert f['percentiles']==[p['inset'][k] for k in ('p10','median','p90')]
                    if f['nGround']!=p['ground']['n']:
                        print('Ground count difference',c['bin'],layer,f['nGround'],p['ground']['n'])
    print('Evidence, plan, roof profiles, rear bands, pitch alternatives and negative cases verified.')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))

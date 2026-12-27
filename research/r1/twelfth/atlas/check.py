"""Offline receipt invariants, optional private cache digest check."""
from pathlib import Path
import json
import hashlib
import sys

R = Path(__file__).resolve().parent


def read(name):
    return json.loads((R/(name+'.json')).read_bytes())


def main(cache=None):
    frames = read('frames')
    assert len(frames) == len(set(p['id'] for p in frames)) > 0
    receipts = {r['id']:r for r in read('receipts')}
    used = []
    for p in frames:
        assert p['reason'] and p['edition']
        for key in ('book','id'):
            src = receipts[p[key]]
            assert src['http']==200 and src['sha256'] and not src['public_export']
        if p['use']=='private comparison':
            used.append(p['id'])
    assert used==[p['id'] for p in read('plates')]==['DE313']
    for item in read('plates'):
        src = receipts[item['id']]
        assert item['sha256']==src['sha256'] and item['url']==src['url']
        assert item['rights'] and item['bin']=='1078701' and item['box']==[325,0,2145,1656]
    assert not read('design')['accepted'] and not read('results')['accepted']
    score = read('score')
    assert score['study_screen'] and score['split']==read('split')
    assert not any(score[k] for k in ('historical','accepted','public'))
    assert read('results')['profile']==hashlib.sha256((R/'fronts.json').read_bytes()).hexdigest()
    fit,hold = read('returns'),read('check_returns')
    assert set(x['sha256'] for x in fit).isdisjoint(x['sha256'] for x in hold)
    if cache:
        for r in [*receipts.values(),*fit,*hold]:
            if r.get('sha256'):
                p = cache/(r.get('cache','r1l')+'-atlas')/r['id']
                assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],p
        print('Private sources verified.')
    print('Publication, selection and diagnostic invariants checked. No acceptance.')


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else None)

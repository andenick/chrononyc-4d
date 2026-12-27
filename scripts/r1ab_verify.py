"""Check image hashes, failure detection, camera equality and a fixed Bronx crop."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import numpy as np
from PIL import Image

TARGET = 'bldg_bx_b2966_2010278'
HELD = 'bldg_bx_charlotte_1565_ruin_1977'


def verify(old, trials):
    def frame(path, event):
        assert sha256(path.read_bytes()).hexdigest() == event['sha256']
        return np.asarray(Image.open(path).convert('RGB'), dtype=int)[380:565, 482:651]

    def read(path):
        return json.loads(path.read_bytes())

    events, arrays, logs = {}, {}, {}
    for name in ['503','truncated','wrong']:
        item = read(old/(name+'.json'))
        assert item['idle']=='yes' and item['calls']==1 and not item['page']
        assert (TARGET in item['inventory']['attached']) == (name=='wrong')
        if name=='wrong':
            assert not item['errors']
        events['old/'+name] = item
        arrays['old/'+name] = frame(old/(name+'.jpg'), item)
    for run in ('clean','switch','loss','root','away'):
        data = read(trials/run/'report.json')
        assert not data['page'] and not data['outside']
        logs[run] = len(data['errors'])
        assert logs[run] == dict(clean=0,switch=0,loss=9,root=1,away=3)[run]
        if run=='loss':
            assert data['attempts']==['503','truncated','wrong','checksum','delay']
            assert 'checksum mismatch' in data['errors'][-1]
        if run=='away':
            assert data['attempts']==['503','good'] and data['events']['queued']['requests']==1
            assert data['events']['queued']['idle']=='no'
            assert TARGET in data['events']['restored']['coverage']['drawn']
        if run=='clean':
            assert data['attempts']==['good','good']
        for name,item in data['events'].items():
            key=run+'/'+name
            events[key] = item
            arrays[key] = frame(trials/run/(name+'.jpg'), item)
            c, inv = item['coverage'], item['inventory']
            assert HELD not in inv['eligible']
            assert set(c['drawn']) <= set(inv['attached']) <= set(inv['eligible']) <= set(inv['loaded'])
            assert set(inv['loaded']) <= set(c['requested'])
            assert not (set(inv['loaded']) & set(c['failed']))
            assert not c['failed'] or item['idle']=='no'
    assert events['switch/pending']['idle']=='no'
    assert all(i.startswith('bldg_bk_') for i in events['switch/brooklyn']['coverage']['requested'])
    assert events['root/index']['coverage']['rootFailed'] and events['root/index']['idle']=='no'
    assert not events['clean/isolated']['coverage']['drawn']
    assert events['clean/isolated']['inventory']==events['clean/back']['inventory']
    ok = 'clean/restored'
    expected = set(events[ok]['coverage']['drawn'])
    assert TARGET in expected and len(expected)==8
    stats = {}
    for key in ['old/503','old/truncated','old/wrong','loss/503','loss/truncated','loss/wrong',
                'loss/checksum','loss/restored','root/restored','clean/refetched','clean/back',ok]:
        item = events[key]
        assert item['ground']==events[ok]['ground']
        diff = np.abs(arrays[key]-arrays[ok])
        stats[key] = dict(maximum=int(diff.max()), mean=round(float(diff.mean()),4),
                          changed_pixels=int(np.count_nonzero(diff.max(axis=2))))
        if key in ('loss/restored','root/restored','clean/refetched','clean/back',ok):
            assert not diff.any() and set(item['coverage']['drawn'])==expected and item['idle']=='yes'
        else:
            assert diff.mean()>20
            if key.startswith('loss/'):
                assert item['coverage']['failed']==[TARGET] and item['retry']
                assert set(item['coverage']['drawn'])==expected-{TARGET}
                assert np.array_equal(arrays[key],arrays['old/503'])
    phone=events['loss/phone-restored']
    assert phone['focus']=='btn-pilot-a' and TARGET in phone['coverage']['drawn']
    assert events['loss/retrying']['idle']=='no' and events['loss/retrying']['retry']
    return dict(rounds_accepted=0, historical_approval=False, box=[482,380,651,565],
                target=TARGET, comparison_to_clean=stats, console_error_counts=logs)


if __name__=='__main__':
    result=verify(Path(sys.argv[1]),Path(sys.argv[2]))
    print(json.dumps(result,indent=2))

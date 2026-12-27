"""Validate observed R1P results, including unresolved disagreements, offline."""
import hashlib
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_bytes())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def retained(reports,base):
    receipt={'accepted':False,'public':False,'app':{v:r['app'] for v,r in reports.items()},
             'pairs':len(reports['a']['frames']),'changed':{k:[] for k in ('id','depth','color')}}
    for name in reports['a']['frames']:
        hashes={}
        for v,r in reports.items():
            path=base/v/'frames'/(name+'.json')
            assert digest(path)==r['frames'][name]['frame_hash']
            hashes[v]=read(path)['sha256']
        for k,val in receipt['changed'].items():
            if hashes['a'][k]!=hashes['b'][k]:val.append(name)
    return receipt

def check(replay=None,base=None):
    reports={}
    for v,total,empty,strict,poses in [('a',103,27,45,24),('b',235,47,69,48)]:
        r=reports[v]=read(replay/v/'report.json' if replay else HERE/(v+'.json'))
        g=read(replay/v/'grids.json' if replay else HERE/('grids-'+v+'.json'))
        for key,expected in r['inputs'].items():assert digest(HERE/(key+'.json'))==expected
        assert not r['accepted'] and not r['public'] and not r['missing']
        assert len(r['frames'])==total and sum(not f['whole_foreground'] for f in r['frames'].values())==empty
        assert r['survey_excluded']==(0 if v=='a' else 54)
        assert len(r['negative'])==4 and all(all(items.values()) for items in r['negative'].values())
        assert sum(f['strict_depth_pass'] for f in r['frames'].values())==strict
        for name,f in r['frames'].items():
            assert f['origin_error_m']<.001 and f['max_matrix_error']<1e-8
            assert f['camera_pass']!=(name.startswith('mn-') and '-wide' in name)
            assert f['id_pass'] and f['agenda_pass'] and f['wrong_id_interior']==0
            if '-wide' in name or name.endswith('plan126'):assert f['border']==0
            if not f['subjects']:assert f['whole_foreground']==0
            else:
                n=f['negative']
                assert min(n[k] for k in ('shift_errors','reversed_id_errors','reversed_depth_errors'))>0
                assert n['added_250_p95']>=250
        assert len(g['cases'])==poses
        for k,values in g['totals'].items():
            assert all(count==sum(case[k][t] for case in g['cases'].values()) for t,count in values.items())
        assert g['totals']['16']['over_2'] < g['totals']['0']['over_2']
        print(v,total,'frames,',total-strict,'strict depth misses retained')
    proof=read(HERE/'retained.json')
    if base:assert proof==retained(reports,base)
    assert proof['pairs']==103 and not any(proof['changed'].values())
    assert proof['app']=={v:r['app'] for v,r in reports.items()}

if __name__=='__main__':check(*map(Path,sys.argv[1:]))

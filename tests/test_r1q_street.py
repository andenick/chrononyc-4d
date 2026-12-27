"""R1Q private comparisons and retained counterexamples. No approval implied."""
import json
from pathlib import Path

import pytest

BASE=Path(__file__).resolve().parents[1]/'research/r1/seventeenth'


def read(name):
    return json.loads((BASE/(name+'.json')).read_bytes())


def test_street_revisions():
    docs=[read('street/'+k) for k in ('first','second','third','final')]
    assert len({d['app'] for d in docs})==4
    assert all(not d['errors'] for d in docs)
    assert [len(d['frames']) for d in docs]==[52,52,52,53]
    assert [len(d.get('studies',{})) for d in docs]==[0,13,13,14]
    assert set(docs[3]['frames'])-docs[0]['frames'].keys()=={'mn-2024-07-01-sensitivity'}
    assert all('2024-07-01' in name for d in docs for name in d.get('studies',{}))
    plate=read('street/review')['plate']
    assert len({x['source'] for x in plate.values()})==1
    for doc,item in zip(docs[1:],plate.values()):
        assert doc['plate']==item['capture']
        assert item['mae']<3 and item['mae']*4<item['mirrored']
    audit=read('street/review')
    for k,d in zip('abcd',docs):
        run=audit['builds'][k]
        assert run['app']==d['app']
        for key,changed in run['changed'].items():
            if not key.startswith('studies/mn-'):
                assert set(changed)<={'map','trace'}


def test_reference_windows_and_holds():
    doc=read('street/review')
    assert len(doc['map'])==53
    assert all(score<3 and mirrored>4*score for score,mirrored in doc['map'].values())
    assert set(doc['held'])=={
        'bk-1924-07-01-'+k for k in ('eye','bkFront','bkWing')
    }|{'mn-'+year+'-07-01-'+k for year in ('1924','1951') for k in ('eye','bankfront','bankcorner')}|{
        'qn-1924-07-01-eye225','qn-1924-07-01-south31'}


def test_keep_occlusion_and_edge_failures():
    a=read('verification/a')
    assert not a['public'] and not a['accepted']
    assert a['app']==read('street/first')['app']
    s=a['summary']
    assert s['count']==52 and not s['project_failures'] and s['interior_errors']==0
    assert s['precision_failures'] and s['big_fail']>0 and s['presence_diff']>0
    assert s['common_mm']['maximum']>70000 and not s['axis_misses']
    b=read('verification/b')
    assert b['compared']==52 and len(b['changed']['map'])==40
    assert all(not b['changed'][k] for k in ('color','depth','id'))
    assert read('street/design')['controls']['qn-2024-07-01-eye45']['overlap_undated']==['4009006']


@pytest.mark.parametrize('key,more',[('eye45',194538),('north31',12854),('south31',0),('eye225',0)])
def test_isolation(key,more):
    x=read('atlas/study')['studies']['qn-2024-07-01-'+key]
    assert x['gained']==more and x['lost']==0
    if more:
        assert x['replaced']=={'4009006':more}


def test_camera_and_elevation_are_separate():
    data=read('atlas/terminal')
    assert not data['accepted']
    a,b,c=[data['runs'][key]['rows']['bankcorner'] for key in 'bcd']
    assert a['camera']==b['camera']==c['camera']
    assert a['old_seam_pixels']>b['old_seam_pixels']>c['old_seam_pixels']==0
    assert sum(c['absolute_differences'])<sum(a['absolute_differences'])/5
    moved=data['runs']['d']['rows']['sensitivity']['slices']['300']
    assert len(moved['columns'])==4 and len(moved['openings'])==5
    assert 1.22<moved['ratio']<1.49 and c['slices']['300']['ratio']<1
    assert moved['openings'][-1][1]-moved['openings'][-1][0]+1==3


def test_controls_and_offline_reach():
    ui=read('street/controls')
    assert not ui['errors'] and len(ui['widths'])==48
    assert set(ui['retry'])=={'full','pack'} and all(v==[0,[]] for v in ui['widths'].values())
    book=read('street/book')
    assert not book['errors'] and not any(book['widths'].values())
    capture=read('street/final')
    assert set(book['tested'])=={folder+'/'+k for folder in ('frames','studies') for k in capture[folder]}

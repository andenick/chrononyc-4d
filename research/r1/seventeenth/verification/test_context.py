"""Offline prism, eligibility, visibility, edge, packed-code and fault controls."""
from context import *

def fixture(n,y,h=4):
    return dict(parts=[[[[-3,y],[3,y],[3,y+1],[-3,y+1],[-3,y]]]],bin=str(n),id=str(n),
                kind='building',built=1910,height=h)


def test_prisms():
    a,b=fixture(1,5),fixture(2,10)
    q=dict(eye=[0,0,1.65],target=[0,10,1.65],up=[0,0,1],hfov=55)
    rows={1:a,2:b}
    g=shapes(rows)
    assert clearance(q,rows)['signed_m']==5.
    assert axis(q,rows)==[(5.,1),(10.,2)]
    ids,mm=render(q,g)
    assert ids[240,360]==1 and mm[240,360]==5000
    assert target_view(q,rows,2,ids)['blocked']=={'1':target_view(q,rows,2,ids)['alone']}
    assert target_view(q,rows,2,ids)['retained']==0
    assert target_view(dict(q,target=[0,-10,1.65]),rows,2,ids)['alone']==0
    assert axis(dict(q,target=[0,10,7]),rows)==[]
    assert clearance(dict(q,eye=[0,5,1.65]),rows)['signed_m']==0
    qi=dict(q,eye=[0,5.5,1.65])
    assert clearance(qi,rows)['signed_m']==-.5 and axis(qi,rows)[0]==(0.,1)
    assert render(qi,g)[1][240,360]==500
    hole=fixture(1,5)
    hole['parts'][0].append([[-1,5.25],[1,5.25],[1,5.75],[-1,5.75],[-1,5.25]])
    assert clearance(qi,{1:hole})['signed_m']==.25
    assert axis(qi,{1:hole})==[(.25,1)]
    assert render(qi,shapes({1:hole}))[1][240,360]==250
    assert render(dict(q,eye=[0,4.95,1.65]),g)[1][240,360]==1050


def test_rows():
    a=fixture(1,5)
    assert eligible(a,'1924-07-01')
    assert not eligible(dict(a,built=1924),'1924-07-01')
    assert not eligible(dict(a,kind='historic',end=1924),'1924-07-01')
    assert not eligible(dict(a,bin='1017788'),'1951-07-01')
    assert not eligible(dict(a,id=SPEC['excluded'][3]),'2024-07-01')
    assert not eligible(dict(a,bin='2127567'),'2024-07-01')
    assert eligible(dict(a,start='1924-07-01',stop='1924-07-01'),'1924-07-01')
    assert not eligible(dict(a,height=0),'2024-07-01')



def test_faults():
    from score import scores,compare_metadata,reject
    row=fixture(1,5)
    rows={1:row}
    q=dict(eye=[0,0,1.65],target=[0,10,1.65],up=[0,0,1],hfov=55,key='test',area='test',date='1924-07-01')
    identifiers=[dict(code=1,id='1',bin='1')]
    assert compare_metadata(q,dict(q,rows=identifiers),rows)['records']
    assert reject(compare_metadata,q,dict(q,date='1924-01-01'),rows)
    assert reject(compare_metadata,q,dict(q,rows=[dict(identifiers[0],bin='2')]),rows)
    assert reject(compare_metadata,q,dict(q,rows=identifiers+identifiers),rows)
    assert reject(compare_metadata,q,dict(q,rows=[]),rows)
    ids,mm=render(q,shapes(rows))
    values=(rows,{'1':{}})
    assert scores(ids,mm,ids,mm,*values)['project']
    assert not scores(ids,mm,ids,mm+250*(ids!=0),*values)['project']
    assert reject(scores,ids,mm,ids*2,mm,*values)
    assert reject(scores,ids,mm,ids,mm*0,*values)
    assert scores(ids,mm,offset(ids),offset(mm),*values)["interior_errors"]>0

if __name__=='__main__':
    test_prisms()
    test_rows()
    test_faults()
    print('PASS independent prism, date, ID, depth and camera controls')


def test_frozen_predictions():
    data=read(HERE/'predictions.json')
    assert not data['public'] and not data['accepted']
    assert data['design']==sha((HERE/'design.json').read_bytes())
    frames=data['frames']
    assert len(frames)==52
    assert len({(v['ids'],v['depth']) for v in frames.values()})==30
    totals={'bx':[177,20,32,153],'bk':[92,54,83,86],
            'mn':[276,207,235,266],'qn':[747,267,652,716]}
    active=withheld=0
    for k,v in frames.items():
        q,p=v['input'],v['prediction']
        assert totals[SHORT[q['area']]][SPEC['dates'].index(q['date'])]==p['admitted']
        blocked=k.endswith('eye45') and '1924' not in q['date']
        assert p['clearance']['inside']==([472] if blocked else [])
        if blocked:
            assert p['axis'][0]==[0.0,472] and p['front']==W*H
            assert all(t['retained']==0 for t in p['targets'].values())
        if 'bin' in q:
            assert p['clearance']['signed_m']>.1
            intended=[(code,t) for code,t in p['targets'].items() if t['bin']==q['bin']]
            if not intended:
                withheld+=1
                assert q['date'][:4] in ('1924','1951')
            else:
                active+=1
                (n,t),=intended
                assert int(n)==p['axis'][0][1] and t['retained']>0
    assert (active,withheld)==(25,7)
    assert [k for k,v in frames.items() if not v['prediction']['front']]==['bk-1924-07-01-bkWing']
    faces=read(HERE/'faces.json')
    assert len(faces)==8
    for name,result in faces.items():
        q,p=frames[name]['input'],frames[name]['prediction']
        target,=[r for r in p['targets'].values() if r['bin']==q['bin']]
        assert target['retained']==sum(edge['retained'] for edge in result.values())
        assert target['alone']==sum(edge['alone'] for edge in result.values())
        assert all(edge['alone']==edge['retained']+sum(edge['blocked_by'].values()) for edge in result.values())


def test_a_capture():
    from score import summarize
    raw=read(HERE/'a.json')
    assert raw['reference']==sha((HERE/'predictions.json').read_bytes())
    frames=raw['frames']
    assert not raw['accepted'] and not raw['public']
    assert set(frames)==set(read(HERE/'predictions.json')['frames'])
    summary=summarize(frames)
    assert summary==raw['summary']
    assert not summary['project_failures'] and not summary['axis_misses'] and not summary['center4_misses']
    assert summary['different']==1291 and not summary['interior_errors']
    assert len(summary['precision_failures'])==37
    assert (summary['tiny'],summary['presence_diff'],summary['big_fail'])==(224,6,21)
    for name,f in frames.items():
        assert f['center']==f['axis_code']
        assert abs(f['center_depth_mm']-f['predicted_center_depth_mm'])<=3
        if '-2024-' in name and '-eye' not in name:assert f['center']==f['focus']!=0
        if f['common_mm']:
            assert f['negative']['shift']>0 and f['negative']['bias_p95']>=250
        else:assert name=='bk-1924-07-01-bkWing'
    failed=read(HERE/'edges.json')
    manhattan=failed['mn-2024-07-01-eye']
    assert manhattan['bounds']==[711,181,711,246]
    assert manhattan['predicted']['0,0']['code']!=manhattan['observed'][0]
    assert manhattan['predicted']['0.0625,0']['code']==manhattan['observed'][0]
    brooklyn=failed['bk-1924-07-01-bkFront']
    assert brooklyn['predicted']['0,0']['depth_mm']-brooklyn['observed'][1]==74857
    assert abs(brooklyn['predicted']['-0.0625,0']['depth_mm']-brooklyn['observed'][1])==15


def test_b_isolation():
    b=read(HERE/'b.json')
    assert b['old_app']==read(HERE/'a.json')['app'] and b['compared']==52
    assert not any(b['changed'][k] for k in ('id','depth','color'))
    assert len(b['changed']['map'])==40 and b['changed']['map']==b['changed']['trace']
    assert len(b['fitted'])==13 and min(v['min_margin_m'] for v in b['fitted'].values())>=3
    expected={'eye45':(472,315,194538),'eye225':(315,0,0),'north31':(315,315,12854),'south31':(176,176,0)}
    for key,result in expected.items():
        v=b['studies']['qn-2024-07-01-'+key]
        assert (v['full_center'],v['isolated_center'],v['gained'])==result
        assert v['center_prediction']==v['isolated_center']
        assert v['project'] and v['interior_errors']==v['lost']==v['common_depth_differences']==0
        assert v['from_bins']==({'4009006':v['gained']} if v['gained'] else {})
        assert v['precision']==key.startswith('eye')

"""Replay frozen, de-identified query aggregates. No network or writes."""
import sys, csv, json, hashlib, datetime, math, re
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent
S=Path(sys.argv[1]); Q=Path(sys.argv[2])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(k):return json.loads((S/k).read_bytes())
def rows(p):
    with p.open(newline='')as f:return list(csv.DictReader(f))
for k,v in json.loads((D/'design.json').read_bytes()).items():
    if k.endswith(('.csv','.json')):assert sha(Q/k)==v
receipts=json.loads((D/'receipts.json').read_bytes())
for k,v in receipts.items():
    if v.get('sha256'):assert sha(S/k)==v['sha256']
for t in ('orders','active','ordersOpp','activeOpp'):
    data=load(t)
    print(t,len(data),Counter((r['from_street'],r['to_street'])for r in data))
    assert len(data)<1000
assert all(r in load('orders') for r in load('active'))
assert not any('SANITATION' in a['sign_description']for a in load('active'))
for code in ['PS-484G','SI-2647G','PS-49B','PS-12B']:
    selected=sorted((r['order_completed_on_date'][:10],r['order_number'])for r in load('orders')if r['sign_code']==code)
    print(code,selected[0],selected[-1])
def points(k,order,code):
    return sorted(set((int(r['sign_x_coord']),int(r['sign_y_coord']))for r in load(k)if r['sign_code']==code and r['order_number']==order))
a,b=points('orders','S-847596','R7-85')
def contrast(n,s):
    dx,dy=n[0]-s[0],n[1]-s[1]
    ex,ey=b[0]-a[0],b[1]-a[1]
    return [round(z,3) for z in (math.hypot(dx,dy),(dx*ex+dy*ey)/math.dist(a,b),(dy*ex-dx*ey)/math.dist(a,b))]
print('grid net, parallel, normal',contrast(points('active','P-01841554','PS-484G')[0],points('active','P-01841540','PS-484G')[0]),contrast(points('orders','S-847576','R7-84')[0],a))
for yr in ('16','17','18','24','25'):
    allrows=load('time'+yr)
    for strict in (False,True):
        c=Counter(); days=set(); counts=Counter()
        for r in allrows:
            h=r['house_number']; date=datetime.date.fromisoformat(r['issue_date'][:10])
            if strict and (r['street_code1']!='7990' or r['violation_precinct']!='114' or not re.fullmatch(r'33-\d\d',h)):continue
            face=r.get('violation_in_front_of_or',r.get('violation_in_front_of_or_opposite'))
            assert face in ('F','O')
            south=(int(h[-1])%2==0)^(face=='O')
            day=date.weekday();days.add(date)
            n=int(r['n']);counts[day]+=n
            t=datetime.datetime.strptime(r['violation_time']+'M','%I%M%p').time()
            right=day in ((1,4)if south else (0,3))
            if not right and not strict:print('mismatch',yr,h,date,face)
            c.update(total=n,match=n*right,opposite=n*(day in ((0,3)if south else (1,4))),second=n*(day==(4 if south else 3)),clock=n*(datetime.time(8,30)<=t<datetime.time(10)))
        print(yr,'strict'if strict else 'all',dict(c),len(days),sorted(counts.items()))
key=lambda r:(r['id'],r['observation'])
old=[r for r in rows(Q/'registry/observations.csv')if r['id'].startswith('QN/')]
new=rows(D/'review.csv')
scope=rows(D/'scope.csv')
assert Counter(map(key,old+new))==Counter(map(key,scope))
assert len(set(map(key,scope)))==len(scope) and all(r['reason']for r in scope)
print(len(old),len(new),Counter(r['scope']for r in scope))
for file,group in [('trace',new),('legacy',old)]:
    items=rows(D/(file+'.csv'))
    assert set(map(key,items))<=set(map(key,group))
    if file=='trace':assert set(map(key,items))==set(map(key,group))
    for r in items:
        u=r['url']; h=r['sha256']
        if u.startswith('https://'):assert any((u,h)==(a['url'],a['sha256'])for a in receipts.values())
        else:assert sha(D.parents[3]/u)==h
    print(file,len(items),len(set(map(key,items))))
assert Counter(r['scope'] for r in scope)==dict(site=77,district=36,unresolved=15,proposal=8,rejected=7)
assert len(new)==12 and all(r['status']=='open' for r in new)
assert len({r['reason']for r in scope})==len(scope)
assert len(load('activeOpp'))==30 and len(load('active'))==11
assert len(load('orders'))==281 and len(load('ordersOpp'))==618
assert len([r for r in load('fronts')if r['bin']=='4009053'and r['dba'].startswith("MOM'S")])==1
assert all(load('ia'+str(i))['response']['numFound']==0 for i in range(5))

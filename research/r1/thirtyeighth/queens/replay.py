"""Check public receipts, viewer pins, open keys, legacy hashes and date challenge."""
from pathlib import Path
import json,csv,hashlib,sys,math
d=Path(__file__).resolve().parent
s,q=map(Path,sys.argv[1:])
def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open(newline='')as f:return list(csv.DictReader(f))
for k,h in load(d/'design.json').items():
 if k.endswith(('.csv','.json')):assert sha(q/k)==h
for k,r in load(d/'receipts.json').items():
 if r['sha256']:assert sha(s/k)==r['sha256']
if (d/'review.csv').exists():
 key=lambda r:(r['id'],r['observation'])
 base=set(map(key,rows(q/'registry/observations.csv')))
 obs=rows(d/'review.csv');new=set(map(key,obs))
 assert len(new)==len(obs) and not new&base and all(r['status']=='open'for r in obs)
 assert set(map(key,rows(d/'scope.csv')))==new and len(rows(d/'scope.csv'))==len(new)
 rec=load(d/'receipts.json')
 for f in ('trace','legacy'):
  notes=rows(d/(f+'.csv'));keys=set(map(key,notes))
  assert keys==new if f=='trace'else keys<=base
  for r in notes:
   u,h=r['url'],r['sha256']
   if u.startswith('https://'):assert any(x['url']==u and x['sha256']==h for x in rec.values())
   else:assert sha(d.parents[3]/u)==h
  print(f,len(keys),len(notes))
import datetime
assert datetime.date(1756,7,4).weekday()==6
print("Nominal 15 score rods (m)",15*20*16.5*.3048)

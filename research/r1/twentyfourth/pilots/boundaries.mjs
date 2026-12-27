// Run the original R1W eligibility functions against an independently specified calendar.
import {stripTypeScriptTypes} from 'node:module';
import {readFileSync} from 'node:fs';
const {sources,cases}=JSON.parse(readFileSync(0,"utf8"));
const source=name=>sources[name];
const linked=source('LinkedPlan').split("export function washington(")[0].split("export function reviewEligible")[1];
const code=[source('EvidenceHolds'),source('TimelineHolds'),source('SceneDates').replace(/^import .*$/m,''),
            'const latest="2026-12-26"; export function reviewEligible'+linked].join('\n');
const {reviewEligible,withheld}=await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'));
let n=0;
for(const [row,days] of cases){
  for (const [day,wanted] of Object.entries(days)){
    const got=reviewEligible(row,day)&&!withheld.has(row.id);
    if (got!==wanted) throw Error(row.id+' '+day+' expected '+wanted);
    ++n;
  }
}
console.log(n);
// Error injection only in memory. These must make at least one precommitted sample wrong.
const disturbed = [
  ['2010271',(_,d)=>d.startsWith('2005')],
  ['2126571',()=>true],
  ['2127567',()=>true],
  ['2117970',()=>true],
  ['2124436',(_,d)=>d.startsWith('2003')],
  ['2010282',(_,d)=>d.startsWith('1985')],
  ['3347227',(_,d)=>d==='1900-12-30'],
  ['3029665',(_,d)=>d==='1941-01-31']
];
for(const [bin,change] of disturbed){
  if(bin==='2126571'){
    if(cases.some(([r])=>r.bin===bin))throw Error('Metadata entered ordinary projection');
    continue;
  }
  const [r,calendar]=cases.find(([r])=>r.bin===bin);
  const admitted=d=>reviewEligible(r,d)&&!withheld.has(r.id);
  if(!Object.entries(calendar).some(([d,b])=>(admitted(d)||change(r,d))!==b))
    throw Error('Undetected change '+bin);
}

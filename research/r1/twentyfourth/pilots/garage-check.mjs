// Compare the frozen R1X implementation with the independent OTI crosswalk.
import {stripTypeScriptTypes} from 'node:module';
import {readFileSync} from 'node:fs';
const source=name=>readFileSync('viewer/src/scene/'+name+'.ts','utf8').replace(/^import .*$/gm,'');
const code=['Garages','EvidenceHolds','TimelineHolds','SceneDates'].map(source).join('\n');
const {eligible,withheld,garageYears}=await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'));
const expected=JSON.parse(readFileSync(new URL('garages.json',import.meta.url)));
if(garageYears.size!==42 || expected.length!==42)throw Error('wrong garage count');
for(const g of expected)if(g.fp_year!==garageYears.get(g.uid))throw Error(g.uid);
let n=0,dated=0,held=0;
for(const area of ['charlotte_st','eastern_pkwy']){
  const data=JSON.parse(readFileSync(process.argv[2]+'/review/'+area+'/scene.json'));
  for(const row of data.records){
    const g=expected.find(x=>x.uid===row.id);
    if(!g)continue;
    if(withheld.has(row.id)){held++; continue;}
    if(g.fp_year){dated++;continue;}
    for(const d of [row.start,'1996-07-01','2024-07-01','2026-12-25','2026-12-26','2026-12-27']){
      if(eligible(row,d)!==(d==='2026-12-26'))throw Error(row.id+' '+d);
    }
    n++;
  }
}
if(n!==6||dated!==29||held!==1)throw Error('projection changed');
console.log({snapshot:n,dated,held});

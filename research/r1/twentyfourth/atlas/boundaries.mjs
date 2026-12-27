// Freeze the pre-correction TypeScript, even on a later checkout.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import ts from '../../../../viewer/node_modules/typescript/lib/typescript.js';
const here = new URL('../../../../',import.meta.url);
const base = '3a43dfa5ba539183e70cadea717c87d3e76691b9';
const read = name => readFileSync(name,'utf8');
const revised=process.argv[3]==="--final";
const source = name => read(revised ? new URL("viewer/src/scene/"+name+".ts",here) : process.argv[3]+"/"+name+".ts");
const linked = source('LinkedPlan');
const {outputText}=ts.transpileModule('const latest="2026-12-26";\n'+source('TimelineHolds')+'\n'+
  (revised?source('Garages')+'\n':'')+source('SceneDates').replace(/^import .+$/gm,'')+'\n'+
  linked.slice(linked.indexOf('export function reviewEligible'),linked.indexOf('export function washington')),
  {compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}});
const {eligible,contested,reviewEligible}=await import('data:text/javascript;base64,'+Buffer.from(outputText).toString('base64'));
const expected = new Map([
  ["5zhs-2jue-922813-0",[0,2004]],
  ["5zhs-2jue-989383-0",[0,2006]],
  ["5zhs-2jue-962095-0",[2000,2003]],
  ["ipkp-snf6-0-0bad78b66bbcd156-0",[2000,2003]],
  ["5zhs-2jue-1255478-0",[2011,2012]],
  ["ipkp-snf6-265307-1e4b1e3eac2dcf38-0",[2011,2012]],
  ["5zhs-2jue-999004-0",[2000,2007]],
  ["ipkp-snf6-595801-c099d3ff00f4ebc8-0",[2000,2007]]
]);
const pairs=read(new URL('research/r1/fifth/atlas/overlap.csv',here)).trim().split(/\r?\n/).slice(1).map(row=>row.split(','));
const output={base:revised ? "R1X working tree" : base};
for(const slug of ['union_square','astoria_33_31']){
  const {records}=JSON.parse(read(process.argv[2]+'/review/'+slug+'/scene.json'));
  const results=output[slug]={calls:0,unexpected:[],overlap:{},rawOnly:0};
  for(let year=1800;year<=2026;year++){
    for(const day of year===2026?['01-01','12-25','12-26','12-27','12-31']:['01-01','12-31']){
      const date=year+'-'+day, snapshot=date==='2026-12-26', visible=new Set();
      assert.equal(eligible({id:'control',kind:'context'},date),snapshot);
      for(const r of records){
        const [lo,hi]=expected.get(r.id)||[-1,-1], hold=lo<=year && year<=hi;
        assert.equal(contested(r.id,year),hold);
        const predicted=snapshot ? ['building','monument'].includes(r.kind) :
          !!r.built && (!revised || r.built!==1800) && year>r.built && (r.kind==='building' || (r.kind==='historic' && year<r.end))
            && !(r.bin==='1017788' && year<1956 && r.kind==='building') && !hold;
        const fallback=reviewEligible(r,date), raw=eligible(r,date);
        ++results.calls;
        if(revised)assert.equal(raw,predicted,r.id+" "+date);
        if(raw!==fallback){assert.equal(r.kind,'monument'); ++results.rawOnly;}
        if(fallback!==predicted){
          assert(year===2026 && !snapshot && r.kind==='building' && fallback===true);
          results.unexpected.push([date,r.id,r.bin,r.built??null]);
        }
        if(fallback)visible.add(r.id);
      }
      for(const [area,a,b,,,iou] of pairs){
        if(area!==slug||!visible.has(a)||!visible.has(b))continue;
        const key=a+' / '+b;
        results.overlap[key]??={iou:Number(iou),first:date};
        results.overlap[key].last=date;
        assert(Number(iou)<.5);
      }
    }
  }
}
console.log(JSON.stringify(output,null,2));

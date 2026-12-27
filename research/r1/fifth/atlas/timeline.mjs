// Compare the actual ordinary-view predicate with the dated municipal holds.
// Use private scene rows and the viewer's existing TypeScript installation.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {join} from "node:path";
import ts from "../../../../viewer/node_modules/typescript/lib/typescript.js";

const read = file => readFileSync(file, "utf8");
const source = file => read(new URL("../../../../viewer/src/scene/"+file+".ts", import.meta.url));
const review = ts.createSourceFile("HistoricalReview.ts",source("HistoricalReview"),ts.ScriptTarget.Latest);
const filter = review.statements.find(s => ts.isFunctionDeclaration(s) && s.name.text==="eligible");
const {outputText} = ts.transpileModule(source("TimelineHolds")+"\nexport "+filter.getText(review), {
  compilerOptions:{module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}
});
const {eligible,contested} = await import("data:text/javascript;base64,"+Buffer.from(outputText).toString("base64"));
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
let checks=0, checkedPairs=0, removed=0, timingChecks=0, observed=0;
const timing = JSON.parse(read(join(process.argv[3],"timing.json")));
const pairs = read(new URL("overlap.csv",import.meta.url)).trim().split(/\r?\n/).slice(1).map(s=>s.split(","));
for(const area of ["union_square","astoria_33_31"]){
  const {records} = JSON.parse(read(join(process.argv[2],area,"scene.json")));
  const coactive = new Set();
  for(let year=1600;year<=2026;year++){
    const visible = new Set();
    for(const r of records){
      const [start,stop] = expected.get(r.id) || [-1,-1];
      const blocked = start<=year && year<=stop;
      assert.equal(contested(r.id,year),blocked);
      const isCurrent = r.kind==="building";
      const isFormer = r.kind==="historic";
      const recorded = year===2026 ? isCurrent || r.kind==="monument" :
        !!r.built && r.built<year && (isCurrent || (isFormer && !!r.end && r.end>year));
      const before = recorded && !(r.bin==="1017788" && isCurrent && year<=1955);
      const actual = eligible(r,year+"-12-26");
      assert.equal(actual,before && !blocked,r.id+" "+year);
      if(actual)visible.add(r.id);
      if(before && !actual)removed++;
      checks++;
    }
    for(const [slug,id,prior,,,iou] of pairs){
      if(slug!==area)continue;
      if(visible.has(id) && visible.has(prior)){
        assert(Number(iou)<.5,id+" "+year);
        coactive.add(id+" "+prior);
      }
      checkedPairs++;
    }
  }
  for(const event of timing.filter(r=>r.area===area)){
    const record=records.find(r=>r.id===event.record);
    assert.equal(event.visible,eligible(record,event.year+"-07-01"));
    assert.equal(event.accepted,false);
    timingChecks++;
    if(event.frame){
      const image = readFileSync(join(process.argv[3],event.frame));
      assert.equal(createHash("sha256").update(image).digest("hex"),event.sha256);
      observed++;
    }
  }
  console.log(area,"Remaining jointly admitted pairs",coactive.size);
}
assert.deepEqual([checks,checkedPairs,removed,timingChecks,observed],[474824,37149,125,104,18]);
console.log({checks,checkedPairs,removed,timingChecks,observed});

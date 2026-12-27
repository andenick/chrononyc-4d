// Run the actual private viewer filters and 3D construction without a browser.
const {createRequire}=require("node:module");
const path=require("node:path");
const fs=require("node:fs");
const assert=require("node:assert/strict");
const load=createRequire(path.resolve(__dirname,"../viewer/package.json"));
const ts=load("typescript");
require.extensions[".ts"]=(mod,file)=>mod._compile(ts.transpileModule(
  fs.readFileSync(file,"utf8"),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}}
).outputText,file);
require.extensions[".css"]=()=>{};
const {reviewEligible,plinthParts,plinthGeometry,washington}=load("./src/scene/LinkedPlan.ts");
const record={kind:"building",id:"fixture",built:1800};
function check(row,dates,expected){
  for (const d of dates) assert.equal(reviewEligible(row,d),expected,JSON.stringify([row,d]));
}
// R1X rejects 1800 as evidence of a start. Test this fixture separately
// and exercise both pilot filters on their actual modeled date fields.
const snapshot="2026-12-26";
for(const built of [1800,undefined,2026]){
  const current={...record,built};
  check(current,["1924-07-01","2026-01-01","2026-12-25","2026-12-27"],false);
  check(current,[snapshot],true);
}
check({...record,kind:"historic",end:2008},["1924-07-01",snapshot],false);
const pilot={kind:"pilot",stop:"2026-12-31"};
const garage={...pilot,id:"bldg_bx_b2976_2127572",bin:"2127572",start:"1912-01-01"};
check(garage,["1924-07-01","2026-12-25","2026-12-27"],false);
check(garage,[snapshot],true);
const charlotte={...pilot,id:"bldg_bx_b2966_2010282",bin:"2010282",start:"1985-01-01"};
check(charlotte,["1984-12-31","1985-11-21","1985-12-31"],false);
check(charlotte,["1986-01-01"],true);
const arch={...pilot,id:"bldg_bk_gap_arch_1892",bin:"3347227",start:"1892-01-01"};
check(arch,["1892-01-01","1892-10-20"],false);
check(arch,["1892-10-21","1899-01-01"],true);
for(const y of [1898,1900,1901]){
  check(arch,[y+"-01-01",y+"-12-30"],false);
  check(arch,[y+"-12-31"],true);
}
check({...record,built:1900,id:"5zhs-2jue-999004-0"},["2000-01-01","2007-12-31"],false);
check({...record,built:1928},["1928-12-31"],false);
check({...record,built:1928},["1929-01-01"],true);
const r={kind:"monument",id:"6rrm-vxj9-1676-0",point:[-23.9894,-51.8855]};
assert(washington(r));
assert(!washington({...r,point:undefined}));
check(r,["1931-07-01","1936-07-01","2026-12-25","2026-12-27"],false);
check(r,["2026-12-26"],true);
const [[ring]]=plinthParts(r);
const boxes=plinthGeometry(r);
assert.equal(boxes.length,2);
assert.deepEqual(ring[0],ring[4]);
const close=(a,b)=>assert(Math.abs(a-b)<1e-5,JSON.stringify([a,b]));
const dx=ring[1][0]-ring[0][0],dy=ring[1][1]-ring[0][1];
close(Math.atan2(dy,dx)*180/Math.PI,-28);
close(Math.hypot(dx,dy),2.9718);
for(const [i,g] of boxes.entries()){
  g.computeBoundingBox();
  close(g.boundingBox.min.z,[0,.254][i]);
  close(g.boundingBox.max.z,[.254,3.9624][i]);
  close(g.parameters.width,[2.9718,2.3622][i]);
  close(g.parameters.height,[5.1816,4.572][i]);
  if(i===0){
    const pos=g.attributes.position;
    for(let j=0;j<pos.count;j++)
      assert(ring.some(([x,y])=>Math.hypot(x-pos.getX(j),y-pos.getY(j))<1e-5));
  }
  g.dispose();
}

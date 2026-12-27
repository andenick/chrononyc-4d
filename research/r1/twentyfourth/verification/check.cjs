// Run viewer methods on local metadata only. No browser, renderer or network.
const fs=require('fs'), path=require('path'), assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..');
const local=require('module').createRequire(path.join(root,'viewer/package.json'));
const ts=local('typescript');
const req=JSON.parse(fs.readFileSync(0,'utf8'));
const pins={}, modules={};
function source(name) {
  assert.match(name,/^[a-zA-Z]+$/);
  const rel='viewer/src/scene/'+name+'.ts';
  const source=req.current?fs.readFileSync(path.join(root,rel),'utf8'):
    req.original[name];
  pins[name]=require('crypto').createHash('sha256').update(source).digest('hex');
  return source;
}
function load(name) {
  if(name.endsWith('.css'))return {};
  if(name.startsWith('three'))return local(name);
  const id=name.replace(/^\.\//,'');
  if(modules[id])return modules[id];
  const src=source(id);
  const out=ts.transpileModule(src,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}});
  const e=modules[id]={};
  new Function('exports','require',out.outputText)(e,load);
  return e;
}
const {reviewEligible}=load('LinkedPlan');
const {withheld}=load('EvidenceHolds');
const {transitions}=load('TimelineHolds');
const {visibleRows}=load('StreetCamera');
const deps={...load('PilotHolds'),...load('SolarClock'),reviewEligible};
function method(file,member) {
  const src=ts.createSourceFile(file+'.ts',source(file),ts.ScriptTarget.ES2022,true);
  const found=src.statements.find(ts.isClassDeclaration).members.find(m=>m.name?.text===member);
  const out=ts.transpileModule('class Probe {'+found.getText(src)+'}',{compilerOptions:{target:ts.ScriptTarget.ES2022}});
  return new Function(...Object.keys(deps),out.outputText+';return Probe.prototype.'+member)(...Object.values(deps));
}
const apply=method('TilesViewport','applyTemporalFilter');
const select=method('TilesViewport','selectByUid');
const set=method('MinimapPanel','setDate');
for(const name of ['SceneDates','HistoricalReview','Survey','MapReader','Daylight','InstancedOrnaments']) source(name);
const tiles=new Map(req.tiles.map(t=>[t.building_uid,{extras:t,rootObject:{},materials:[]}]));
const calls={}, state={tileRecords:tiles,renderer:{shadowMap:{},info:{render:{calls:0,triangles:0}}},
 callbacks:{onStatsUpdate:(n,count)=>calls.count=count,onClearInspector:()=>{},onSelectBuilding:e=>calls.uid=e.building_uid}};
const map={getLayer:()=>true,setFilter:(key,expr)=>map[key]=expr};
function evalFilter(expr,row) {
  if(!Array.isArray(expr))return expr;
  const [fn,...v]=expr;
  if(fn==='literal')return v[0];
  if(fn==='get')return row[v[0]];
  if(fn==='all')return v.every(x=>evalFilter(x,row));
  const [a,b]=v.map(x=>evalFilter(x,row));
  if(fn==='in')return b.includes(a);
  if(fn==='!')return !a;
  if(fn==='>=')return a>=b;
  if(fn==='<=')return a<=b;
  throw Error('Unsupported filter '+fn);
}
const results=[], tally=[];
const coverage=req.current ? load('RecordCoverage') : null;
const labels={};
if(coverage){
  const names=load('IdentityNotes');
  for(const r of req.rows){
    const label=names.label(r), note=names.identityNote(r);
    if(note||label!==r.name)labels[r.id]={label,note};
  }
}
for(const sc of req.areas)sc.records=req.rows.filter(r=>r.area===sc.slug);
for(const iso of req.days) {
  state.activeYear=Number(iso.slice(0,4));
  state.activeDoy=1+(Date.parse(iso)-Date.UTC(state.activeYear,0,1))/86400000;
  apply.call(state);
  set.call({ready:true,map},iso);
  assert.deepEqual(map['footprints-fill'],map['footprints-line']);
  const street=new Set(visibleRows(req.rows,iso));
  const enabled=req.rows.map(r=>(reviewEligible(r,iso)?1:0)+(street.has(r)?2:0)).join('');
  const live=req.mini.map(m=>{
    const tile=tiles.get(m.building_uid);
    assert.equal(evalFilter(map['footprints-fill'],m),tile.rootObject.visible,iso+' '+m.building_uid);
    return Number(tile.rootObject.visible);
  });
  assert.equal(calls.count,live.filter(Boolean).length);
  if(coverage)for(const sc of req.areas){
    for(const allow of [false,true]){
      const missing=sc.records.some(r=>r.mesh&&reviewEligible(r,iso)&&(allow||!withheld.has(r.id)))?1:0;
      const text=coverage.totals(sc,iso,allow,missing);
      assert.equal(text.includes('eligible but missing a model'),!!missing);
      const [summary,filter,...lines]=text.split('\n');
      assert.equal(filter,iso+' filter');
      assert.equal(+summary.split(' ')[0],sc.inventory.total);
      const counts=summary.split(' · ').slice(1).map(s=>parseInt(s));
      assert.equal(counts[0],sc.records.length);
      assert.equal(counts[1],sc.inventory.other.length);
      assert.equal(counts[2],sc.inventory.other.filter(v=>v.paths.length).length);
      assert.equal(counts[2]+counts[3],counts[1]);
      assert.equal(counts[0]+counts[1]+counts.slice(4).reduce((a,b)=>a+b,0),sc.inventory.total);
      const groups=lines.map(s=>s.split(' · ')).filter(a=>a.length===2);
      assert.equal(groups.reduce((n,a)=>n+Number(a[1]),0),sc.records.length);
      const actual=sc.records.filter(r=>reviewEligible(r,iso)&&(allow||!withheld.has(r.id))).length;
      assert.equal(Number(new Map(groups).get('Date eligible')||0),actual);
      tally.push([sc.slug,iso,allow,actual,missing]);
    }
  }
  results.push([enabled,live.join('')]);
}
const direct={};
for (const [uid,iso] of [['bldg_bk_gap_arch_1892','1902-01-01'],['bldg_bk_central_library_1941','1941-02-01'],['bldg_bx_b2966_2010282','1986-01-01']]){
  state.activeYear=+iso.slice(0,4);state.activeDoy=1+(Date.parse(iso)-Date.UTC(state.activeYear,0,1))/86400000;state.selectedUid=null;calls.uid=null;
  apply.call(state);select.call(state,uid);
  assert.equal(calls.uid,uid);
  assert(tiles.get(uid).rootObject.visible);
}
for(const [uid,iso] of [['bldg_bk_gap_arch_1892','1859-01-01'],['bldg_bk_central_library_1941','1941-01-31'],['bldg_bx_b2966_2010282','1924-01-01']]){
  state.activeYear=+iso.slice(0,4);state.activeDoy=+iso.slice(-2);state.selectedUid=null;calls.uid=null;
  apply.call(state);select.call(state,uid);
  direct[uid]={iso,issued:calls.uid,eligible:tiles.get(uid).rootObject.visible};
}
process.stdout.write(JSON.stringify({pins,results,labels,totals:tally.length,missing:tally.filter(x=>x[4]).length,withheld:[...withheld],transitions,direct}));

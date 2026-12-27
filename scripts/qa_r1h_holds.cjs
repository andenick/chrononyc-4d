// Exercise the real date and click handlers on in-memory fixtures without a GPU.
const {createRequire} = require("node:module");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const load = createRequire(path.resolve(__dirname,"../viewer/package.json"));
const ts = load("typescript");
require.extensions[".ts"] = (mod,file)=>mod._compile(ts.transpileModule(
  // Omit ESM-only streaming and map engines. Use direct filters and a map spy.
  fs.readFileSync(file,"utf8").replace(/^import .*"(3d-tiles-renderer|maplibre-gl[^"]*)";/gm, "")
    // Match the Vite mode constant when transpiling the private build to CommonJS.
    .replaceAll("import.meta.env.MODE", JSON.stringify("review")),
  {compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS,esModuleInterop:true}}
).outputText,file);
require.extensions[".css"]=()=>{};
const T = load("three");
const {TilesViewport} = load("./src/scene/TilesViewport.ts");
const {MinimapPanel} = load("./src/scene/MinimapPanel.ts");
const {InstancedOrnaments} = load("./src/scene/InstancedOrnaments.ts");
// Keep delivery code in the fixture. Confirm that the review-only verifier
// registers and that a repeated retry cannot evict a replacement in flight.
const {PilotDelivery} = load("./src/scene/PilotDelivery.ts");
const listeners = {};
const released = [];
let verifier;
global.document = {baseURI:"https://localhost/"};
const delivery = new PilotDelivery({
  registerPlugin: plugin => { verifier = plugin.fetchData; },
  addEventListener: (name, callback) => { listeners[name] = callback; },
  lruCache: {remove: tile => released.push(tile)},
  resetFailedTiles: () => {}
}, "https://localhost/tilesets/pilot_zone_a_charlotte_st/tileset.json");
delete global.document;
assert.equal(typeof verifier, "function");
const tile = {extras:{building_uid:"example"}};
listeners["load-error"]({tile});
delivery.retry(false);
listeners["tile-download-start"]({tile});
delivery.retry(false);
assert.deepEqual(released, [tile]);
assert.equal(delivery.failed.size, 1);
listeners["load-model"]({tile});
assert.equal(delivery.failed.size, 0);
const cases=[];
for (const [uid,years] of [
  ["bldg_bx_b2965_2010271",[[2004,true],[2005,false],[2006,true]]],
  ["bldg_bx_b2965_2010272",[[2004,true],[2005,false],[2006,true]]],
  ["bldg_bk_b1179_3029639",[[1928,false],[1941,false],[2019,false],[2020,true]]],
  ["bldg_bk_mt_prospect_reservoir_1856",[[1924,false],[2026,false]]]
]) {
  // Intentionally wide date bounds isolate the hold from the ordinary date filter.
  const extras={building_uid:uid,valid_from_iso:"1800-01-01",valid_to_iso:"2026-12-31"};
  const rootObject=new T.Group();
  const ornaments=new InstancedOrnaments(new T.Scene());
  ornaments.data={chimneys:[{...extras,edtf_start:1800,edtf_end:2026,x:0,y:1,z:2,yaw:0}]};
  const chimneys=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial(),1);
  ornaments.meshes.set("chimneys",chimneys);
  ornaments.setAttached(uid,true);
  for (const [year,visible] of years) {
    const selections=[];
    const viewport=Object.assign(Object.create(TilesViewport.prototype),{
      activeYear:year,activeDoy:1,selectedUid:uid,renderer:{shadowMap:{},info:{render:{}}},
      callbacks:{onClearInspector:()=>selections.push("clear"),onStatsUpdate:()=>{},
        onSelectBuilding:x=>selections.push(x.building_uid)},
      tileRecords:new Map([[uid,{rootObject,extras,materials:[]}]])
    });
    viewport.applyTemporalFilter();
    viewport.selectByUid(uid);
    assert.equal(rootObject.visible,visible);
    assert.equal(viewport.selectedUid,visible?uid:null);
    assert.deepEqual(selections,[visible?uid:"clear"]);
    const filters=new Map();
    const minimap=Object.assign(Object.create(MinimapPanel.prototype),{
      ready:true,selected:uid,map:{getLayer:()=>true,setFilter:(layer,filter)=>filters.set(layer,filter)}
    });
    minimap.setDate(year+"-01-01");
    assert.equal(filters.size,4);
    for(const name of ["footprints-fill","footprints-line"])
      assert.equal(filters.get(name)[1][1][2][1].includes(uid),!visible);
    for(const name of ["picked-edge","picked-halo"])
      assert.deepEqual(filters.get(name),["all",filters.get("footprints-fill"),["==",["get","building_uid"],uid]]);
    minimap.select(null);
    for(const name of ["picked-edge","picked-halo"])
      assert.deepEqual(filters.get(name),["all",filters.get("footprints-fill"),["==",["get","building_uid"],""]]);
    ornaments.update(year,1,false);
    assert.equal(chimneys.count,+visible);
    assert.equal(ornaments.getChimneyAnchors(year).length,+visible);
    cases.push({uid,year,permittedByHold:visible});
  }
  ornaments.dispose();
}
console.log(JSON.stringify({synthetic:true,historicalApproval:false,cases},null,2));

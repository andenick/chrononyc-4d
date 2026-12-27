import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
import {computeSolarPosition} from "./SolarClock";
import {photograph,landmarkGeometry,type Source} from "./ReviewAssets";
import {eligible,type DatedShape} from "./SceneDates";
import {withheld} from "./EvidenceHolds";
import "./daylight.css";

type XY=[number,number];
type XYZ=[number,number,number];
type Pose={eye:XYZ;aim:XYZ;hfov:number};
type Building=DatedShape & {parts?:XY[][][];mesh?:string;mesh_sha256?:string;height?:number;hip?:XYZ[];
  studies?:Array<Source&{year:number}>};
type Area={title:string;focus:string;code:string;bin?:string;extra:string[];north:number;anchor:XY;wgs84:XY;
  poses:{high:Pose;detail:Pose;eye?:Pose;plan:{span:number}};records:Building[];box:[number,number,number,number];
  photos:Record<string,Source>;trees:[string,number,number,number][]};
type Day=Record<string,{value:number|null;trace:boolean}>;
type Packet={areas:Record<string,Area>;station:Record<string,Day>;accepted:false;public:false};

const notes:Record<string,string>={
  charlotte_st:"The baseline H-shaped model differs from the 2024 roof. The footprint study uses one assumed height of 26.31 m. A Feb 25, 2026 inspection reports snow on the playground, without a depth measurement.",
  eastern_pkwy:"A public inspection took place Feb 1, 1941. Limited service began Feb 3. A missing model before opening does not imply an empty site. The 1941 study is schematic. The forecourt has since been rebuilt.",
  union_square:"The city identifies the pavilion by BIN 1016108. The 1929 and 1932 dates differ. Dark clay marks the raised roof study. It uses 2013–17 point clouds clipped to the current outline. It cannot resolve open arches, café use or seating. Street trees exclude the park canopy.",
  astoria_33_31:"The target is the mapped crossing, between four corner lots. Permits do not locate a table, entrance or planter. Street surfaces and curb ramps remain unresolved."
};
function surfaces(day:Day,mode:string) {
  const val=(k:string)=>day[k]?.value;
  const show=(k:string)=>day[k]?.trace?"trace":val(k)??"unknown";
  let cover=mode;
  if(mode==="station"){
    if((val("SNWD")??0)>0)cover="snow";
    else if((val("PRCP")??0)>0&&(val("TMIN")??0)>0&&val("SNOW")===0)cover="rain";
    else cover="neutral";
  }
  const station=mode==="missing"?"Weather withheld for this test. No station effect.":
    "Central Park · daily range "+show("TMIN")+" to "+show("TMAX")+" °C. Precipitation "+show("PRCP")+
    " mm, snow depth "+show("SNWD")+" mm.";
  return {cover,station};
}
const el=<E extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as E;
const option=(v:string,title:string)=>'<option value="'+v+'">'+title+'</option>';
const height=560,width=900;
export async function run(data:Packet){
  if(data.public!==false||data.accepted!==false)throw Error("Unapproved packet");
  const slug=location.hash.slice(1)||"charlotte_st";
  if(!Object.hasOwn(data.areas,slug))throw Error("Unknown area");
  const a=data.areas[slug];
  const paired=new URL(location.href).searchParams.has("paired");
  const dates=["2026-01-15","2026-07-15",...a.extra];
  const initial=slug==="charlotte_st"?"2026-02-25":"2026-07-15";
  document.body.innerHTML=`
    <header><b class="brand">ChronoNYC <span>4D</span></b><nav>
      ${paired?'<a id="back" href="./index.html#'+slug+'">← Scene</a>':""}
      <select id="area" aria-label="Study area">${Object.entries(data.areas).map(([k,v])=>option(k,v.title)).join("")}</select>
    </nav></header>
    <main><article>
      <small>${a.code} &nbsp; / &nbsp; Sunlight study &nbsp; / &nbsp; Private</small>
      <h1>${a.focus}</h1>
      <canvas id="frame" width="900" height="560" aria-label="Simulated view at the selected solar hour"></canvas>
      <div class="metrics"><span>Azimuth <b id="az"></b></span><span>Elevation <b id="alt"></b></span><span id="direct"></span></div>
      <div id="status" role="status">Preparing source images…</div>
      <div id="warning"></div><div id="meta"></div>
    </article><aside>
      <div id="views"><button id="detail">Detail view</button><button id="high">High view</button><button id="eye" ${a.poses.eye?"":"disabled"}>Eye level</button>
        <button id="plan">Plan · 220 m</button><button id="photo">Aerial only</button></div>
      <label for="date" class="caption">Study date</label>
      <select id="date">${dates.map(d=>option(d,d+(d===initial&&slug==="charlotte_st"?" · school survey":""))).join("")}</select>
      <div class="caption">Local solar time</div>
      <div id="hours">${[9,12,17,22].map(h=>'<button data-h="'+h+'">'+String(h).padStart(2,'0')+':00</button>').join("")}</div>
      <label for="condition" class="caption">Surface simulation</label>
      <select id="condition">${[["station","Station proxy"],["dry","Dry control"],["rain","Wet pavement test"],["snow","Snow cover test"],["missing","Missing observation test"]].map(([k,t])=>option(k,t)).join("")}</select>
      <p id="station"></p>
      <label for="source" class="caption">Independent aerial layer</label>
      <select id="source">${Object.keys(a.photos).map(y=>option(y,"NYC OTI · "+y)).join("")}</select>
      <label class="check"><input type="checkbox" id="trees">2015–16 street tree estimates</label>
      <label class="check" style="${a.bin==="1016108"||a.bin==="2009865"?"":"display:none"}"><input type="checkbox" id="roof" checked>${slug==="charlotte_st"?"School footprint study":"LiDAR roof study"}</label>
      <label class="check"><input type="checkbox" id="isolate">Isolate target geometry</label>
      <div id="notes"><p>${notes[slug]}</p>
      <details><summary>Sources and limits</summary>
        <p>NYC Open Data building outlines and pilot studies. Clay geometry on level ground. The 2026 model uses a modern inventory, with same-year completion estimates withheld. Earlier shapes are also provisional. Ground elevation, absolute positions, historical shadows and real access to these views are unverified.</p>
        <p>NOAA GHCN-Daily USW00094728. The station is in Central Park. The daily record cannot give site conditions at a particular hour. Snow and wetness change exposed ground shading only. No hourly cloud observations.</p>
        <p>NYC Parks uvpi-gqnh. Tree height, spread, foliage and season are illustrations. Survival is unknown. The street survey cannot locate park trees. Bare trunks omit winter branches. Illustrative heights do not measure canopy. No artificial lamps are assumed.</p>
        <p>OTI mosaics cropped and projected under CC BY 4.0. A photograph can contain shadows unrelated to the simulation. The camera is fixed between dates. Compare the unshaded aerial separately.</p>
      </details></div>
    </aside></main>
    <footer>Provisional geometry · simulated light · no historical approval
    <a href="https://creativecommons.org/licenses/by/4.0/" rel="noreferrer" target="_blank">NYC OTI · CC BY 4.0</a></footer>`;
  const area=el<HTMLSelectElement>("area"),date=el<HTMLSelectElement>("date");
  const source=el<HTMLSelectElement>("source"),condition=el<HTMLSelectElement>("condition");
  const trees=el<HTMLInputElement>("trees"),isolate=el<HTMLInputElement>("isolate");
  const roof=el<HTMLInputElement>("roof");
  const canvas=el<HTMLCanvasElement>("frame");
  const status=el("status");
  date.value=initial;
  source.value="2024";area.value=slug;
  area.onchange=()=>location.hash=area.value;
  window.addEventListener("hashchange",()=>location.reload());
  const renderer=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  renderer.setSize(width,height,false);
  const scene=new T.Scene();
  const sun=new T.DirectionalLight(0xfff8e4);
  sun.shadow.mapSize.set(2048,2048);
  Object.assign(sun.shadow.camera,{left:-188,right:188,top:188,bottom:-188,near:1,far:1370});
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.normalBias=.25;
  sun.shadow.radius=.4;
  sun.shadow.bias=-.00015;
  sun.target.position.set(...a.anchor,0);
  const sky=new T.HemisphereLight(0xfffbef,0xb4b3ad);
  sky.position.set(0,0,1);
  scene.add(sky,sun,sun.target);
  const signal=AbortSignal.timeout(60000);
  const tiles=new Map<string,T.Texture>();
  const real=new Map<string,T.BufferGeometry>();
  const rows=a.records.filter(r=>!withheld.has(r.id)&&r.parts?.length&&r.height&&r.height>0);
  const promises=Object.entries(a.photos).map(async([key,entry])=>{
    tiles.set(key,await photograph(entry,signal,4));
  });
  for(const r of rows)if(r.mesh){
    for(const asset of [{path:r.mesh,sha256:r.mesh_sha256!},...r.studies??[]]){
      promises.push(landmarkGeometry(asset,signal).then(g=>{real.set(asset.sha256,g)}));
    }
  }
  function busy(active:boolean){
    canvas.setAttribute("aria-busy",String(active));
    for(const c of document.querySelectorAll<HTMLInputElement>("main button,main input,main select"))
      c.disabled=active;
    el<HTMLButtonElement>("eye").disabled=active||!a.poses.eye;
  }
  busy(true);
  await Promise.all(promises);
  const [x,y,r,t]=a.box;
  const ground=new T.Mesh(new T.PlaneGeometry(r-x,t-y),new T.MeshStandardMaterial({roughness:1}));
  ground.position.set((x+r)/2,(y+t)/2,0);
  ground.receiveShadow=true;
  const paper=new T.MeshBasicMaterial();
  const floor=ground.material;
  const base=new T.Mesh(ground.geometry,paper);
  base.position.copy(ground.position);
  const models=new T.Group();
  const plants=new T.Group();
  scene.add(models,plants,ground,base);
  const roofStudy=new T.MeshStandardMaterial({color:0x914b36,side:T.DoubleSide,flatShading:true});
  const context=new T.MeshStandardMaterial({color:0xc4c1ae,side:T.DoubleSide,flatShading:true});
  const subject=new T.MeshStandardMaterial({color:0xd88750,side:T.DoubleSide,flatShading:true});
  let visible:string[]=[];
  let targetIds:string[]=[];
  let state="";
  function reset(){
    const key=date.value+"-"+isolate.checked+"-"+roof.checked;
    if(key===state)return;
    state=key;
    for(const m of models.children)(m as T.Mesh).geometry.dispose();
    models.clear();visible=[];targetIds=[];
    const pieces:T.BufferGeometry[]=[];
    for(const b of rows){
      if(!eligible(b,date.value))continue;
      // The inventory uses January 1 as a placeholder for year-only starts.
      // Do not assign these or undifferentiated completion years to a day.
      const year=Number(date.value.slice(0,4));
      if((b.built && b.built>=year)||b.start===year+"-01-01")continue;
      const selected=a.bin?b.bin===a.bin:["4008898","4009053","4008438","4430932"].includes(b.bin??"");
      if(!selected&&isolate.checked)continue;
      const shapes:T.BufferGeometry[]=[];
      if(b.mesh&&!(b.bin==="2009865"&&roof.checked)){
        const phase=date.value.startsWith("1941")?b.studies?.find(s=>s.year===1941):undefined;
        shapes.push(real.get(phase?.sha256??b.mesh_sha256!)!.clone());
      }else for(const poly of b.parts!){
        const [outline,...holes]=poly.map(ring=>ring.map(p=>new T.Vector2(...p)));
        const shape=new T.Shape(outline);
        shape.holes.push(...holes.map(h=>new T.Path(h)));
        shapes.push(new T.ExtrudeGeometry(shape,{depth:b.hip&&roof.checked?5.7:b.height,bevelEnabled:false}));
      }
      if(b.hip&&roof.checked){
        const shell=new T.BufferGeometry();
        shell.setAttribute("position",new T.Float32BufferAttribute(b.hip.flat(),3));
        shapes.push(shell);
      }
      visible.push(b.id);
      if(selected)targetIds.push(b.id);
      for(const g of shapes){
        g.deleteAttribute("uv");g.computeVertexNormals();
        if(selected){
          const m=new T.Mesh(g,b.hip&&roof.checked&&g===shapes.at(-1)?roofStudy:subject);m.castShadow=m.receiveShadow=true;m.name=b.id;models.add(m);
        }else pieces.push(g);
      }
    }
    if(pieces.length){
      const combined=mergeGeometries(pieces);
      const m=new T.Mesh(combined,context);
      m.castShadow=m.receiveShadow=true;
      m.name="context";models.add(m);
      pieces.forEach(p=>p.dispose());
    }
  }
  const trunks=new T.InstancedMesh(new T.CylinderGeometry(1,1,1,6).rotateX(Math.PI/2),
    new T.MeshStandardMaterial({color:0x554335}),a.trees.length);
  const crowns=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),
    new T.MeshStandardMaterial({color:0x537447,flatShading:true}),a.trees.length);
  for(const m of [trunks,crowns]){m.castShadow=m.receiveShadow=true;plants.add(m)}
  a.trees.forEach(([,x,y,d],i)=>{
    const radius=Math.max(.07,d*.0127);
    const spread=Math.min(4,.85+radius*6),h=spread*2.3+1.65;
    trunks.setMatrixAt(i,new T.Matrix4().makeScale(radius,radius,h).setPosition(x,y,h/2));
    crowns.setMatrixAt(i,new T.Matrix4().makeScale(spread,spread,spread*1.13).setPosition(x,y,h));
  });
  let view="detail",hour=slug==="union_square"?17:12,lost=false;
  function draw(){
    if(lost)return;
    reset();
    const iso=date.value;
    const year=Number(iso.slice(0,4));
    const doy=(Date.parse(iso)-Date.UTC(year,0,1))/86400000+1;
    const [lon,lat]=a.wgs84;
    const sol=computeSolarPosition(lat,lon,doy,hour,year);
    const direct=sol.elevationDeg>0;
    const theta=sol.azimuthDeg*Math.PI/180+a.north;
    const elevation=sol.elevationDeg*Math.PI/180;
    const raw=view==="photo";
    const flat=raw||view==="plan";
    const daylight=T.MathUtils.smoothstep(sol.elevationDeg,-8,30);
    const effect=surfaces(data.station[iso],condition.value);
    const snow=effect.cover==="snow",wet=effect.cover==="rain";
    const dir=new T.Vector3(Math.sin(theta)*Math.cos(elevation),Math.cos(theta)*Math.cos(elevation),Math.sin(elevation));
    sun.position.copy(sun.target.position).addScaledVector(dir,670);
    sun.intensity=direct&&!raw?2.05:0;
    sun.castShadow=sun.intensity>0;
    sky.intensity=.22+daylight*1.35;
    sky.color.set(0x567298).lerp(new T.Color(0xfff7e7),daylight);
    scene.background=new T.Color(0x13263d).lerp(new T.Color(0xb0ceda),daylight);
    floor.color.set(snow?0xf1f5f3:wet?0x697f88:0xd6d1bf);
    floor.roughness=wet?.78:1;
    floor.map=snow?null:tiles.get(source.value)!;
    floor.needsUpdate=true;
    ground.visible=!raw;base.visible=raw;
    paper.map=tiles.get(source.value)!;
    models.visible=!raw;
    trees.disabled=year<2015||raw;
    if(year<2015)trees.checked=false;
    plants.visible=trees.checked&&!trees.disabled;
    crowns.visible=iso.endsWith("07-15");
    roof.disabled=isolate.disabled=raw;
    source.disabled=snow&&!raw;
    condition.disabled=raw;
    let camera:T.Camera;
    let aim:T.Vector3;
    const [cx,cy]=a.anchor;
    if(flat){
      const half=a.poses.plan.span/2;
      camera=new T.OrthographicCamera(-half,half,half*height/width,-half*height/width,.1,2000);
      camera.position.set(cx,cy,1000);
      aim=new T.Vector3(cx,cy,0);
      camera.up.set(Math.sin(a.north),Math.cos(a.north),0);
    }else{
      const pose=view==="eye"?a.poses.eye!:view==="detail"?a.poses.detail:a.poses.high;
      camera=new T.PerspectiveCamera(360/Math.PI*Math.atan(Math.tan(pose.hfov*Math.PI/360)*height/width),width/height,.08,1850);
      camera.up.set(0,0,1);
      camera.position.set(...pose.eye);
      aim=new T.Vector3(...pose.aim);
    }
    camera.lookAt(aim);camera.updateMatrixWorld();
    renderer.render(scene,camera);
    const ray=new T.Raycaster();
    ray.setFromCamera(new T.Vector2(),camera);
    ray.far=aim.distanceTo(camera.position);
    const hit=raw?undefined:ray.intersectObjects(models.children,false)[0];
    const warning=raw?"Aerial only. The date filter and light controls do not change this source.":
      targetIds.length===0?"Library model withheld before public inspection. No inference of vacancy.":
      view==="high"&&slug==="union_square"&&!isolate.checked?"Blocked test · camera lies inside a neighboring building. Choose Detail view to see the pavilion.":
      view==="eye"&&slug==="eastern_pkwy"?"Blocked test · camera is between modeled surfaces, about 65 cm beyond the mapped wall. Use Detail view for the forecourt.":
      hit?.object.name==="context"?"Another building blocks the center ray. Camera held in place.":
      view==="detail"?"Supplemental camera · unverified level ground. Building shapes are schematic.":
      view==="eye"?"Eye at 1.65 m on assumed level ground. Access and curb position unverified.":
      "Ground is level. Shadows and foliage are illustrative.";
    el("az").textContent=sol.azimuthDeg.toFixed(1)+"°";
    el("alt").textContent=sol.elevationDeg.toFixed(1)+"°";
    el("direct").textContent=raw?"Solar reference only":direct?"Direct light":"Sun below horizon";
    el("warning").textContent=warning+(view==="plan"&&!snow?" "+year+" models over a separately dated "+source.value+" aerial. Registration unverified.":"");
    el("station").textContent=effect.station;
    const photoLabel=source.value+" aerial";
    status.textContent=raw?photoLabel+" · original layer without shading":
      iso+" · "+String(hour).padStart(2,"0")+":00 solar · "+(snow?"Snow proxy · aerial hidden":
        (wet?"Wet proxy":effect.cover==="dry"?"Dry control":"Neutral surface")+" · "+photoLabel);
    el("meta").textContent=raw?"NYC OTI · registration unverified":
      visible.length+" schematic models · "+(plants.visible?a.trees.length+" survey models in area · "+(crowns.visible?"leaf-on":"bare trunks"):"tree estimates off")+
      " · "+(flat?"north up":view==="eye"?"55° horizontal field":"50° horizontal field");
    for(const k of ["detail","high","eye","plan","photo"])el(k).setAttribute("aria-pressed",String(k===view));
    for(const b of document.querySelectorAll<HTMLButtonElement>("[data-h]"))b.setAttribute("aria-pressed",String(Number(b.dataset.h)===hour));
    canvas.dataset.sample=JSON.stringify({slug,iso,hour,view,condition:condition.value,cover:effect.cover,
      photo:source.value,position:camera.position.toArray(),aim:aim.toArray(),projection:camera.projectionMatrix.toArray(),
      az:sol.azimuthDeg,alt:sol.elevationDeg,utc:sol.utc,intensity:sun.intensity,casts:sun.castShadow,
      trees:plants.visible?a.trees.length:0,crowns:plants.visible&&crowns.visible,targetIds,buildings:raw?0:visible.length,
      school:roof.checked&&slug==="charlotte_st",hip:roof.checked&&slug==="union_square",isolated:isolate.checked,hit:hit?.object.name??null,draws:renderer.info.render.calls,accepted:false});
    canvas.dataset.state="ready";
  }
  for(const k of ["detail","high","eye","plan","photo"])el(k).onclick=()=>{view=k;draw()};
  for(const b of document.querySelectorAll<HTMLButtonElement>("[data-h]"))b.onclick=()=>{hour=Number(b.dataset.h);draw()};
  date.onchange=draw;
  source.onchange=condition.onchange=trees.onchange=isolate.onchange=roof.onchange=draw;
  canvas.addEventListener("webglcontextlost",e=>{
    e.preventDefault();lost=true;canvas.dataset.state="paused";delete canvas.dataset.sample;
    busy(true);status.textContent="Graphics interrupted. Waiting to restore the selected view.";
  });
  canvas.addEventListener("webglcontextrestored",()=>{
    lost=false;busy(false);draw();
  });
  busy(false);draw();
}

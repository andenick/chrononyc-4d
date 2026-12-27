import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
import * as T from "three";
import type {Area} from "./HistoricalReview";
import {checkedBytes,landmarkGeometry} from "./ReviewAssets";
import {visibleRows} from "./StreetCamera";
import "./camera-review.css";

type XYZ=[number,number,number];
type Pose={key:string;name:string;eye:XYZ;target:XYZ;width:number;note:string};
type Family={id:string;title:string;bins:string[];dates:string[];images:number[];center:XYZ;
  orbit?:[number,number];width:number;convergence:number;note:string};
const latest="2026-12-26";
const families:Record<string,Family>={
  charlotte_st:{
    id:"V-BX-07",title:"P.S. 61",bins:["2009865"],dates:["1924-07-01",latest],images:[1924,2024,1951],
    center:[60.167,71.894,13.25],orbit:[70,15],width:132,convergence:0,
    note:"The pilot mesh is narrower than the record outline. A 2026 survey places the main entrance on the opposite side from the two yard entrances. Earlier doors remain uncertain."},
  eastern_pkwy:{
    id:"V-BK-06",title:"Central Library",bins:["3029665"],dates:["1941-01-31","1941-02-01","1951-07-01"],images:[1951,1924,2024],
    center:[34.68164,-150.89496,14.65],orbit:[105,22],width:240,convergence:0,
    note:"February 1, 1941 marks the first public inspection. Limited service began February 3. The 1951 aerial cannot verify the portal width."},
  union_square:{
    id:"V-MN-02 · east study",title:"Union Square Savings Bank",bins:["1017788"],
    dates:["1874-07-01","1890-07-01","1904-07-01","1951-07-01","1956-07-01","2024-07-01"],images:[1951,1924,1996,2024],
    center:[88.63225,-57.21035,9.34],width:112,convergence:.6588691665,
    note:"1907 completion. The 1955 rear extension is part of the survey mass. Two laser surveys indicate a lower rear roof. Treat this single-height mass as disputed."},
  astoria_33_31:{
    id:"V-QN-05",title:"31st Avenue at 33rd",bins:["4009053","4008898"],dates:["2024-07-01",latest],images:[2024,1951,1924],
    center:[12.14183267,-6.45130139,0],width:90,convergence:.7039942232,
    note:"The two buildings face one another across 31st Avenue. The footprint midpoint gives no entrance or walkable grade."}
};

function station(f:Family,angle:number,r:number,elevation:number,eye=false):Pose{
  const a=(angle-f.convergence)*Math.PI/180;
  const [x,y,h]=f.center,z=eye?1.65:h;
  return {key:(eye?"eye":"orbit")+angle,name:(eye?"Eye · ":"Orbit · ")+angle+"°",
    eye:[x+r*Math.sin(a),y+r*Math.cos(a),z+r*Math.tan(elevation*Math.PI/180)],target:[x,y,z],width:0,
    note:eye?(angle===45?"Blocked · the nominal eye is inside 33-03 31 Avenue, BIN 4009006. Neighbor removed for diagnosis.":"Pair midpoint · this looks back across 31st Avenue. Neither the sidewalk nor a door is verified."):"Horizontal radius "+r+" m · "+elevation+"° elevation. Isolated model."};
}
function wide(f:Family,i:number):Pose{
  const r=f.orbit?(f.bins[0]==="2009865"?110:220):110;
  const elevation=f.orbit?.[1]??25;
  const v=station(f,i,r,elevation);
  return {...v,key:"wide"+i,name:"Wide · "+i+"°",note:"Wider study · "+r+" m radius, "+elevation+"° above target. Illustrative viewpoint."};
}
function poses(f:Family,data:Area){
  const [x,y]=f.center;
  const array:Pose[]=[{key:"plan",name:"Plan · "+f.width+" m",
    eye:[x,y,300],target:[x,y,0],width:f.width,note:"North up on the scene grid. Compare roof extents separately from walls."}];
  if(f.bins.length===2)array.push(station(f,45,18,0,true),station(f,225,18,0,true));
  else {
    const s=data.street!.cases.find(c=>c.bin===f.bins[0])!.rejected[0];
    array.push({key:"eye",name:"Eye · prescribed",eye:s.eye,target:s.target,width:0,note:s.note});
  }
  for(const bin of f.bins){
    const s=data.street!.cases.find(c=>c.bin===bin)!.pose;
    array.push({key:"street"+bin,name:"Street study · "+bin,eye:s.eye,target:s.target,width:0,note:s.note});
  }
  if(f.orbit)for(let i=0;i<360;i+=30)array.push(station(f,i,...f.orbit));
  if(f.orbit){
    for(let i=0;i<360;i+=30)array.push(wide(f,i));
  } else {
    if(f.bins.length===2)array.push({...array[0],key:"plan126",name:"Wider plan · 126 m",width:126});
    for(const i of (f.bins.length===2?[135,315]:[245,315]))array.push(wide(f,i));
  }
  return array;
}

// Camera-space depth is linear, with an all-zero background. No display
// transform, blending, tone mapping or multisampling on either numeric pass.
function diagnostic(code:number){
  return new T.ShaderMaterial({
    side:T.DoubleSide,uniforms:{code:{value:code},depthPass:{value:false}},
    vertexShader:`varying float z;
      void main(){vec4 p=modelViewMatrix*vec4(position,1.0);z=-p.z;gl_Position=projectionMatrix*p;}`,
    fragmentShader:`uniform int code;uniform bool depthPass;varying float z;
      void main(){
        int i=depthPass?int(floor(z*1000.+.5)):code;
        gl_FragColor=vec4(vec3((i>>16)&255,(i>>8)&255,i&255)/255.,1.);
      }`
  });
}
const codes=[0xf7ab56,0x4fd5ce];

export function mountCameraReview(data:Area,embedded:boolean){
  const f=families[data.slug];
  const list=poses(f,data);
  const dialog=document.createElement("dialog");
  dialog.id="camera-review";dialog.setAttribute("aria-labelledby","p-title");
  dialog.innerHTML=`<header><div><small>${f.id} · PRIVATE / 3D</small><h2 id="p-title">${f.title}</h2></div>
    <select id="p-area" aria-label="Study area"></select><button id="p-close">Close</button></header>
    <div class="p-grid">
    <section>
      <div class="p-row"><select id="p-date" aria-label="Model date"></select><select id="p-pose" aria-label="Camera"></select></div>
      <div class="p-frame"><canvas id="p-model" width="720" height="480" aria-label="Isolated 3D model"></canvas>
        <span id="p-hold" role="status"></span></div>
      <div class="p-row"><button id="p-prev" aria-label="Previous camera">←</button>
        <button id="p-next" aria-label="Next camera">→</button>
        <select id="p-mode" aria-label="Render pass"><option value="color">Surface</option><option value="id">Object ID</option>
        <option value="depth">Depth · raw RGB</option></select></div>
      ${f.orbit?'<div class="p-row"><button id="p-cw">↻ Clockwise</button><button id="p-ccw">↺ Reverse</button><button id="p-stop">Stop</button></div>':""}
      <p id="p-caption"></p><div id="p-bins"></div>
    </section>
    <section>
      <div class="p-row"><select id="p-ref" aria-label="Reference image"></select>
        <button id="p-trace" aria-pressed="false">Outlines</button></div>
      <div class="p-frame"><canvas id="p-photo" width="720" height="480" aria-label="Source crop"></canvas></div>
      <p id="p-credit"></p><p>${f.note}</p>
      <details><summary>About these views</summary><p>Only the listed subjects are drawn. The model date and source date are independent. A withheld model cannot establish an empty site. Light is illustrative. Grade, camera access and historical fit remain unverified.</p>
      <p>Depth packs rasterized forward distance in millimetres into red, green and blue bytes, most significant first. Black marks background. Color bands are encoding boundaries. Depth may jump many metres at an edge.</p></details>
    </section></div>
    <div id="p-error" hidden role="alert">Unverified or missing asset. <button id="p-retry">Retry</button></div>`;
  document.body.append(dialog);
  const el=<E extends HTMLElement=HTMLElement>(key:string)=>dialog.querySelector("#p-"+key) as E;
  const select=(key:string)=>el<HTMLSelectElement>(key);
  const date=select("date"),pose=select("pose"),mode=select("mode"),ref=select("ref"),area=select("area");
  for(const [key,item] of Object.entries(families))area.add(new Option(item.title,key));
  area.value=data.slug;
  area.onchange=()=>location.assign("?camera=1"+(embedded?"#":"&review=")+area.value);
  for(const v of f.dates)date.add(new Option(v,v));
  if(data.surveyRoof&&data.surveyRoof.bin===f.bins[0]){
    date.add(new Option("2017 · pilot mesh","2017-07-01"));
    date.add(new Option("2017 · laser study","survey"));
    if(f.bins[0]==="2009865")date.add(new Option("2017 · ledge test","ledge"));
  }
  for(const v of list)pose.add(new Option(v.name,v.key));
  for(const y of f.images)ref.add(new Option(y+" aerial",String(y)));
  if(data.bankPhoto)ref.add(new Option("1907 issue","plate"));
  const photo=el<HTMLCanvasElement>("photo"),canvas=el<HTMLCanvasElement>("model");
  const ctx=photo.getContext("2d")!;
  const scene=new T.Scene();
  const records=f.bins.map(bin=>data.records.find(r=>r.bin===bin)!);
  const surface=(poly:[number,number][][],height:number)=>{
    const [first,...holes]=poly.map(ring=>ring.map(p=>new T.Vector2(...p)));
    const shape=new T.Shape(first);
    shape.holes.push(...holes.map(ring=>new T.Path(ring)));
    return new T.ExtrudeGeometry(shape,{depth:height,bevelEnabled:false});
  };
  let survey:T.BufferGeometry|undefined,ledge:T.BufferGeometry|undefined;
  const meshes=records.map((r,i)=>{
    const piece:T.Mesh<T.BufferGeometry,T.Material>=new T.Mesh(new T.BufferGeometry(),new T.MeshStandardMaterial({color:codes[i],side:T.DoubleSide,roughness:1}));
    scene.add(piece);
    const link=document.createElement("div");
    link.textContent=r.name+" · BIN "+r.bin+" · BBL "+r.bbl;
    link.style.color="#"+codes[i].toString(16);
    el("bins").append(link);
    return {piece,original:piece.geometry,display:piece.material,pass:diagnostic(codes[i]),record:r,code:codes[i],path:"",ready:false};
  });
  const lamp=new T.DirectionalLight(0xfff6e6,2.25);
  scene.add(new T.HemisphereLight(0xe6f3ff,0xe3d4bb,1.65),lamp);
  let renderer:T.WebGLRenderer|undefined;
  let bitmap:ImageBitmap|undefined,job:AbortController|undefined,trace=false;
  const chosen=()=>list.find(v=>v.key===pose.value)!;

  async function prepare(signal:AbortSignal){
    for(const item of meshes){
      if(item.ready)continue;
      const r=item.record;
      let geo:T.BufferGeometry;
      if(r.mesh){
        const source=r.studies?.find(s=>s.year===1941)??{path:r.mesh,sha256:r.mesh_sha256!};
        geo=await landmarkGeometry(source,signal);
        item.path=source.path.startsWith("data:")?"embedded":source.path;
      } else {
        if(!r.height||!r.parts)throw Error("Missing volume");
        const shapes=r.parts.map(poly=>{
          const [first,...holes]=poly.map(ring=>ring.map(p=>new T.Vector2(...p)));
          const shape=new T.Shape(first);
          shape.holes.push(...holes.map(ring=>new T.Path(ring)));
          return shape;
        });
        geo=new T.ExtrudeGeometry(shapes,{depth:r.height,bevelEnabled:false});
      }
      if(signal.aborted){geo.dispose();signal.throwIfAborted()}
      item.piece.geometry.dispose();
      if(r.bin==="2009865")ledge=schoolLedge(geo);
      item.original=item.piece.geometry=geo;item.ready=true;
    }
  }
  function source(){
    ctx.clearRect(0,0,720,480);
    if(!bitmap)return;
    const plate=ref.value==="plate";
    el("trace").hidden=plate;
    if(plate){
      const s=Math.min(720/bitmap.width,480/bitmap.height);
      ctx.drawImage(bitmap,(720-bitmap.width*s)/2,0,bitmap.width*s,bitmap.height*s);
      el("credit").textContent="Wurts Bros. · Architecture, May 1907, plate XLI. Internet Archive · US public domain. Exposure date unknown.";
      return;
    }
    const [x,y]=f.center,[l,b,r,t]=data.box;
    const width=chosen().width||f.width;
    const s=720/width;
    ctx.drawImage(bitmap,360+(l-x)*s,240+(y-t)*s,(r-l)*s,(t-b)*s);
    if(trace){
      records.forEach((row,i)=>{
        ctx.strokeStyle="#"+codes[i].toString(16);ctx.lineWidth=2;
        for(const poly of row.parts!)for(const ring of poly){
          ctx.beginPath();
          for(const [a,b] of ring)ctx.lineTo(360+(a-x)*s,240+(y-b)*s);
          ctx.closePath();ctx.stroke();
        }
      });
    }
    el("credit").textContent=ref.value+" · "+width+" m · NYC OTI, CC BY 4.0. Projected crop. "+
      (trace?"Survey outlines shown regardless of date. ":"")+"Ground alignment unverified.";
  }
  function render(v:Pose=chosen()){
    if(!renderer||dialog.dataset.state!=="ready")return;
    const {eye,target,width}=v;
    const camera=width?new T.OrthographicCamera(-width/2,width/2,width/3,-width/3,.1,2000):
      new T.PerspectiveCamera(2*Math.atan(Math.tan(55*Math.PI/360)/1.5)*180/Math.PI,1.5,.1,2000);
    camera.position.set(...eye);
    camera.up.set(0,width?1:0,width?0:1);
    camera.lookAt(...target);camera.updateMatrixWorld();
    lamp.position.set(eye[0]-target[0]-40,eye[1]-target[1]-52,120);
    const study=date.value==="survey";
    const repaired=date.value==="ledge";
    const when=study||repaired?"2017-07-01":date.value;
    const active=visibleRows(records,when);
    if(study&&!survey){
      const parts=data.surveyRoof!.solids.flatMap(z=>z.parts.map(p=>surface(p,z.height)));
      survey=mergeGeometries(parts);
      parts.forEach(g=>g.dispose());
    }
    const rows=[];
    for(const m of meshes){
      m.piece.geometry=study?survey!:repaired?ledge!:m.original;
      m.piece.visible=active.includes(m.record);
      m.piece.material=mode.value==="color"?m.display:m.pass;
      m.pass.uniforms.depthPass.value=mode.value==="depth";
      if(m.piece.visible)rows.push({id:m.record.id,bin:m.record.bin,code:m.code,...(study?{study:"9306"}:m.path?{path:m.path}:{})});
    }
    renderer.setClearColor(mode.value==="color"?0x112531:0);
    renderer.render(scene,camera);
    el("hold").textContent=rows.length?"":"Withheld on "+date.value;
    el("caption").textContent=(study?"2017 laser study · NOAA 9306. Stepped roof approximation. ":repaired?"Test only · 20 cm ledge joins the pilot base to the inset walls. No historical claim. ":"")+v.note;
    canvas.dataset.frame=JSON.stringify({area:data.slug,date:when,study,repaired,eye,target,up:camera.up.toArray(),
      hfov:width?0:55,width,rows,key:v.key,quaternion:camera.quaternion.toArray(),
      matrix:camera.matrixWorldInverse.toArray(),projection:camera.projectionMatrix.toArray(),calls:renderer.info.render.calls});
  }
  async function refresh(){
    stop();
    job?.abort();bitmap?.close();bitmap=undefined;
    const current=job=new AbortController();
    dialog.dataset.state="loading";
    el("error").hidden=true;el("hold").textContent="Checking sources…";
    el("credit").textContent="";el("caption").textContent="";
    delete canvas.dataset.frame;
    renderer?.clear();source();
    const signal=AbortSignal.any([current.signal,AbortSignal.timeout(20000)]);
    try {
      if(!renderer)renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,antialias:false});
      const src=ref.value==="plate"?data.bankPhoto!:data.images[Number(ref.value)];
      const [bytes]=await Promise.all([checkedBytes(src,signal),prepare(signal)]);
      const decoded=await createImageBitmap(new Blob([bytes]));
      if(signal.aborted){decoded.close();signal.throwIfAborted()}
      bitmap=decoded;
      dialog.dataset.state="ready";source();render();
    } catch {
      if(job!==current)return;
      current.abort();dialog.dataset.state="error";el("error").hidden=false;el("hold").textContent="Unavailable";
    }
  }
  let motion=0;
  function stop(){
    cancelAnimationFrame(motion);
    motion=0;
    delete dialog.dataset.motion;
  }
  function spin(direction:number){
    stop();
    if(!f.orbit||dialog.dataset.state!=="ready")return;
    const start=performance.now();
    const update=(time:number)=>{
      const angle=Math.max(0,(time-start)/50);
      if(angle>=360){stop();pose.value="wide0";source();render();return}
      const a=(360+direction*angle)%360;
      dialog.dataset.motion=String(direction);
      render(wide(f,a));
      motion=requestAnimationFrame(update);
    };
    pose.value="wide0";source();motion=requestAnimationFrame(update);
  }
  if(f.orbit){
    el("cw").onclick=()=>spin(1);
    el("ccw").onclick=()=>spin(-1);
    el("stop").onclick=()=>{
      const key=canvas.dataset.frame?JSON.parse(canvas.dataset.frame).key:"";
      stop();
      if(key.startsWith("wide"))pose.value="wide"+(Math.round(Number(key.slice(4))/30)*30%360);
      render();
    };
  }
  pose.onchange=date.onchange=mode.onchange=()=>{stop();source();render()};
  ref.onchange=refresh;
  el("trace").onclick=()=>{trace=!trace;el("trace").setAttribute("aria-pressed",String(trace));source()};
  for(const [key,n] of [["prev",-1],["next",1]] as const)el(key).onclick=()=>{
    stop();pose.selectedIndex=(pose.selectedIndex+n+list.length)%list.length;source();render();
  };
  el("retry").onclick=refresh;
  el("close").onclick=()=>dialog.close();
  dialog.onclose=()=>{
    job?.abort();job=undefined;bitmap?.close();bitmap=undefined;
    stop();ledge?.dispose();ledge=undefined;survey?.dispose();survey=undefined;dialog.dataset.state="closed";
    for(const m of meshes){
      m.original.dispose();m.piece.geometry=m.original;m.ready=false;
      m.pass.dispose();m.display.dispose();
    }
    renderer?.dispose();renderer=undefined;
  };
  function open(){
    dialog.showModal();dialog.scrollTop=0;
    void refresh();
  }
  document.getElementById("open-camera")!.onclick=open;
  return open;
}

// The pilot generator leaves the 3.6 m H-shaped base uncapped, then
// insets the brick by 20 cm. Join the actual two mesh loops in this study
// only. No lid crosses an open recess, and no survey vertex is moved.
function schoolLedge(original:T.BufferGeometry){
  const points=original.getAttribute("position");
  const xs=new Set<number>(),ys=new Set<number>();
  for(let i=0;i<points.count;i++)if(Math.abs(points.getZ(i)-3.6)<.0001){
    xs.add(points.getX(i));ys.add(points.getY(i));
  }
  const x=[...xs].sort((a,b)=>a-b),y=[...ys].sort((a,b)=>a-b);
  if([x,y].some(v=>v.length!==8||[0,2,4,6].some(i=>Math.abs(v[i+1]-v[i]-.2)>.001))){
    throw Error("School base changed");
  }
  function loop(outer:boolean){
    const [a,b,c,d]=(outer?[0,3,4,7]:[1,2,5,6]).map(i=>x[i]);
    const [p,q,r,s]=(outer?[0,2,5,7]:[1,3,4,6]).map(i=>y[i]);
    return [[a,p],[b,p],[b,q],[c,q],[c,p],[d,p],[d,s],[c,s],[c,r],[b,r],[b,s],[a,s]]
      .map(([u,v])=>new T.Vector2(u,v));
  }
  const shape=new T.Shape(loop(true));
  shape.holes.push(new T.Path(loop(false)));
  const strip=new T.ShapeGeometry(shape);
  const patch=strip.toNonIndexed().translate(0,0,3.6);
  if(!original.hasAttribute("uv"))patch.deleteAttribute("uv");
  const combined=mergeGeometries([original,patch]);
  patch.dispose();strip.dispose();
  if(!combined)throw Error("Incompatible school geometry");
  return combined;
}

export function controlEyes(data:Area){
  const f=families[data.slug];
  return poses(f,data).filter(p=>p.key.startsWith("eye")).map(p=>({
    ...p,bin:f.bins[p.key==="eye225"?1:0],name:"Control · "+p.name,
    note:"Original camera. Surrounding buildings are included where the model date permits."
  }));
}

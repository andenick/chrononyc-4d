import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
import type {Area} from "./HistoricalReview";
import {visibleRows} from "./StreetCamera";
import {bankStudy} from "./BankStudy";
import {checkedBytes,landmarkGeometry} from "./ReviewAssets";
import {controlEyes} from "./CameraReview";
import {firstCell,tiles,groundGeometry,describeGround,diagram} from "./SurveyGround";
import {mountSection,sections} from "./GradeSection";
import walk from "../../../research/r1/eighteenth/pilots/pose.json";
import pilots from "../../../research/r1/seventeenth/pilots/poses.json";
import atlas from "../../../research/r1/seventeenth/atlas/poses.json";
import "./street-context.css";

type Entry=Area["records"][number];
type View={grid?:string;key:string;bin:string;eye:number[];target:number[];name:string;note:string};
type XY=[number,number];
const places:Record<string,string>={charlotte_st:"Charlotte Street",eastern_pkwy:"Eastern Parkway",union_square:"Union Square",astoria_33_31:"Astoria"};
const hfov=55*Math.PI/180;

function contains(row:Entry,x:number,y:number){
  function inside(ring:XY[]){
    let hit=false;
    for(let i=0,j=ring.length-1;i<ring.length;j=i++){
      const [u,v]=ring[i],[a,b]=ring[j];
      if((v>y)!==(b>y)&&x<(a-u)*(y-v)/(b-v)+u)hit=!hit;
    }
    return hit;
  }
  return row.parts?.some(([outer,...holes])=>inside(outer)&&!holes.some(inside));
}

// One-based indices are local to a pinned scene. BIN alone is ambiguous.
type Study={bin:string;geo?:T.BufferGeometry};
async function studyGeometry(data:Area,bin:string,signal:AbortSignal):Promise<Study>{
  const r=data.records.find(row=>row.bin===bin)!;
  if(data.slug==="astoria_33_31")return {bin};
  if(data.bankPhoto)return {bin,geo:bankStudy(r.parts![0][0],r.height!)};
  const src=r.studies?.find(m=>m.year===1941)??{path:r.mesh!,sha256:r.mesh_sha256!};
  const geo=await landmarkGeometry(src,signal,name=>new T.Color(
    name.includes("bronze")?0x90653f:name.includes("iron")?0x382f2c:
    name.includes("brick")?0xc47752:name.includes("limestone")?0xffe7be:0x938d80));
  return {bin,geo};
}

function blocks(data:Area,date:string,study?:Study){
  const admitted=new Set(visibleRows(data.records,date));
  const parts:T.BufferGeometry[]=[];
  function add(volume:T.BufferGeometry,code:number){
    const count=volume.getAttribute("position").count;
    volume.setAttribute("serial",new T.BufferAttribute(new Float32Array(count).fill(code),1));
    volume.deleteAttribute("uv");
    if(!volume.hasAttribute("color"))volume.setAttribute("color",new T.BufferAttribute(new Float32Array(count*3),3));
    parts.push(volume);
  }
  const rows=data.records.flatMap((r,i)=>{
    if(!admitted.has(r)||!r.parts||!r.height||r.height<=0)return [];
    if(study&&!study.geo&&r.bin!==study.bin)return [];
    if(study?.geo&&study.bin===r.bin)add(study.geo.clone(),i+1);
    else for(const poly of r.parts){
      const [shell,...holes]=poly.map(path=>path.map(([x,y])=>new T.Vector2(x,y)));
      const shape=new T.Shape(shell);
      shape.holes.push(...holes.map(path=>new T.Path(path)));
      const volume=new T.ExtrudeGeometry(shape,{depth:r.height,bevelEnabled:false});
      add(volume,i+1);
    }
    return [{id:r.id,bin:r.bin??"",code:i+1}];
  });
  const geo=parts.length?mergeGeometries(parts):new T.BufferGeometry();
  parts.forEach(p=>p.dispose());
  if(!geo)throw Error("Geometry merge");
  return {geo,rows};
}

function district(canvas:HTMLCanvasElement,data:Area){
  const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,antialias:false});
  const camera=new T.PerspectiveCamera(2*Math.atan(Math.tan(hfov/2)/1.5)*180/Math.PI,1.5,.1,2000);
  camera.up.set(0,0,1);
  const scene=new T.Scene();
  const uniforms={pass:{value:0},focusCode:{value:0},picked:{value:0}};
  const material=new T.ShaderMaterial({
    side:T.DoubleSide,uniforms,
    vertexShader:`
      #ifdef CHECK_GRID
      attribute vec2 squareCenter;
      flat varying vec2 originXY;
      #endif
      attribute float serial; attribute vec3 color;
      varying vec3 pigment; varying float z; varying vec3 n; varying float id;
      void main(){
        #ifdef CHECK_GRID
        originXY=squareCenter;
        #endif
        vec4 p=modelViewMatrix*vec4(position,1.);
        pigment=color; n=normal; z=-p.z; id=serial;
        gl_Position=projectionMatrix*p;
      }`,
    fragmentShader:`varying vec3 pigment; varying float z; varying vec3 n; varying float id;
      #ifdef CHECK_GRID
      flat varying vec2 originXY;
      uniform vec2 rayScale;
      #endif
      uniform int focusCode; uniform int picked; uniform int pass;
      void main(){
        #ifdef CHECK_GRID
        // Recover the pixel-center ray used to decode the forward depth.
        // Grazing triangles can shade fragments beyond their assigned 2 m cell.
        vec2 ndc=gl_FragCoord.xy/vec2(360.,240.)-1.;
        vec3 ray=vec3(ndc*rayScale,-1.)*mat3(viewMatrix);
        vec2 offsetXY=cameraPosition.xy+ray.xy*z-originXY;
        if(any(greaterThan(abs(offsetXY),vec2(1.01))))discard;
        #endif
        int code=int(floor(id+.5));
        if(pass!=0){
          int i=pass==1?code:int(floor(z*1000.+.5));
          gl_FragColor=vec4(vec3((i>>16)&255,(i>>8)&255,i&255)/255.,1.);
          return;
        }
        vec3 ink=code==picked?vec3(.32,.94,.85):code==focusCode?vec3(1.,.69,.31):vec3(.65,.77,.83);
        if(code!=picked&&length(pigment)>0.)ink=pow(pigment,vec3(.4545));
        float light=.72+.28*dot(normalize(n),normalize(vec3(-.62,-.42,.65)));
        gl_FragColor=vec4(mix(ink*light,vec3(.85,.91,.92),smoothstep(22.,430.,z)*.8),1.);
      }`
  });
  const mesh=new T.Mesh(new T.BufferGeometry(),material);
  const bounded=material.clone();
  const projection=camera.projectionMatrix.elements;
  bounded.uniforms={...uniforms,rayScale:{value:new T.Vector2(1/projection[0],1/projection[5])}};
  bounded.defines={CHECK_GRID:1};
  const ground=new T.Mesh(new T.BufferGeometry(),material);
  ground.visible=false;
  scene.add(mesh,ground);
  let patch="";
  let last="",rows:ReturnType<typeof blocks>["rows"]=[];
  const read=new Uint8Array(4);
  function pick(x:number,y:number){
    const gl=renderer.getContext();
    gl.readPixels(x,479-y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,read);
    return read[0]*65536+read[1]*256+read[2];
  }
  function draw(view:View,date:string,mode:string,selected:number,study?:Study,sample?:XY,terrain=false){
    const revision=date+(study?.bin??"");
    if(revision!==last){
      const b=blocks(data,date,study);
      mesh.geometry.dispose();mesh.geometry=b.geo;mesh.visible=!!b.rows.length;rows=b.rows;last=revision;
    }
    const {key,eye,target}=view;
    const gridKey=(view.grid??"")+key;
    if(terrain&&patch!==gridKey){
      ground.geometry.dispose();
      ground.material=view.grid?bounded:material;
      ground.geometry=groundGeometry(view);patch=gridKey;
    }
    ground.visible=terrain;
    camera.position.fromArray(eye);
    camera.lookAt(new T.Vector3().fromArray(target));camera.updateMatrixWorld();
    const focus=rows.find(r=>r.bin===view.bin)?.code??0;
    uniforms.focusCode.value=focus;
    uniforms.picked.value=selected;
    function pass(i:number){
      uniforms.pass.value=i;
      renderer.setClearColor(i?0:0x162f41);
      renderer.render(scene,camera);
    }
    pass(1);
    const center=pick(360,240),chosen=sample?pick(...sample):selected;
    const inside=rows.filter(r=>contains(data.records[r.code-1],eye[0],eye[1])&&data.records[r.code-1].height!>eye[2]);
    uniforms.picked.value=chosen;
    if(mode!=="id")pass(mode==="depth"?2:0);
    canvas.dataset.frame=JSON.stringify({area:data.slug,date,eye,target,key,up:[0,0,1],hfov:55,width:0,...(terrain?{terrain:tiles(view).length,grid:view.grid}:{}),rows,center,inside,focus,alternative:study?.bin??"",
      quaternion:camera.quaternion.toArray(),matrix:camera.matrixWorldInverse.toArray(),projection:camera.projectionMatrix.toArray(),calls:renderer.info.render.calls});
    return {drawn:rows,center,inside,chosen,focus};
  }
  return {draw,dispose(){ground.geometry.dispose();mesh.geometry.dispose();bounded.dispose();material.dispose();renderer.dispose()}};
}

export function mountContext(data:Area,embedded:boolean){
  const views:View[]=[...[...pilots,...atlas].filter(p=>p.area===data.slug),...controlEyes(data)];
  if(data.bankPhoto)views.push({...views.find(v=>v.key==="bankcorner")!,
    name:"East 15th · second angle",key:"sensitivity",eye:[29,-55,1.65],
    note:"Virtual camera test suggested after seeing the print. No verified camera calibration or field access."});
  const dialog=document.createElement("dialog");
  dialog.id="street-context";dialog.setAttribute("aria-labelledby","q-title");
  dialog.innerHTML=`<header><div><small>CHRONONYC &nbsp; / &nbsp; PRIVATE STUDY</small><h2 id="q-title">Street sightlines</h2></div>
    <select id="q-area" aria-label="Area"></select><button id="q-close">Close</button></header>
    <nav><select id="q-pose" aria-label="Street position"></select>
      <div id="q-years"></div></nav>
    <div class="q-row q-lab"><button id="q-study" aria-pressed="false"></button>
      <button id="q-plate" aria-pressed="false" hidden>1907 photo</button>
      <button id="q-fit" aria-pressed="true">Fit footprint</button>
      <button id="q-section" aria-expanded="false" aria-controls="q-profile">Ground profile</button>
      <span id="q-scope"></span></div>
    <section id="q-profile" hidden></section>
    <div class="q-grid">
      <section><div class="q-row"><b>01 &nbsp; Street model</b>
        <select id="q-mode" aria-label="Model rendering"><option value="color">Surface</option>
        <option value="id">ID bytes</option><option value="depth">Depth bytes</option></select></div>
        <canvas width="720" height="480" id="q-model" aria-label="Tap to inspect a building"></canvas>
        <p id="q-status" role="status"></p><p id="q-note"></p>
      </section>
      <section><div class="q-row"><b id="q-reference">02 &nbsp; Aerial</b>
        <button id="q-lines" aria-pressed="true">Sightline</button></div>
        <canvas width="720" height="480" id="q-map" aria-label="Projected aerial with camera position"></canvas>
        <p id="q-credit"></p><p id="q-terms">NYC OTI · CC BY 4.0 · Projected crop. North follows the local grid. Ground alignment is provisional.</p>
      </section>
    </div>
    <section id="q-strip" hidden></section>
    <div id="q-pick"><select id="q-record" aria-label="Inspect building"></select>
      <span id="q-info" aria-live="polite"></span></div>
    <p>July 1 model · 1.65 m nominal eye · 55° horizontal view. Baseline footprints use one height each. The map shows record outlines, including during pilot comparisons. Missing volumes can reflect evidence holds or incomplete coverage. No historical grade, tree cover, traffic or access verified.</p>
    <details><summary>How to read the passes</summary><p>Gold marks the intended footprint where available. Teal marks a selection. The center reading is the first surface at pixel (360, 240). The white sector shows the horizontal search direction on level ground. ID and forward depth appear as raw RGB bytes, with black for background. Depth is rounded to millimetres. Edges can select a neighboring building or jump tens of metres.</p></details>
    <button id="q-retry" hidden>Retry view</button>`;
  document.body.append(dialog);
  const el=<E extends HTMLElement=HTMLElement>(key:string)=>dialog.querySelector("#q-"+key) as E;
  const select=(k:string)=>el<HTMLSelectElement>(k);
  const area=select("area"),pose=select("pose"),mode=select("mode"),record=select("record");
  const canvas=el<HTMLCanvasElement>("model"),map=el<HTMLCanvasElement>("map"),ctx=map.getContext("2d",{willReadFrequently:true})!;
  const row=(code:number)=>data.records[code-1];
  const label=(code:number)=>code?row(code).name+(row(code).bin?" · "+row(code).bin:""):"No modeled surface";
  const profile=el("profile"),toggle=el("section");
  const section=mountSection(profile,()=>{if(chosen>=firstCell)chosen=0;render()});
  const terrain=()=>!profile.hidden&&section.terrain();
  const initial=new URLSearchParams(location.search).get("grade")==="1";
  function current(){
    const v=views[pose.selectedIndex];
    const r=sections[v.key];
    if(!profile.hidden&&r)return {...v,grid:section.grid()?data.slug:undefined,eye:[v.eye[0],v.eye[1],section.height(r)]};
    return v;
  }
  let job:AbortController|undefined,bitmap:ImageBitmap|undefined,model:ReturnType<typeof district>|undefined;
  let year=2024,chosen=0,lines=true,fit=true,alternative=false,plate=false;
  let study:Study|undefined;
  const isolate=data.slug==="astoria_33_31";
  el("study").textContent=isolate?"Hide neighbors":data.bankPhoto?"Test colonnade":"Compare pilot mesh";
  el("plate").hidden=!data.bankPhoto;
  function reset(){
    alternative=plate=false;chosen=0;
    el("study").setAttribute("aria-pressed","false");
    el("plate").setAttribute("aria-pressed","false");
  }
  for(const [slug,title] of Object.entries(places))area.add(new Option(title,slug));
  area.value=data.slug;
  area.onchange=()=>location.assign("?sight=1"+(profile.hidden?"":"&grade=1")+(embedded?"#":"&review=")+area.value);
  for(const v of views)pose.add(new Option(v.name,v.key));
  function expand(show:boolean){
    if(data.slug===walk.area&&show===!views.includes(walk)){
      if(show){views.push(walk);pose.add(new Option(walk.name,walk.key))}
      else{
        if(pose.value===walk.key)pose.selectedIndex=0;
        pose.remove(views.length-1);views.pop();
      }
    }
    if(!show){section.reset();if(chosen>=firstCell)chosen=0}
    profile.hidden=!show;
    toggle.setAttribute("aria-expanded",String(show));
    toggle.setAttribute("aria-pressed",String(show));
  }
  function sync(){
    toggle.hidden=year!==2024||!sections[pose.value];
    if(toggle.hidden)expand(false);
  }
  toggle.onclick=()=>{expand(profile.hidden);chosen=0;render()};
  expand(initial);
  for(const y of [1924,1951,1996,2024]){
    const button=document.createElement("button");
    button.textContent=String(y);button.dataset.sightYear=String(y);
    button.onclick=()=>{year=y;sync();reset();void refresh()};
    el("years").append(button);
  }
  function mapView(focus:number,point?:number){
    if(!bitmap)return;
    if(plate){
      const s=Math.min(720/bitmap.width,480/bitmap.height);
      ctx.clearRect(0,0,720,480);
      ctx.drawImage(bitmap,(720-bitmap.width*s)/2,0,bitmap.width*s,bitmap.height*s);
      el("credit").textContent="Wurts Bros. · Architecture, May 1907, XLI. Internet Archive · US public domain. Camera unknown.";
      delete map.dataset.box;
      return;
    }
    const {eye:[u,v],target:[a,b]}=current();
    const x=(u+a)/2,y=(v+b)/2;
    let width=Math.max(94,Math.ceil(Math.hypot(a-u,b-v)*3.6));
    if(fit){
      // Keep one window across epochs, including withheld dates.
      const target=data.records.find(r=>r.bin===current().bin)!;
      for(const poly of target.parts!)for(const ring of poly)for(const [i,j] of ring)
        width=Math.max(width,Math.ceil(2*(Math.abs(i-x)+3)),Math.ceil(3*(Math.abs(j-y)+3)));
    }
    const [l,bot,r,t]=data.box,s=720/width;
    const X=(i:number)=>360+(i-x)*s,Y=(j:number)=>240+(y-j)*s;
    ctx.clearRect(0,0,720,480);
    ctx.drawImage(bitmap,X(l),Y(t),(r-l)*s,(t-bot)*s);
    map.dataset.box=JSON.stringify([x,y,width]);
    el("credit").textContent=width+" m across · "+(lines?"Camera dot → aim point. Outlines follow the model year.":"Clean aerial");
    if(!lines)return;
    for(const code of [focus,chosen])if(code&&code<firstCell){
      const ink=code===chosen?"#48ffda":"#ffb643";
      ctx.strokeStyle=ink;ctx.lineWidth=3;
      for(const poly of row(code).parts!){
        ctx.beginPath();
        for(const ring of poly){
          ring.forEach(([i,j],k)=>k?ctx.lineTo(X(i),Y(j)):ctx.moveTo(X(i),Y(j)));
          ctx.closePath();
        }
        ctx.fillStyle=ink+"25";ctx.fill("evenodd");ctx.stroke();
      }
    }
    const angle=Math.atan2(v-b,a-u);
    ctx.beginPath();ctx.moveTo(X(u),Y(v));
    ctx.arc(X(u),Y(v),s*Math.hypot(a-u,b-v),angle-hfov/2,angle+hfov/2);
    ctx.closePath();ctx.fillStyle="#ffffff27";ctx.fill();
    ctx.strokeStyle="#fff";ctx.lineWidth=1.6;ctx.stroke();
    ctx.beginPath();ctx.moveTo(X(u),Y(v));ctx.lineTo(X(a),Y(b));
    for(const [w,c] of [[6,"#162c37"],[3,"white"]] as const){
      ctx.lineWidth=w;ctx.strokeStyle=c;ctx.stroke();
    }
    if(terrain())for(const {points,code,t} of tiles(current())){
      ctx.beginPath();
      points.forEach(([i,j],k)=>k?ctx.lineTo(X(i),Y(j)):ctx.moveTo(X(i),Y(j)));
      ctx.closePath();
      ctx.fillStyle=code===chosen?"#ffae40":section.grid()?"#5aeacb79":t?"#388e98ad":"#65e7cbbf";
      ctx.strokeStyle="#102e38";ctx.lineWidth=.75;ctx.fill();ctx.stroke();
    }
    if(point!==undefined){
      ctx.beginPath();ctx.arc(X(u+(a-u)*point),Y(v+(b-v)*point),8,0,2*Math.PI);
      ctx.fillStyle="#ffb555";ctx.fill();ctx.strokeStyle="#301b12";ctx.lineWidth=3;ctx.stroke();
    }
    for(const [i,j,k] of [[u,v,10],[a,b,5]]){
      ctx.beginPath();ctx.arc(X(i),Y(j),k,0,2*Math.PI);
      ctx.fillStyle="white";ctx.fill();ctx.strokeStyle="#092636";ctx.lineWidth=3;ctx.stroke();
    }
  }

  function render(sample?:XY){
    if(!model||dialog.dataset.state!=="ready")return;
    const view=current();
    const {drawn,center,inside,chosen:picked,focus}=model.draw(view,year+"-07-01",mode.value,chosen,study,sample,terrain());
    chosen=picked;
    const revision=year+(study?.bin??"")+(terrain()?view.key+(view.grid??""):"");
    if(record.dataset.year!==revision){
      record.replaceChildren(new Option("Inspect a building…","0"));
      for(const item of drawn)record.add(new Option(label(item.code),String(item.code)));
      if(terrain())for(const tile of tiles(view)){
        record.add(new Option(view.grid?"Grid · E "+tile.s+" · N "+tile.t:"Ground · "+tile.s+" m · "+(tile.t===0?"center":tile.t<0?"right":"left"),String(tile.code)));
      }
      record.dataset.year=revision;
    }
    record.value=String(chosen);
    const status=el("status");
    status.dataset.warn=String(!!inside.length||!focus||center!==focus);
    status.textContent=inside.length?"Blocked · inside "+label(inside[0].code):
      center>=firstCell?describeGround(view,center):(focus?"":"Subject withheld · ")+"Center · "+label(center);
    el("scope").textContent=study?
      isolate?"Isolation only · blockers removed. Positions may be inside neighboring buildings.":
      data.bankPhoto?"Proportion study · four columns, five side openings. Dimensions estimated. Rear height disputed.":
      "Schematic pilot on 2024 surroundings. Compare the footprint difference. Doors and ground level unverified.":
      year===2024?"Surrounding volumes included.":"Fixed virtual position · use 2024 to compare alternate models.";
    el("note").textContent=(year!==2024?"Present-day camera coordinates. ":"")+
      (view.key==="north31"&&year===2024?"33-03 hides part of the side wall. ":"")+
      (view.key==="bxFront"?"Virtual only · inside a dedicated children’s area in Boxcar Playground. ":"")+(year!==2024&&data.bankPhoto?"The modern L includes a 1955 addition. The earlier footprint is unresolved.":view.note);
    el("info").textContent=chosen>=firstCell?describeGround(view,chosen):chosen?row(chosen).height+" m · "+row(chosen).source+" · "+(row(chosen).bbl||"Lot unknown"):
      terrain()?tiles(view).length+" ground squares · select one to inspect the 2017 returns.":
      drawn.length+" eligible volumes · tap the street model or choose a record.";
    el("strip").hidden=!terrain();
    if(terrain())el("strip").innerHTML=diagram(view,chosen);
    mapView(focus,profile.hidden?undefined:section.draw(view.key));
  }
  async function refresh(){
    job?.abort();bitmap?.close();bitmap=undefined;
    if(!section.grid()||chosen<firstCell)chosen=0;
    study?.geo?.dispose();study=undefined;
    if(data.bankPhoto){
      if(current().key==="sensitivity"&&year!==2024)pose.value="bankcorner";
      pose.options[views.length-1].hidden=pose.options[views.length-1].disabled=year!==2024;
    }
    el("study").hidden=year!==2024;
    el("fit").hidden=el("lines").hidden=plate;
    el("terms").hidden=plate;
    const active=job=new AbortController();
    dialog.dataset.state="loading";el("retry").hidden=true;
    delete canvas.dataset.frame;
    ctx.clearRect(0,0,720,480);
    el("reference").textContent=plate?"02  /  Wurts · 1907":"02  /  "+year+" aerial";
    el("status").textContent="Checking sources…";
    el("years").querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.sightYear===String(year))));
    try{
      const signal=AbortSignal.any([active.signal,AbortSignal.timeout(20000)]);
      const bytes=await checkedBytes(plate?data.bankPhoto!:data.images[year],signal);
      const img=await createImageBitmap(new Blob([bytes]));
      if(signal.aborted){img.close();signal.throwIfAborted()}
      bitmap=img;
      if(alternative){
        const result=await studyGeometry(data,current().bin,signal);
        if(signal.aborted){result.geo?.dispose();signal.throwIfAborted()}
        study=result;
      }
      model??=district(canvas,data);
      dialog.dataset.state="ready";render();
    }catch{
      if(job!==active)return;
      dialog.dataset.state="error";el("retry").hidden=false;
      el("status").textContent="Study unavailable. Check the source and WebGL.";
    }
  }
  canvas.onclick=e=>{
    const rect=canvas.getBoundingClientRect();
    const x=Math.floor((e.clientX-rect.left)*720/rect.width),y=Math.floor((e.clientY-rect.top)*480/rect.height);
    if(x>=0&&y>=0&&x<720&&y<480)render([x,y]);
  };
  pose.onchange=()=>{
    sync();
    if(!section.grid()||chosen<firstCell)chosen=0;
    if(dialog.dataset.state!=="ready"||(alternative&&study?.bin!==current().bin))void refresh();
    else render();
  };
  el("study").onclick=()=>{
    alternative=!alternative;
    el("study").setAttribute("aria-pressed",String(alternative));
    void refresh();
  };
  el("fit").onclick=()=>{fit=!fit;el("fit").setAttribute("aria-pressed",String(fit));render()};
  el("plate").onclick=()=>{plate=!plate;el("plate").setAttribute("aria-pressed",String(plate));void refresh()};
  mode.onchange=()=>render();
  el("strip").onclick=e=>{
    const cell=(e.target as Element).closest("[data-code],[data-plan]");
    if(cell){chosen=Number(cell.getAttribute("data-code")??cell.getAttribute("data-plan"));render()}
  };
  record.onchange=()=>{chosen=Number(record.value);render()};
  el("lines").onclick=()=>{lines=!lines;el("lines").setAttribute("aria-pressed",String(lines));render()};
  el("close").onclick=()=>dialog.close();
  el("retry").onclick=refresh;
  dialog.onclose=()=>{
    job?.abort();job=undefined;bitmap?.close();bitmap=undefined;
    study?.geo?.dispose();study=undefined;model?.dispose();model=undefined;dialog.dataset.state="closed";
  };
  const open=()=>{dialog.showModal();dialog.scrollTop=0;void refresh()};
  document.getElementById("open-context")!.onclick=open;
  return open;
}

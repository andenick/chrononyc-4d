import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
import {landmarkGeometry} from "./ReviewAssets";
import {eligible,type DatedShape} from "./SceneDates";
import {withheld} from "./EvidenceHolds";
import {upperSurface,cutaway} from "./HeightSection";
import "./sightlines.css";

type XY=[number,number];
type XYZ=[number,number,number];
type Pose={eye:XYZ;aim:XYZ;spec:[number,number,number,number,number];hfov:number;wgs84:XY};
type Shape={height:number;parts:XY[][][]};
type Record3D=DatedShape & Partial<Shape> & {mesh?:string;mesh_sha256?:string;hip?:XYZ[]};
type Survey={payload:string;sha256:string;ground:number;first:number;base:number};
type Area={title:string;focus:string;anchor:XY;north:number;width:number;span:number;bins:string[];
  records:Record3D[];poses:Record<string,Pose>;photos:Record<string,string>;surveys:Record<string,Survey>;
  streets:{kind:string;paths:XY[][];ft?:number;id?:string;source_id?:string}[];solids:Shape[]};
type Packet={accepted:false;public:false;preview:boolean;areas:Record<string,Area>};
const label:Record<string,string>={high:"High · control",eye:"Eye level",study:"Second position",
  plaza:"Street test · failed",landing:"Near steps · 60 m",inset:"Plaza test · 27 m",orbit:"Rotate around site"};
const text:Record<string,string>={
  charlotte_st:"Turn to 90° in Section to see the lower central projection between the wings. The school survey reports snow in February 2026. Neither laser flight dates that snow or establishes the 1920s roof.",
  eastern_pkwy:"Compare the original round drum with the two higher masses in the survey. The Library held a public inspection on February 1, 1941. Limited service followed on February 3. The study omits steps, glazing and portal detail. The apparent notch at 72 m is a modeling boundary. Entry heights have large errors. Use Original for the schematic stairs. Neither flight dates the roof to opening day.",
  union_square:"Compare the low wings and the raised central roof with the uniform height. Returns beside the eaves may lie outside the city outline. The street survey omits much of the park canopy.",
  astoria_33_31:"Locate the four corners of 33rd Street at 31st Avenue. The original heights remain unchanged. Hide nearby models to isolate all four. Canopy and service equipment can rise above a roof."
};
const layerNames:Record<string,string>={old:"Original · 2026 proxy",study:"Study · 2026 proxy",both:"Study + returns",points:"Laser returns",section:"3 m slice"};
const surveyNames:Record<string,string>={"9306":"NYC · 2017","4920":"Post Sandy · 2013–14"};
const byId=<E extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as E;
const select=(id:string)=>byId<HTMLSelectElement>(id);
const check=(id:string)=>byId<HTMLInputElement>(id);
const degrees=Math.PI/180;
const width=900,height=560;
const v3=(v:XYZ)=>new T.Vector3(...v);

function solids(shape:Shape){
  return shape.parts.map(poly=>{
    const [shell,...holes]=poly.map(r=>r.map(p=>new T.Vector2(...p)));
    const path=new T.Shape(shell);
    path.holes.push(...holes.map(h=>new T.Path(h)));
    return new T.ExtrudeGeometry(path,{depth:shape.height,bevelEnabled:false});
  });
}

function merged(parts:T.BufferGeometry[],color:number){
  for(const g of parts){
    g.deleteAttribute("uv");
    g.computeVertexNormals();
  }
  const geometry=mergeGeometries(parts);
  if(!geometry)throw Error("Incompatible faces");
  parts.forEach(g=>g.dispose());
  return new T.Mesh(geometry,new T.MeshStandardMaterial({
    color,side:T.DoubleSide,flatShading:true,roughness:.94
  }));
}

async function models(area:Area){
  const context:T.BufferGeometry[]=[],old:T.BufferGeometry[]=[],study:T.BufferGeometry[]=[];
  const signal=AbortSignal.timeout(60000);
  const footprints:Shape[]=[];
  for(const r of area.records){
    if(!r.height||!r.parts?.length||withheld.has(r.id)||!eligible(r,"2026-07-15"))continue;
    if((r.built&&r.built>=2026)||r.start==="2026-01-01")continue;
    const focus=area.bins.includes(r.bin??"");
    const shape={height:r.height,parts:r.parts};
    const base=r.mesh?[await landmarkGeometry({path:r.mesh,sha256:r.mesh_sha256!},signal)]:solids(shape);
    if(!focus){context.push(...base);continue}
    footprints.push(shape);
    old.push(...base);
    if(area.solids.length)continue;
    if(r.hip){
      study.push(...solids({...shape,height:5.7}));
      const mesh=new T.BufferGeometry();
      mesh.setAttribute("position",new T.Float32BufferAttribute(r.hip.flat(),3));
      study.push(mesh);
    }else if(r.bin==="2009865"){
      study.push(...solids(shape));
    }else study.push(...base.map(g=>g.clone()));
  }
  if(area.solids.length)study.push(...area.solids.flatMap(solids));
  if(footprints.length!==area.bins.length)throw Error("Target not located");
  return {old:merged(old,0xe7a261),study:merged(study,0xe7a261),context:merged(context,0x8b9aa2),footprints};
}

async function returns(area:Area, survey:Survey){
  const bytes=Uint8Array.from(atob(survey.payload),c=>c.charCodeAt(0));
  const digest=await crypto.subtle.digest("SHA-256",bytes);
  if(Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,"0")).join("")!==survey.sha256||
      bytes.length!==6*(survey.ground+survey.first))throw Error("Point mismatch");
  const raw=new DataView(bytes.buffer);
  const xyz=new Float32Array(bytes.length/2),rgb=new Float32Array(xyz.length);
  const ground=new T.Color(0x68d7bf),low=new T.Color(0xff9456),high=new T.Color(0xfff3b4);
  for(let i=0;i<xyz.length;i+=3){
    const z=raw.getInt16(i*2+4,true)/100;
    xyz[i]=raw.getInt16(i*2,true)/100+area.anchor[0];
    xyz[i+1]=raw.getInt16(i*2+2,true)/100+area.anchor[1];
    xyz[i+2]=z;
    const w=T.MathUtils.clamp(z/30,0,1);
    if(i<survey.ground*3)ground.toArray(rgb,i);
    else{
      rgb[i]=low.r+(high.r-low.r)*w;
      rgb[i+1]=low.g+(high.g-low.g)*w;
      rgb[i+2]=low.b+(high.b-low.b)*w;
    }
  }
  const geom=new T.BufferGeometry();
  geom.setAttribute("position",new T.BufferAttribute(xyz,3));
  geom.setAttribute("color",new T.BufferAttribute(rgb,3));
  const cloud=new T.Points(geom,new T.PointsMaterial({
    size:2.2,vertexColors:true,sizeAttenuation:false,depthTest:true
  }));
  cloud.renderOrder=2;
  return {cloud,xyz};
}

function button(group:string,value:string,title:string,action:()=>void){
  const b=document.createElement("button");
  b.textContent=title;b.value=value;
  b.onclick=action;
  byId(group).append(b);
}
function mark(group:string,value:string){
  byId(group).querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.value===value)));
}

export async function start(packet:Packet){
  const slug=location.hash.slice(1)||"union_square";
  if(packet.public!==false||packet.accepted!==false||!Object.hasOwn(packet.areas,slug))throw Error("Invalid study");
  const area=packet.areas[slug];
  if(packet.preview)byId("private").textContent="Private draft";
  const stage=byId<HTMLCanvasElement>("scene"), plan=byId<HTMLCanvasElement>("plan");
  const ctx=plan.getContext("2d")!;
  const renderer=new T.WebGLRenderer({canvas:stage,preserveDrawingBuffer:true,antialias:true});
  renderer.setSize(width,height,false);
  const scene=new T.Scene();
  const background=new T.Color(0x142531);
  scene.background=background;
  const sun=new T.DirectionalLight(0xfff4db,2.25);
  sun.position.set(-3,-5,6);
  const sky=new T.HemisphereLight(0xffffff,0xa7b0aa,1.58);
  sky.position.set(0,0,1);
  const shapes=await models(area);
  const skies=new Map<string,Awaited<ReturnType<typeof returns>>>();
  const photos=new Map<string,HTMLImageElement>();
  scene.add(sun,sky,shapes.old,shapes.study,shapes.context);
  const [cx,cy]=area.anchor;
  for(const id of ["9306","4920"]){
    if(!area.surveys[id])continue;
    const entry=await returns(area,area.surveys[id]);
    skies.set(id,entry);
    scene.add(entry.cloud);
    select("survey").add(new Option(surveyNames[id],id));
  }
  for(const [key,src] of Object.entries(area.photos)){
    const img=new Image();img.src="data:image/png;base64,"+src;
    await img.decode();
    if(img.naturalWidth!==900||img.naturalHeight!==560)throw Error("Invalid plan");
    photos.set(key,img);
    button("years",key,key,()=>{year=key;draw()});
  }
  const grid=new T.GridHelper(400,40,0x566576,0x354655);
  grid.rotation.x=Math.PI/2;grid.position.set(cx,cy,-.04);
  scene.add(grid);
  byId("title").textContent=area.focus;
  byId("notes").textContent=text[slug];
  byId("code").textContent="Sightlines  /  "+area.title;
  for(const [key,s] of Object.entries(packet.areas))button("areas",key,s.title,()=>location.hash=key);
  mark("areas",slug);
  window.addEventListener("hashchange",()=>location.reload());
  let mode="both",year="2024",lost=false;
  const pose=select("pose"),angle=check("angle");
  for(const key of [...Object.keys(area.poses).filter(k=>!k.startsWith("o")),"orbit"])
    pose.add(new Option(label[key],key));
  pose.value="orbit";
  angle.value=slug==="eastern_pkwy"?"300":"150";
  select("survey").value="9306";
  byId("mode").querySelectorAll("button").forEach(b=>b.onclick=()=>{mode=b.value;draw()});
  function planView(p:Pose,bearing:number){
    ctx.drawImage(photos.get(year)!,0,0);
    const scale=width/area.width,cs=Math.cos(area.north),sn=Math.sin(area.north);
    const pixel=(v:XY|XYZ):XY=>[width/2+scale*((v[0]-cx)*cs-(v[1]-cy)*sn),
      height/2-scale*((v[0]-cx)*sn+(v[1]-cy)*cs)];
    const line=(ring:XY[])=>{
      ctx.moveTo(...pixel(ring[0]));
      for(const point of ring.slice(1))ctx.lineTo(...pixel(point));
    };
    if(check("streets").checked){
      for(const type of ["plaza","sidewalk","roadbed","curb","ramp"]){
        for(const feature of area.streets){
          if(feature.kind!==type)continue;
          ctx.beginPath();
          for(const path of feature.paths){
            if(type==="ramp")ctx.arc(...pixel(path[0]),8,0,2*Math.PI);
            else line(path);
          }
          if(type==="curb"){
            ctx.strokeStyle="#51f8d7";ctx.lineWidth=3;ctx.stroke();
          }else{
            ctx.fillStyle=type==="plaza"?"#9690f853":type==="sidewalk"?"#dcfbe552":type==="ramp"?"#ffcf54":"#17245055";
            ctx.fill("evenodd");
            if(type==="ramp"){ctx.strokeStyle="#162f3b";ctx.lineWidth=2;ctx.stroke()}
          }
        }
      }
    }
    if(check("outline").checked)for(const f of shapes.footprints){
      for(const poly of f.parts){
        ctx.beginPath();
        for(const ring of poly)line(ring);
        ctx.fillStyle="#ff994344";ctx.fill("evenodd");
        ctx.strokeStyle="#ffae66";ctx.lineWidth=3;ctx.stroke();
      }
    }
    let beyond=false;
    if(check("ray").checked){
      const [x,y]=pixel(p.eye);
      const dx=x-width/2,dy=y-height/2;
      const ratio=Math.min(1,(width/2-13)/Math.abs(dx),(height/2-13)/Math.abs(dy));
      beyond=ratio<1;
      ctx.beginPath();ctx.moveTo(width/2,height/2);ctx.lineTo(x,y);
      ctx.strokeStyle="#102233";ctx.lineWidth=7;ctx.stroke();
      ctx.strokeStyle="#fcf9e6";ctx.lineWidth=3;ctx.stroke();
      ctx.beginPath();ctx.arc(width/2+ratio*dx,height/2+ratio*dy,10,0,2*Math.PI);
      ctx.fillStyle="#fef8db";ctx.fill();ctx.strokeStyle="#163043";ctx.lineWidth=3;ctx.stroke();
      if(mode==="section"){
        const r=bearing*degrees;
        ctx.beginPath();ctx.moveTo(450-500*Math.cos(r),280-500*Math.sin(r));
        ctx.lineTo(450+500*Math.cos(r),280+500*Math.sin(r));
        ctx.setLineDash([12,8]);ctx.strokeStyle="#fffacd";ctx.stroke();ctx.setLineDash([]);
      }
    }
    const levels=check("levels").checked&&visible.length>0;
    byId("levelsRow").hidden=byId("spot").hidden=!levels;
    if(levels){
      visible.forEach(f=>{
        ctx.beginPath();ctx.arc(...pixel(f.paths[0][0]),6,0,2*Math.PI);
        ctx.fillStyle="#ecffff";ctx.fill();ctx.strokeStyle="#183b68";ctx.lineWidth=3;ctx.stroke();
      });
      const point=visible[spot];
      ctx.beginPath();ctx.arc(...pixel(point.paths[0][0]),14,0,2*Math.PI);
      ctx.lineWidth=9;ctx.strokeStyle="#163059";ctx.stroke();
      ctx.lineWidth=5;ctx.strokeStyle="#93f2ff";ctx.stroke();
      const code=point.source_id==="0"?"source ID 0 · local key "+point.id!.split("-").slice(-2).join("-"):point.source_id;
      byId("spot").textContent="2022 spot "+code+" · "+point.ft!.toFixed(2)+" ft NAVD88. Tap near a point to select the nearest displayed mark.";
      byId("spotCount").textContent=(spot+1)+" of "+visible.length;
      plan.dataset.spot=point.id;
    }else delete plan.dataset.spot;
    byId("dates").textContent=year+" aerial"+(check("outline").checked?" · orange 2026 outlines":"")+
      (beyond?" · camera beyond map, dot at edge":"")+". Position unverified.";
    byId("key").textContent=check("streets").checked?
      "2022 planimetry · mint curbs, pale sidewalks, blue roadbeds, violet plazas. Gold rings locate DOT ramps in the 2021 release. Gaps do not imply access.":
      "Photo date and model date are independent. Earlier pictures can predate these buildings.";
    mark("years",year);
  }

  const verify=new URL(location.href).searchParams.has("verify");
  const surfaces=(["old","study"] as const).map(k=>upperSurface(renderer,shapes[k].geometry,
    cx,cy,area.span,verify?k:null));
  const sectionLayer=cutaway(area.span,cx,cy,surfaces[0],surfaces[1]);
  scene.add(sectionLayer.group);
  const spots=area.streets.filter(f=>f.kind==="elevation");
  let spot=0;
  function chooseSpot(delta:number){
    spot=(spot+delta+visible.length)%visible.length;draw();
  }
  const visible=spots.filter(f=>{
    const [x,y]=f.paths[0][0],dx=x-cx,dy=y-cy;
    const c=Math.cos(area.north),s=Math.sin(area.north);
    return Math.abs(dx*c-dy*s)<area.width*.485&&Math.abs(dx*s+dy*c)<area.width*.294;
  }).sort((a,b)=>{
    const distance=(v:XY)=>Math.hypot(v[0]-cx,v[1]-cy);
    return distance(a.paths[0][0])-distance(b.paths[0][0]);
  });
  byId("prevSpot").onclick=()=>chooseSpot(-1);
  byId("nextSpot").onclick=()=>chooseSpot(1);
  plan.onclick=e=>{
    if(!check("levels").checked||!visible.length)return;
    const rect=plan.getBoundingClientRect();
    const a=((e.clientX-rect.left)/rect.width-.5)*area.width;
    const b=(.5-(e.clientY-rect.top)/rect.height)*area.width*height/width;
    const lon=cx+Math.cos(area.north)*a+Math.sin(area.north)*b;
    const lat=cy-Math.sin(area.north)*a+Math.cos(area.north)*b;
    let best=Infinity;
    visible.forEach((f,i)=>{
      const [x,y]=f.paths[0][0],distance=Math.hypot(x-lon,y-lat);
      if(distance<best){best=distance;spot=i}
    });
    draw();
  };
  // Emit the actual nonindexed application geometry to the local test harness.
  if(verify){
    for(const name of ["old","study","context"] as const){
      const xyz=shapes[name].geometry.getAttribute("position").array;
      const bytes=new Uint8Array(xyz.buffer,xyz.byteOffset,xyz.byteLength);
      let binary="";
      for(let start=0;start<bytes.length;start+=8192)
        binary+=String.fromCharCode(...bytes.subarray(start,start+8192));
      const node=document.createElement("script");
      node.type="application/octet-stream";node.id="mesh-"+name;node.textContent=btoa(binary);
      document.body.append(node);
    }
  }
  function rotate(){
    const b=Number(angle.value);
    const key="o"+b;
    if(area.poses[key])return area.poses[key];
    const ref=area.poses.o0;
    const t=b*degrees+area.north;
    const radius=Math.hypot(ref.eye[0]-cx,ref.eye[1]-cy);
    // Between the fixed checks the control interpolates a circle in the scene grid.
    return {...ref,eye:[cx+radius*Math.sin(t),cy+radius*Math.cos(t),ref.eye[2]] as XYZ,
      spec:[b,...ref.spec.slice(1)] as Pose["spec"]};
  }
  const locationNotes:Record<string,Record<string,string>>={
    eastern_pkwy:{
      eye:"Camera between modeled surfaces at the original entrance. The nearest face depends on the model. No usable street view established.",
      study:"72 m from target, on the mapped plaza near a grade change. The stairs and entrance height remain uncertain.",
      landing:"60 m from target, on a flatter patch of the mapped plaza. The approach and public access remain unverified."},
    charlotte_st:{eye:"Projects onto a mapped 2022 sidewalk. A clear route to the school is unverified."},
    union_square:{
      high:"Original camera inside a neighboring envelope. Try Second position to inspect the pavilion.",
      study:"The revised aerial camera is above the street edge. This is a synthetic overview.",
      plaza:"In the mapped 17th Street roadbed. This is a rejected location.",
      inset:"Projects inside the North Plaza boundary. Public access on the study date is unknown.",
      eye:"This position falls inside the North Plaza boundary. Access is unverified."},
    astoria_33_31:{
      eye:"This position falls in the mapped roadway. It is a sightline test only.",
      study:"Projects onto a mapped sidewalk. The camera does not establish curb or doorway height."}
  };
  const local=new Map<string,{n:number;z:number}>();
  function gradeAt(p:Pose,id:string){
    const key=pose.value+id;
    if(!local.has(key)){
      const {xyz}=skies.get(id)!;
      const heights=[];
      for(let i=0;i<area.surveys[id].ground*3;i+=3)
        if((xyz[i]-p.eye[0])**2+(xyz[i+1]-p.eye[1])**2<=2.25)heights.push(xyz[i+2]);
      heights.sort((a,b)=>a-b);
      const n=heights.length;
      local.set(key,{n,z:n?(heights[(n-1)>>1]+heights[n>>1])/2:0});
    }
    return local.get(key)!;
  }

  function draw(){
    if(lost)return;
    const orbit=pose.value==="orbit";
    const p=orbit?rotate():area.poses[pose.value];
    const id=select("survey").value;
    const section=mode==="section";
    const photoOnly=mode==="points";
    const scan=section||photoOnly||mode==="both";
    const subject=mode==="old"?shapes.old:shapes.study;
    const bearing=p.spec[0],theta=bearing*degrees+area.north;
    const grade=!orbit&&p.eye[2]===1.65?gradeAt(p,id):null;
    check("grade").disabled=section||!grade||grade.n<5;
    if(check("grade").disabled)check("grade").checked=false;
    const eye=v3(p.eye);
    if(check("grade").checked)eye.z+=grade!.z;
    const aim=v3(p.aim);
    check("context").disabled=photoOnly||section;
    const neighbors=check("context").checked&&!check("context").disabled;
    shapes.context.visible=neighbors;
    shapes.old.visible=mode==="old";
    shapes.study.visible=!section&&!photoOnly&&!shapes.old.visible;
    const dim=mode==="both";
    shapes.study.material.color.set(dim?0xbb7850:0xe7a261);
    shapes.context.material.color.set(dim?0x344554:0x8399a0);
    for(const [s,entry] of skies){
      entry.cloud.visible=s===id&&scan;
      const m=entry.cloud.material;
      m.size=section?3:dim?(id==="9306"?1.35:2.45):id==="9306"?2.2:3.1;
      // Three compiles opaque points with OPAQUE, forcing alpha to one.
      // Changing only the blend state leaves stale opacity on a return to Overlay.
      if(m.transparent!==(dim||section)){
        m.transparent=dim||section;
        m.needsUpdate=true;
      }
      m.opacity=dim?(id==="9306"?.47:.75):1;
      m.depthTest=!dim&&!section;
      m.depthWrite=!dim&&!section;
    }
    grid.visible=!scan&&eye.z>5;
    renderer.clippingPlanes=[];
    let camera:T.Camera;
    const normal=new T.Vector3(Math.sin(theta),Math.cos(theta),0);
    sectionLayer.group.visible=section;
    if(section){
      sectionLayer.set(theta);
      const half=area.span/2;
      camera=new T.OrthographicCamera(-half,half,half*height/width,-half*height/width,.08,900);
      aim.set(cx,cy,Math.max(7,area.poses.o0.aim[2]*.9));
      eye.copy(aim).addScaledVector(normal,250);
      renderer.clippingPlanes=[1,-1].map(sign=>new T.Plane().setFromNormalAndCoplanarPoint(
        normal.clone().multiplyScalar(-sign),aim.clone().addScaledVector(normal,1.5*sign)));
    }else{
      const fov=2/degrees*Math.atan(Math.tan(p.hfov*degrees/2)*height/width);
      camera=new T.PerspectiveCamera(fov,width/height,.08,900);
    }
    camera.position.copy(eye);
    camera.up.set(0,0,1);
    camera.lookAt(aim);
    camera.updateMatrixWorld();
    renderer.render(scene,camera);
    const ray=new T.Raycaster(eye,aim.clone().sub(eye).normalize(),.08,eye.distanceTo(aim));
    function first(mesh:T.Mesh){
      const hit=ray.intersectObject(mesh,false)[0];
      return hit?.distance??null;
    }
    const target=section?null:first(subject);
    const context=section?null:first(shapes.context);
    const obstruction=context!==null&&context<(target??Infinity);
    const nearFace=Math.min(context??Infinity,target??Infinity)<2;
    let warning=locationNotes[slug]?.[pose.value]??"";
    if(section)warning="Clay and blue trace the study and original along the dashed line. Points up to 1.5 m either side can appear above the cut. Grid spacing 10 m.";
    if(orbit&&!section)warning="Rotate the view or use the slider to inspect the roof and edges. The viewpoint is synthetic.";
    if(mode==="both")warning+=" Returns show through walls.";
    if(photoOnly)warning+=" No model surfaces are shown.";
    if(!neighbors&&!section&&!photoOnly)warning+=" Surrounding models hidden.";
    if(grade&&grade.n<5&&!section)warning+=" Insufficient local ground samples.";
    if(check("grade").checked)warning+=" Eye shifted "+grade!.z.toFixed(2)+" m using "+grade!.n+" ground returns within 1.5 m.";
    if(eye.z<0)warning+=" Camera below the assumed flat base. Undersides may show.";
    byId("remark").textContent=warning;
    byId("layer").textContent=layerNames[mode]+(scan?" · "+(id==="9306"?"2017":"2013–14"):"");
    byId("badge").textContent=nearFace?"Face within 2 m":obstruction?"Obstructed in context":"";
    byId("bearing").textContent=String(bearing).padStart(3,"0")+"°";
    const data=area.surveys[id];
    byId("counts").textContent=scan?
      data.first.toLocaleString("en-US")+" first returns in amber · "+data.ground.toLocaleString("en-US")+" ground points in mint · area totals":
      "Clay shows target geometry. "+(grid.visible?"Grid interval 10 m. ":"")+"Flat base and approximate heights.";
    byId("coords").textContent=(orbit?"Synthetic orbit":p.wgs84.map(x=>x.toFixed(6)).join(", "))+
      " · "+(section?"section width "+area.span+" m":p.spec[1].toFixed(1)+" m radius · "+p.hfov+"° horizontal field")+
      " · survey ground reference "+data.base.toFixed(2)+" m NAVD88.";
    mark("mode",mode);
    planView(p,bearing);
    stage.dataset.sample=JSON.stringify({spot:plan.dataset.spot??null,slug,mode,view:orbit?"o"+angle.value:pose.value,
      id,year,neighbors,adjusted:check("grade").checked,grade,eye:eye.toArray(),aim:aim.toArray(),
      quaternion:camera.quaternion.toArray(),projection:camera.projectionMatrix.toArray(),near:.08,far:900,
      first:scan?data.first:0,ground:scan?data.ground:0,target,context,obstruction,nearFace,
      calls:renderer.info.render.calls,warning,accepted:false});
    stage.dataset.state="ready";
  }
  byId("forward").onclick=()=>turn(30);
  byId("back").onclick=()=>turn(-30);
  function turn(delta:number){
    angle.value=String((Number(angle.value)+delta+360)%360);
    pose.value="orbit";draw();
  }
  angle.oninput=()=>turn(0);
  pose.onchange=()=>{
    if(pose.value!=="orbit")angle.value=String(area.poses[pose.value].spec[0]);
    check("context").checked=pose.value!=="orbit";
    draw();
  };
  for(const id of ["context","grade","streets","ray","outline","survey","levels"])byId(id).onchange=draw;
  stage.addEventListener("webglcontextlost",e=>{
    e.preventDefault();lost=true;stage.dataset.state="paused";delete stage.dataset.sample;
    byId("interrupt").hidden=false;stage.style.visibility="hidden";
    document.querySelector("main")!.inert=true;
  });
  stage.addEventListener("webglcontextrestored",()=>{
    lost=false;draw();byId("interrupt").hidden=true;stage.style.visibility="visible";
    document.querySelector("main")!.inert=false;
  });
  document.querySelector("main")!.hidden=false;
  byId("loading").hidden=true;
  draw();
}

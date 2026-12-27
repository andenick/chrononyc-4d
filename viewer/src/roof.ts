import "./roof.css";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

type Field = (number | null)[];
interface Study {
  report: {shape: Record<"earlier"|"model"|"east4",{mae_m:number}>};
  group:number[]; mesh:string; ring:number[][]; images:Record<string,string>;
  first:Field; later:Field; roof:Field; mask:number[]; n1:number[]; n2:number[];
}
const $ = (id:string)=>document.getElementById(id)!;
const canvas = (id:string)=>$(id) as HTMLCanvasElement;
const range = (id:string)=>$(id) as HTMLInputElement;
const clamp = (v:number,high:number)=>Math.max(0,Math.min(v,high));
const colors = ["#254266","#159588","#a8dac3","#ffd080"];
function tone(z:number){
  const p=clamp(z,24)/8, i=Math.min(2,Math.floor(p));
  return new THREE.Color(colors[i]).lerp(new THREE.Color(colors[i+1]),p-i);
}
const idx=(x:number,y:number)=>(-33-y)*48+x+21;
const uv=(x:number,y:number)=>[x+21,-32-y];

async function makeSpace(data:Study) {
  const target=canvas("scene");
  if(!target.getContext("webgl2",{antialias:true})) return null;
  const renderer=new THREE.WebGLRenderer({canvas:target,antialias:true});
  renderer.setSize(720,840,false);
  const camera=new THREE.OrthographicCamera(-27,27,31.5,-31.5,1,240);
  const scene=new THREE.Scene();
  scene.background=new THREE.Color("#122e38");
  const ground=new THREE.GridHelper(70,35,0x466974,0x254852);
  ground.position.set(3,-1,60);
  scene.add(ground,new THREE.HemisphereLight(0xfffff6,0xd1c3ad,1.6));
  const sun=new THREE.DirectionalLight(0xffeed2,2.25);
  sun.position.set(-35,64,35);
  scene.add(sun);
  const bytes=Uint8Array.from(atob(data.mesh),c=>c.charCodeAt(0));
  const model=(await new GLTFLoader().parseAsync(bytes.buffer,"")).scene;
  let count=0;
  model.traverse(obj=>{
    if(obj instanceof THREE.Mesh){
      const paint=["#825746","#bd9971","#d5b58c","#efdebe"];
      obj.material=new THREE.MeshStandardMaterial({color:paint[count++],side:THREE.DoubleSide,flatShading:true});
      obj.add(new THREE.LineSegments(new THREE.EdgesGeometry(obj.geometry,15),
        new THREE.LineBasicMaterial({color:0x3b3027,opacity:.52,transparent:true})));
    }
  });
  // Floating survey samples preserve gaps and avoid invented vertical walls.
  function cloud(field:Field){
    const group=new THREE.InstancedMesh(new THREE.BoxGeometry(.95,.18,.95),
      new THREE.MeshBasicMaterial(),field.length);
    let n=0;
    field.forEach((z,i)=>{
      if(z===null || data.roof[i]===null)return;
      group.setMatrixAt(n,new THREE.Matrix4().makeTranslation(i%48-20.5,z,32.5+Math.floor(i/48)));
      group.setColorAt(n++,tone(z));
    });
    group.count=n;
    return group;
  }
  // Move earlier observations into destination bins without filling holes,
  // wrapping rows or displacing the measured cross section and later survey.
  function shifted(east:number){
    return data.first.map((_,i)=>i%48<east?null:data.first[i-east]);
  }
  const trials=[shifted(2),shifted(4)];
  const layers=[model,cloud(data.first),cloud(data.later),...trials.map(cloud)];
  const stick=new THREE.Mesh(new THREE.CylinderGeometry(.12,.12,32),
    new THREE.MeshBasicMaterial({color:0xff532d,depthTest:false,transparent:true}));
  const stripe=new THREE.Mesh(new THREE.BoxGeometry(48,.14,.22),stick.material);
  stick.renderOrder=stripe.renderOrder=5;
  scene.add(...layers,stick,stripe);
  return (x:number,y:number,mode:number,angle:number,over:boolean)=>{
    layers.forEach((layer,i)=>layer.visible=i===mode);
    stick.position.set(x+.5,13,-y-.5);
    stripe.position.set(3,21.62,-y-.5);
    camera.position.set(3+(over?0:80*Math.sin(angle)),over?110:69,60+(over ? .01 : 80*Math.cos(angle)));
    camera.lookAt(3,10,60);
    // Keep the whole selected line and vertical marker within the camera at the corners.
    camera.updateMatrixWorld();
    let half=27;
    for(const p of [[x+.5,29,-y-.5],[x+.5,-3,-y-.5],[-21,21.62,-y-.5],[27,21.62,-y-.5]]){
      const v=new THREE.Vector3(...p).applyMatrix4(camera.matrixWorldInverse);
      half=Math.max(half,Math.abs(v.x)+1,(Math.abs(v.y)+1)*6/7);
    }
    camera.left=-half;camera.right=half;camera.top=half*7/6;camera.bottom=-camera.top;
    camera.updateProjectionMatrix();
    renderer.render(scene,camera);
  };
}

function trace(ctx:CanvasRenderingContext2D, pts:number[][], color:string,width:number){
  ctx.beginPath();
  pts.forEach(([x,y])=>ctx.lineTo(x,y));
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
}

export async function openStudy(data:Study){
  const plans=[canvas("map"),canvas("grid")];
  const images:Record<string,HTMLImageElement>={};
  await Promise.all(Object.entries(data.images).map(async ([year,url])=>{
    const pic=images[year]=new Image();
    pic.src=url;
    await pic.decode();
  }));
  const space=await makeSpace(data);
  if(!space){
    $("unavailable").hidden=false;
    document.querySelectorAll<HTMLButtonElement>("#modes button,.space+.row button").forEach(b=>b.disabled=true);
  }
  if(location.pathname.endsWith("/roof.html")&&location.protocol.startsWith("http")) $("home").hidden=false;
  let x=4,y=-72,mode=0,angle=-.78,over=false,flight=1,year="2024";
  function offset(){return flight===2?2:flight===3?4:0}
  function value(col:number,row:number){
    if(range("group").checked)return data.later[row*48+col];
    const j=col-offset();
    return j<0?null:(flight===1?data.later:data.first)[row*48+j];
  }
  function paintPlan(c:HTMLCanvasElement,survey:boolean){
    const ctx=c.getContext("2d")!;
    ctx.setTransform(12,0,0,12,0,0);
    ctx.fillStyle="#142934";ctx.fillRect(0,0,48,56);
    if(!survey)ctx.drawImage(images[year],0,0,48,56);
    else for(let j=0;j<56;j++)for(let i=0;i<48;i++){
      const v=value(i,j);
      if(v===null){
        trace(ctx,[[i+.28,j+.28],[i+.72,j+.72]],"#b1c7cc",.11);
        trace(ctx,[[i+.72,j+.28],[i+.28,j+.72]],"#b1c7cc",.11);
      }else{
        ctx.fillStyle=tone(v).getStyle();ctx.fillRect(i,j,.975,.975);
      }
    }
    if(range("boundary").checked){
      const pts=data.ring.map(([e,n])=>uv(e,n));
      trace(ctx,pts,"#17353a",.45);trace(ctx,pts,"#fff",.22);
    }
    const [u,v]=uv(x+.5,y+.5);
    trace(ctx,[[0,v],[48,v]],"#482522",.41);
    trace(ctx,[[0,v],[48,v]],"#ff7553",.24);
    // Preserve the exact pick center even in the outermost cell.
    const ringScale=Math.min(1,Math.min(u,v,48-u,56-v)/1.6);
    ctx.beginPath();ctx.arc(u,v,1.18*ringScale,0,Math.PI*2);
    ctx.strokeStyle="#182d38";ctx.lineWidth=.72*ringScale;ctx.stroke();
    ctx.strokeStyle="#ff7144";ctx.lineWidth=.42*ringScale;ctx.stroke();
    if(survey && range("group").checked){
      for(const n of data.group){
        const k=n+offset(),col=k%48,row=Math.floor(k/48);
        const z=data.later[k];
        const low=z!==null && z<=16.69;
        ctx.fillStyle=low?"#c9ff91":"#ad1048";
        ctx.strokeStyle="#172331";ctx.lineWidth=.095;ctx.beginPath();
        if(low)ctx.arc(col+.5,row+.5,.34,0,2*Math.PI);
        else ctx.rect(col+.15,row+.15,.7,.7);
        ctx.fill();ctx.stroke();
      }
    }
    ctx.save();
    if(v<=6)ctx.translate(0,7);
    ctx.fillStyle="#122c34df";ctx.fillRect(1,1,6,3.5);
    ctx.fillStyle="white";ctx.font="bold 1.93px system-ui";ctx.fillText("N ↑",2,3.4);
    ctx.restore();
    if(v>49)ctx.translate(0,-7);
    ctx.fillStyle="#122c34df";ctx.fillRect(35.7,51,11.8,4.4);
    ctx.fillStyle="white";ctx.font="bold 1.93px system-ui";ctx.fillText("10 m",38.6,53.28);
    ctx.fillRect(36.6,54,10,.42);
  }

  function windowRange(){
    const cols=range("zoom").checked?12:48;
    return {cols,first:clamp(x+21-cols/2,48-cols)};
  }
  range("zoom").onchange=section;
  function section(){
    const c=canvas("section"),ctx=c.getContext("2d")!;
    const w=c.clientWidth,h=c.clientHeight;
    c.width=w*2;c.height=h*2;ctx.scale(2,2);
    const {cols,first}=windowRange();
    const step=(w-36)/cols;
    const py=(z:number)=>h-31-(z+1)*(h-42)/29;
    ctx.fillStyle="#f5f5ee";ctx.fillRect(0,0,w,h);
    ctx.font="12px system-ui";ctx.fillStyle="#425961";
    for(const z of [0,6,12,18,24]){
      ctx.fillText(String(z),4,py(z)+4);
      trace(ctx,[[28,py(z)],[w-8,py(z)]],"#c5d0cb",1);
    }
    ctx.fillText("W",27,h-6);ctx.fillText("E",w-18,h-6);
    ctx.fillText("metres above local reference",w/2-80,h-6);
    ctx.fillStyle="#ff66362b";ctx.fillRect(28+step*(x+21-first),0,step,h-24);
    for(let i=first;i<first+cols;i++){
      const k=idx(i-21,y),left=28+(i-first)*step;
      const z=data.roof[k];
      if(z!==null)trace(ctx,[[left,py(z)],[left+step,py(z)]],"#233743",3);
      const a=data.first[k],b=data.later[k];
      if(a!==null){
        ctx.fillStyle="#007963";ctx.beginPath();ctx.arc(left+step*.35,py(a),3,0,2*Math.PI);ctx.fill();
      }
      if(b!==null){ctx.fillStyle="#bb4820";ctx.fillRect(left+step*.65-2.3,py(b)-2.3,4.6,4.6)}
    }
  }

  function show(){
    range("east").value=String(x);range("north").value=String(y);
    for(const [key,v] of [["east",x],["north",y]] as const){
      $(key+"Value").textContent=(v+.5)+" m";
      $(key).setAttribute("aria-valuetext",(v+.5)+" metres");
    }
    paintPlan(plans[0],false);
    paintPlan(plans[1],true);
    section();
    space?.(x,y,mode,angle,over);
    $("top").textContent=over?"Oblique view":"From above";
    const k=idx(x,y);
    const fmt=(z:number|null)=>z===null?"Gap":z.toFixed(2)+" m";
    $("values").innerHTML=`<span>━ Model <strong>${data.roof[k]===null?"Outside":fmt(data.roof[k])}</strong></span>
    <span style="color:#006757">● 2013–14 <strong>${fmt(data.first[k])}</strong> (n=${data.n1[k]})</span>
    <span style="color:#a2401a">■ 2017 <strong>${fmt(data.later[k])}</strong> (n=${data.n2[k]})</span>`;
    $("cellNote").textContent=(data.mask[k]?"In the shared test. ":"Outside the shared test. ")+
      "n counts first returns. Fewer than two leaves a gap. The section always uses unshifted surveys.";
    $("imageNote").textContent="NYC OTI · "+year+" mosaic. Tap a plan to move the orange section. Flight dates vary.";
    $("modeNote").textContent=!space?"3D requires WebGL 2.":mode===0?
      "Delivered model · neutral shading. Orange lines show the selected row and column.":
      mode<3?"One marker per measured cell over the model. No walls inferred between samples.":
      `Trial only · 2013–14 shifted ${mode===3?2:4} m east. Selected marker · ${data.roof[k]===null?"Outside":fmt(k%48<(mode===3?2:4)?null:data.first[k-(mode===3?2:4)])}. Section and aerial stay fixed.`;
    const low=data.group.filter(n=>{
      const h=data.later[n+offset()];
      return h!==null && h<=16.69;
    }).length;
    $("gridNote").textContent=range("group").checked?
      `2017 grid · Earlier group at +${offset()} m east. ${low} of 23 low (green dots), ${23-low} higher (red squares).`:
      (offset()?"Control · earlier survey shifted "+offset()+" m east. ":"Unshifted median height. ")+
      "Selected cell · "+fmt(value(x+21,-33-y))+".";
    document.body.dataset.state=[year,mode,flight,x,y].join("/");
  }
  function buttons(id:string,active:number,cb:(i:number)=>void){
    const list=document.querySelectorAll<HTMLButtonElement>("#"+id+" button");
    function mark(i:number){list.forEach((b,j)=>b.setAttribute("aria-pressed",String(i===j)))}
    if(active>=0)mark(active);
    list.forEach((b,i)=>b.onclick=()=>{if(active>=0)mark(i);cb(i);show()});
  }
  buttons("years",3,i=>year=["1924","1951","1996","2024"][i]);
  buttons("modes",0,i=>mode=i);
  buttons("flights",1,i=>{
    if(i===0)range("group").checked=false;
    flight=i;
  });
  range("group").onchange=()=>{
    if(range("group").checked && flight===0) {
      document.querySelectorAll<HTMLButtonElement>("#flights button")[1].click();
    }else show();
  };
  buttons("examples",-1,i=>{[x,y]=[[4,-72],[1,-65],[-5,-65]][i]});
  $("turnRight").onclick=()=>{over=false;angle+=Math.PI/6;show()};
  $("turnLeft").onclick=()=>{over=false;angle-=Math.PI/6;show()};
  $("top").onclick=()=>{over=!over;show()};
  for(const c of plans)c.onclick=e=>{
    x=clamp(Math.floor(e.offsetX/c.clientWidth*48),47)-21;
    y=-33-clamp(Math.floor(e.offsetY/c.clientHeight*56),55);show();
  };
  canvas("section").onclick=e=>{
    const {cols,first}=windowRange();
    x=first+clamp(Math.floor((e.offsetX-28)/(canvas("section").clientWidth-36)*cols),cols-1)-21;show();
  };
  range("east").oninput=()=>{x=+range("east").value;show()};
  range("north").oninput=()=>{y=+range("north").value;show()};
  range("boundary").onchange=show;
  const scores=data.report.shape;
  for(const [key,label,color] of [["earlier","Earlier survey","#007963"],["model","Model","#233743"],["east4","Shifted 4 m","#b84d2b"]] as const){
    const s=scores[key].mae_m;
    $("bars").insertAdjacentHTML("beforeend",`<div>${label}<i style="width:${s*20}%;background:${color}"></i><b>${s.toFixed(2)} m</b></div>`);
  }
  new ResizeObserver(section).observe(canvas("section"));
  show();
  document.body.dataset.ready=space?"3d":"plan";
}

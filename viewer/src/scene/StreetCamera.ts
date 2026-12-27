import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
import {withheld} from "./EvidenceHolds";
import {reviewEligible} from "./LinkedPlan";
import type {DatedShape} from "./SceneDates";
import {landmarkGeometry,type Source} from "./ReviewAssets";

type XYZ=[number,number,number];
type XY=[number,number];
type Pose={eye:XYZ;target:XYZ;studyZ:number;note:string;reference:string};
export type Row=DatedShape & {height?:number;parts?:XY[][][];mesh?:string;mesh_sha256?:string;
  studies?:Array<Source & {year:number}>};
export type Plate=Source & {title:string;note:string;credit:string;box:[number,number,number,number];rotate?:number};
export type Study={bin:string;uid:string;label:string;note:string;source:string;pose:Pose;rejected:Pose[];
  dates:string[];plates:Plate[];witness?:{eye:XYZ;target:XYZ;reverse?:XYZ;year:string};
  variant?:Source;split?:{uid:string;pieces:Array<{height:number;parts:XY[][][]}>;note:string};
  filings:Record<string,{rows:number;stories:{values:number[]};feet:{values:number[]}}>};
export type Street={cases:Study[];accepted:false;public:false};
const vfov=2*Math.atan(Math.tan(55*Math.PI/360)/1.5)*180/Math.PI;

export function frame(s:Study,view:string){
  const witness=s.witness;
  if(witness && (view==="archive" || view==="reverse")){
    return {eye:view==="reverse"?witness.reverse!:witness.eye,target:witness.target,
      note:"Comparison angle only. The photographer’s lens, position and capture date are unknown."};
  }
  const pose=view.startsWith("recipe")?s.rejected[0]:s.pose;
  const [x,y,z]=pose.target;
  const target:XYZ=[x,y,view==="study"||view==="recipeTilt"?pose.studyZ:z];
  return {eye:pose.eye,target,note:pose.note};
}
export function visibleRows(rows:Row[],date:string){
  return rows.filter(r=>!!r.parts && !!(r.height||r.mesh) && !withheld.has(r.id) && reviewEligible(r,date));
}

export function streetCamera(canvas:HTMLCanvasElement,rows:Row[]){
  const renderer=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
  renderer.setSize(960,640,false);
  const scene=new T.Scene();
  const camera=new T.PerspectiveCamera(vfov,1.5,.1,2000);
  camera.up.set(0,0,1);
  const context=new T.MeshStandardMaterial({color:0xa7bfcb,roughness:1,side:T.DoubleSide});
  const subject=new T.MeshStandardMaterial({color:0xe8a465,roughness:1,side:T.DoubleSide});
  const arch=new T.MeshStandardMaterial({vertexColors:true,roughness:1,side:T.DoubleSide});
  const tint=(name:string)=>new T.Color(name==="mat_oxidized_statuary_bronze_verdigris"?0x1e625e:0xe8a465);
  const black=new T.MeshBasicMaterial({color:0x000000,side:T.DoubleSide});
  const white=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide});
  const land=new T.Mesh(new T.PlaneGeometry(2500,2500),new T.MeshStandardMaterial({color:0xa3b3b5}));
  land.position.z=-.015;
  land.receiveShadow=true;
  const grid=new T.GridHelper(900,180,0x415966,0x415966);
  grid.rotation.x=Math.PI/2;
  grid.material.transparent=true;
  grid.material.opacity=.28;
  const sky=document.createElement("canvas");sky.width=2;sky.height=256;
  const c=sky.getContext("2d")!,gradient=c.createLinearGradient(0,0,0,256);
  gradient.addColorStop(0,"#82b4d7");gradient.addColorStop(.63,"#eff2ef");gradient.addColorStop(1,"#cadbde");
  c.fillStyle=gradient;c.fillRect(0,0,2,256);
  const wash=new T.CanvasTexture(sky);wash.colorSpace=T.SRGBColorSpace;
  const haze=new T.FogExp2(0xd7e2e4,.0034);
  const lamp=new T.DirectionalLight(0xffedd4,2.35);
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  lamp.castShadow=true;
  lamp.shadow.mapSize.set(1024,1024);
  Object.assign(lamp.shadow.camera,{left:-108,right:108,bottom:-108,top:108,near:1,far:620});
  lamp.shadow.camera.updateProjectionMatrix();
  lamp.shadow.normalBias=.12;
  lamp.shadow.bias=-.00012;
  const fg:T.Mesh=new T.Mesh(new T.BufferGeometry(),subject),bg:T.Mesh=new T.Mesh(new T.BufferGeometry(),context);
  for(const mesh of [fg,bg])mesh.receiveShadow=mesh.castShadow=true;
  scene.add(land,grid,lamp,lamp.target,new T.HemisphereLight(0xe3f4ff,0xe8ded1,1.71),fg,bg);
  const cache=new Map<string,T.BufferGeometry>();
  let current="";
  let revision=false;
  async function prepare(s:Study,date:string,signal:AbortSignal,revised=false){
    const key=s.uid+"/"+date+"/"+revised;
    if(current===key)return;
    const split=s.split;
    let active=visibleRows(rows,date);
    if(revised && split && date==="2026-12-26"){
      if(!active.some(r=>r.id===split.uid))throw Error("Missing frontage");
      active=active.flatMap(r=>r.id===split.uid?split.pieces.map(p=>({...r,...p})):[r]);
    }
    const meshIds=new Map<Row,string>();
    for(const r of active){
      if(!r.mesh)continue;
      let asset:Source={path:r.mesh,sha256:r.mesh_sha256!};
      if(r.bin==="3347227"||r.bin==="3029665"){
        const n=Number(date.slice(0,4));
        const expected=r.bin==="3029665"?1941:[1892,1898,1900,1901].filter(y=>y<=n).at(-1);
        const study=r.studies?.find(item=>item.year===expected);
        if(!study)throw Error("Missing phase");
        asset=revised&&s.variant&&n>=1905&&s.uid===r.id?s.variant:study;
      }
      if(!cache.has(asset.sha256)){
        const geo=await landmarkGeometry(asset,signal,r.bin==="3347227"?tint:undefined);
        if(signal.aborted){geo.dispose();signal.throwIfAborted()}
        cache.set(asset.sha256,geo);
      }
      meshIds.set(r,asset.sha256);
    }
    const focus:T.BufferGeometry[]=[],others:T.BufferGeometry[]=[];
    for(const row of active){
      const parts=row.id===s.uid?focus:others;
      if(row.mesh){
        const piece=cache.get(meshIds.get(row)!)!.clone();
        if(parts===others)piece.deleteAttribute("color");
        parts.push(piece);
        continue;
      }
      for(const poly of row.parts!){
        const [ring,...holes]=poly.map(loop=>loop.map(pt=>new T.Vector2(...pt)));
        const shape=new T.Shape(ring);
        shape.holes.push(...holes.map(loop=>new T.Path(loop)));
        parts.push(new T.ExtrudeGeometry(shape,{depth:row.height,bevelEnabled:false}));
      }
    }
    for(const [mesh,parts] of [[fg,focus],[bg,others]] as const){
      mesh.geometry.dispose();
      mesh.geometry=parts.length?mergeGeometries(parts):new T.BufferGeometry();
      parts.forEach(p=>p.dispose());
      mesh.userData.has=parts.length>0;
    }
    current=key;revision=revised;
  }
  function render(s:Study,date:string,view:string,mask:boolean,solo:boolean){
    const {eye,target}=frame(s,view);
    camera.position.set(...eye);
    camera.lookAt(...target);
    camera.updateMatrixWorld();
    camera.updateProjectionMatrix();
    const direction=new T.Vector3(eye[0]-target[0],eye[1]-target[1],0).normalize();
    lamp.target.position.set(...target);
    lamp.position.copy(lamp.target.position).add(new T.Vector3(direction.x*95-direction.y*110,
      direction.y*95+direction.x*110,205));
    fg.visible=!!fg.userData.has; bg.visible=!solo&&!!bg.userData.has;
    fg.material=mask?white:s.bin==="3347227"?arch:subject;
    bg.material=mask?black:context;
    land.visible=grid.visible=!mask;
    scene.background=mask?new T.Color(0):wash;
    scene.fog=mask?null:haze;
    lamp.castShadow=!mask;
    renderer.render(scene,camera);
    canvas.dataset.pose=JSON.stringify({eye,target,projection:camera.projectionMatrix.toArray(),world:camera.matrixWorld.toArray(),
      bin:s.bin,date,view,mask,solo,revised:revision,present:fg.visible,draws:renderer.info.render.calls});
    return fg.visible;
  }
  return {prepare,render};
}

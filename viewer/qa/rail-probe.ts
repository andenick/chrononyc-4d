// Private test fixture. Render the actual pilot terrain, isolating the procedural shader.
import * as THREE from "three";
import { KTX2Loader } from "three/examples/jsm/loaders/KTX2Loader.js";
import { MapLayerEngine } from "../src/scene/MapLayerEngine";

const canvas=document.createElement("canvas");
document.body.appendChild(canvas);
const renderer=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true});
renderer.setSize(640,480);
const scene=new THREE.Scene();
const loader=new KTX2Loader().setTranscoderPath("./basis/").detectSupport(renderer);
const map=new MapLayerEngine(scene,loader);
let camera:THREE.OrthographicCamera;
async function load(slug:string) {
  const {pilots}=await (await fetch("./data/pilots_manifest.json")).json();
  const pilot=pilots.find((p:{pilot_slug:string})=>p.pilot_slug===slug);
  const rect=(await (await fetch(pilot.terrain_meta_url)).json()).enu_rect;
  await map.loadPilot(pilot);
  const [u,v,width]=slug==="charlotte_st"?[467,509,260]:[610,577,300];
  const x=rect.west_m+(rect.east_m-rect.west_m)*u/1024;
  const y=rect.north_m-(rect.north_m-rect.south_m)*v/1024;
  camera=new THREE.OrthographicCamera(-width/2,width/2,width*.375,-width*.375,1,2000);
  camera.position.set(x,500,-y);
  camera.up.set(0,0,-1);
  camera.lookAt(x,0,-y);
  return {rect,x,y,width,u,v};
}
async function pair(year:number,ortho:number,swipe:number,circle:boolean,detail:number,stay:string) {
  await map.setOrthoLayers(ortho,2024);
  map.setYear(year);
  map.setSwipe(swipe,circle);
  map.setStreetscapeMix(detail);
  const frame=()=>{
    renderer.render(scene,camera);
    return canvas.toDataURL().split(",")[1];
  };
  map.setEstimatedRails(false);
  const off=frame();
  map.setEstimatedRails(true);
  if(stay==="year"){map.setYear(1951);map.setYear(year)}
  if(stay==="within"){map.setYear(1940);map.setYear(year)}
  if(stay==="layer"){await map.setOrthoLayers(2024,2024);await map.setOrthoLayers(ortho,2024)}
  if(stay==="clock"){map.setYear(year);await map.setOrthoLayers(ortho,2024)}
  const on=frame();
  map.setEstimatedRails(false);
  return {off,on};
}
Object.assign(window,{probe:{load,pair}});

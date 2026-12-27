// The two casters write only into Three's shadow pass.
import * as T from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { KTX2Loader } from "three/examples/jsm/loaders/KTX2Loader.js";
import { MapLayerEngine } from "../src/scene/MapLayerEngine";
import { computeSolarPosition } from "../src/scene/SolarClock";
const renderer=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
document.body.appendChild(renderer.domElement);
renderer.setSize(640,640);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene(),sun=new T.DirectionalLight();
const center=new T.Vector3(-118.79,0,55.941);
scene.add(sun);
sun.shadow.mapSize.set(1024,1024);
Object.assign(sun.shadow.camera,{near:20,far:900,left:-320,right:320,top:320,bottom:-320});
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias=-.0005;
const camera=new T.OrthographicCamera(-80,80,80,-80,1,1000);
camera.position.copy(center).add(new T.Vector3(0,400,-12));
camera.up.set(0,0,-1);
camera.lookAt(camera.position.x,0,camera.position.z);
const map=new MapLayerEngine(scene,new KTX2Loader().setTranscoderPath("./basis/").detectSupport(renderer));
const box=new T.Mesh(new T.BoxGeometry(10,20,10),new T.MeshBasicMaterial());
box.position.copy(center).y=10;
let arch:T.Group,lon:number,lat:number;
async function load(){
  const {pilots}=await (await fetch("./data/pilots_manifest.json")).json();
  const manifest=pilots.find((m:{pilot_slug:string})=>m.pilot_slug==="eastern_pkwy");
  [lon,lat]=manifest.center_wgs84;
  await map.loadPilot(manifest);
  await map.setOrthoLayers(1924,2024,manifest);
  map.setYear(1924);
  arch=(await new GLTFLoader().loadAsync("./tilesets/pilot_zone_b_eastern_pkwy/meshes/bldg_bk_gap_arch_1892.glb")).scene;
  scene.add(box,arch);
  for(const root of [box,arch])root.traverse(obj=>{
    if(obj instanceof T.Mesh){
      obj.castShadow=true;
      for(const mat of [obj.material].flat()){
        mat.side=T.DoubleSide; // Same shadow side as createChronoPbrMaterial.
        mat.colorWrite=false;
        mat.depthWrite=false;
      }
    }
  });
  return {lon,lat,center:center.toArray(),version:T.REVISION,implemented:typeof map.setShadowStudy==="function"};
}
async function sample(day:number,hour:number,mode:string){
  const solar=computeSolarPosition(lat,lon,day,hour,1924);
  sun.position.copy(solar.dir).multiplyScalar(280);
  sun.castShadow=solar.elevationDeg>0;
  sun.intensity=sun.castShadow?1:0;
  map.updateWeather(0,0,0,solar.dir,sun.color,sun.castShadow?0:1);
  map.setShadowStudy?.(mode==="plane"||mode==="stress");
  sun.shadow.radius=mode==="plane"||(mode==="stress") ? 0.15 : 1;
  if(mode==="stress"){
    await map.setOrthoLayers(2024,2024);
    map.setColorizeMix(.12);map.setSwipe(.22,true);map.setStreetscapeMix(.97);
    map.setOpacity(0);
  }
  function render(b:boolean,a:boolean){
    box.visible=b;arch.visible=a;
    renderer.render(scene,camera);
    return renderer.domElement.toDataURL().split(",")[1];
  }
  const result={dir:solar.dir.toArray(),elevation:solar.elevationDeg,empty:render(false,false),box:render(true,false),arch:render(false,true)};
  if(mode==="stress"){
    await map.setOrthoLayers(1924,2024);
    map.setColorizeMix(.85);map.setSwipe(1,false);map.setStreetscapeMix(.38);map.setOpacity(.96);
  }
  return result;
}
Object.assign(window,{study:{load,sample}});

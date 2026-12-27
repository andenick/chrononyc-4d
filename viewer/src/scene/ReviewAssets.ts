// Private review payloads. A mismatched response must never reach the decoder.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

export type Source = {path:string; sha256:string};

export async function checkedBytes(source:Source, signal:AbortSignal) {
  const url = source.path;
  let bytes:ArrayBuffer;
  if(url.startsWith("data:")){
    const comma=url.indexOf(",");
    if(comma<0||!url.slice(0,comma).endsWith(";base64"))throw Error("Missing payload");
    bytes=Uint8Array.from(atob(url.slice(comma+1)), c=>c.charCodeAt(0)).buffer;
  } else {
    if(!/^(review|tilesets)\/[\w./-]+$/.test(url)||url.includes(".."))throw Error("Invalid asset path");
    const res=await fetch("./"+url,{signal,cache:"no-cache",redirect:"error"});
    if(!res.ok)throw Error("Unavailable asset");
    bytes=await res.arrayBuffer();
  }
  signal.throwIfAborted();
  const hash=await crypto.subtle.digest("SHA-256",bytes);
  const hex=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
  if(hex!==source.sha256)throw Error("Unverified bytes");
  return bytes;
}

export async function photograph(source:Source, signal:AbortSignal, anisotropy:number){
  const bytes=await checkedBytes(source,signal);
  const url=URL.createObjectURL(new Blob([bytes]));
  try {
    const image=new Image();
    image.src=url;
    await image.decode();
    signal.throwIfAborted();
    const texture=new THREE.Texture(image);
    texture.colorSpace=THREE.SRGBColorSpace;
    texture.anisotropy=anisotropy;
    texture.needsUpdate=true;
    return texture;
  } finally {
    URL.revokeObjectURL(url);
  }
}

// Convert the actual pilot binary to East, North, Up. Never extrude a
// replacement solid if a mesh fails, especially across the Arch passage.
export async function landmarkGeometry(source:Source, signal:AbortSignal,
  diagnostic?:(materialName:string)=>THREE.Color) {
  const bytes=await checkedBytes(source,signal);
  const model=await new GLTFLoader().parseAsync(bytes,"");
  const parts:THREE.BufferGeometry[]=[];
  try {
    model.scene.updateMatrixWorld();
    model.scene.traverse(obj=>{
      if(!(obj instanceof THREE.Mesh))return;
      const src=obj.geometry as THREE.BufferGeometry;
      const geometry=src.index?src.toNonIndexed():src.clone();
      for(const attr of Object.keys(geometry.attributes))
        if(!["normal","position","uv"].includes(attr))geometry.deleteAttribute(attr);
      if(diagnostic){
        const tint=diagnostic(obj.material.name);
        const rgb=new Float32Array(geometry.getAttribute("position").count*3);
        for(let i=0;i<rgb.length;i+=3)tint.toArray(rgb,i);
        geometry.setAttribute("color",new THREE.BufferAttribute(rgb,3));
      }
      geometry.applyMatrix4(obj.matrixWorld).rotateX(Math.PI/2);
      parts.push(geometry);
      src.dispose();
      for(const m of [obj.material].flat())m.dispose();
    });
    signal.throwIfAborted();
    if(!parts.length)throw Error("No geometry");
    const result=mergeGeometries(parts);
    if(!result)throw Error("Incompatible geometry");
    return result;
  } finally {
    parts.forEach(p=>p.dispose());
  }
}

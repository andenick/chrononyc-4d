import {MathUtils, Vector3} from "three";
import {pilotHold} from "./PilotHolds";

type XYZ = [number,number,number];
export type Subject = {
  area:string; uid:string; label:string; from:number;
  min:XYZ; max:XYZ; bearings:[number,number]; elevation:number;
};

// Local east, up, south. Rounded outward from the pinned pilot meshes.
// These limits serve camera framing only. Never use them for a date or survey.
export const subjects:Subject[]=[
  {area:"eastern_pkwy",uid:"bldg_bk_gap_arch_1892",label:"Memorial Arch",from:1892,
   min:[-133.1,0,47],max:[-104.5,29.7,66],bearings:[0,130],elevation:22},
  {area:"charlotte_st",uid:"bldg_bx_b2939_2009865",label:"P.S. 61",from:1921,
   min:[36.7,0,-87.3],max:[83.6,26.6,-56.5],bearings:[35,215],elevation:31},
  {area:"charlotte_st",uid:"bldg_bx_b2966_2010282",label:"BIN 2010282",from:1985,
   min:[44.2,0,86.2],max:[56.5,5.6,103.1],bearings:[-43,137],elevation:34},
];

export function available(s:Subject,year:number){
  return year>=s.from && year<=2026 && !pilotHold(s.uid,year);
}

/** Fit each projected corner to the clear rectangle below the HUD.
 * Keep the camera axis parallel to the requested bearing. Moving the
 * target up by slope * distance shifts the subject down within the frame. */
export function fitSubject(s:Subject,reverse:boolean,canvas:HTMLCanvasElement,fov:number){
  const r=canvas.getBoundingClientRect();
  const gap=16;
  let top=gap,bottom=r.height-gap;
  for(const panel of canvas.parentElement!.querySelectorAll(".hud-top,.hud-legend,#context-banner")){
    const rect=panel.getBoundingClientRect();
    if(!rect.width || !rect.height)continue;
    if(panel.classList.contains("hud-top"))top=Math.max(top,rect.bottom-r.top+gap);
    else bottom=Math.min(bottom,rect.top-r.top-gap);
  }
  if(bottom-top<80 || r.width<120)return;
  const f=r.height/(2*Math.tan(MathUtils.degToRad(fov/2)));
  const high=(r.height/2-top)/f,low=(r.height/2-bottom)/f;
  const side=(r.width/2-gap)/f;
  const slope=-(high+low)/2;
  const a=MathUtils.degToRad(s.bearings[reverse?1:0]);
  const back=new Vector3().setFromSphericalCoords(1,MathUtils.degToRad(90-s.elevation),a);
  const right=new Vector3(Math.cos(a),0,-Math.sin(a));
  const up=new Vector3().crossVectors(back,right);
  const center=new Vector3(...s.min).add(new Vector3(...s.max)).multiplyScalar(.5);
  let distance=1;
  for(const x of [s.min[0],s.max[0]])for(const y of [s.min[1],s.max[1]])for(const z of [s.min[2],s.max[2]]){
    const corner=new Vector3(x,y,z).sub(center);
    const depth=corner.dot(back),h=corner.dot(up);
    distance=Math.max(distance,depth+Math.abs(corner.dot(right))/side,
      (h+high*depth)/(high+slope),(-h-low*depth)/(-low-slope));
  }
  const target=center.addScaledVector(up,slope*distance);
  return {target,eye:target.clone().addScaledVector(back,distance)};
}

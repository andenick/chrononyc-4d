import * as T from "three";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";

// Optional visual experiment with the four supports and five side openings
// visible on Wurts XLI. Dimensions beyond the envelope are illustrative.
// Local +x goes east along the return. Local +y follows survey edge 13→14.
export function bankStudy(ring:[number,number][],height:number){
  const [x,y]=ring[13], [u,v]=ring[14];
  const theta=Math.atan2(x-u,v-y),span=Math.hypot(u-x,v-y);
  if(Math.abs(span-15.5292)>.001||height!==18.68)throw Error("Bank footprint changed");
  const parts:T.BufferGeometry[]=[];
  const stone=0xffe2b1,light=0xffedc8,base=0xd9b688,recess=0x67564b,dark=0x313239;
  function push(g:T.BufferGeometry,hex:number){
    const piece=g.index?g.toNonIndexed():g;
    if(piece!==g)g.dispose();
    const count=piece.getAttribute("position").count,ink=new T.Color(hex);
    const rgb=new Float32Array(count*3);
    for(let i=0;i<rgb.length;i+=3)ink.toArray(rgb,i);
    piece.setAttribute("color",new T.BufferAttribute(rgb,3));parts.push(piece);
  }
  function box(l:number,r:number,b:number,t:number,z:number,h:number,color=stone){
    push(new T.BoxGeometry(r-l,t-b,h).translate((l+r)/2,(b+t)/2,z+h/2),color);
  }
  function cylinder(a:number,b:number,z:number,h:number,cy:number,color:number){
    const shaft=h>10;
    const g=new T.CylinderGeometry(b,a,h,shaft?144:40);
    if(shaft){
      const pos=g.getAttribute("position");
      for(let i=0;i<pos.count;i++){
        const u=pos.getX(i),v=pos.getZ(i);
        const groove=.98+.02*Math.cos(24*Math.atan2(u,v));
        pos.setX(i,u*groove);pos.setZ(i,v*groove);
      }
      g.computeVertexNormals();
    }
    push(g.rotateX(Math.PI/2).translate(1.11,cy,z+h/2),color);
  }
  // Leave the disputed rear at the baseline height. The 1955 extension
  // is outside the elevation study.
  const local=ring.map(([a,b])=>new T.Vector2((a-x)*Math.cos(theta)+(b-y)*Math.sin(theta),
    (b-y)*Math.cos(theta)-(a-x)*Math.sin(theta)));
  const back=[new T.Vector2(3.069,span),...local.slice(0,7),new T.Vector2(37,-.886),
    new T.Vector2(37,.03),new T.Vector2(3.069,.03)];
  push(new T.ExtrudeGeometry(new T.Shape(back),{depth:height,bevelEnabled:false}),base);
  box(3.03,3.15,.04,span,0,13.45,recess);
  for(let i=0;i<4;i++)box(i*.23,3.08,0,span,i*.15,.15,light);
  for(const cy of [.4,span-.4])box(.27,3.1,cy-.4,cy+.4,.6,12.9);
  for(let i=0;i<3;i++){
    const cy=span*(i+1)/4;
    box(2.82,3.05,cy-1.1,cy+1.1,.6,8.9,dark);
    box(2.68,3,cy-1.28,cy+1.28,9.48,.32);
    box(2.64,3,cy-1.36,cy+1.36,9.8,.12,light);
  }
  for(let i=0;i<4;i++){
    const cy=span*(2*i+1)/8;
    box(.15,2.07,cy-.94,cy+.94,.6,.24);
    for(const [a,b,z,h,c] of [
      [.92,.91,.84,.19,light],[.85,.76,1.03,.23,base],[.76,.61,1.26,10.67,stone],
      [.64,.7,11.93,.15,base],[.68,.94,12.08,.91,light],[.95,1,12.99,.19,base]
    ])cylinder(a,b,z,h,cy,c);
    box(.12,2.1,cy-.97,cy+.97,13.18,.27,light);
  }
  box(0,3.2,0,span,13.45,height-13.45);
  box(3.069,37,-.886,.1,0,3.05);
  box(3.069,37,-.886,.1,9.15,height-9.15);
  const pitch=(37-3.069)/5;
  for(let i=0;i<5;i++){
    const l=3.069+pitch*i,r=l+pitch;
    box(l+1.48,r-1.48,-.03,.15,3.05,6.10,dark);
    for(let j=1;j<=5;j++){
      const x=l+1.5+(pitch-3)*j/6;
      box(x-.036,x+.036,-.27,-.03,3.05,6.10,recess);
    }
    for(const z of [3.41,4.42,6.74,8.48])box(l+1.48,r-1.48,-.31,-.1,z,.085,recess);
    box(l+1.2,r-1.2,-1.035,-.77,9.47,.12,light);
    box(l+.9,r-.9,-.994,-.77,10.02,1.36,base);
    box(l+1,r-1,-1.036,-.94,10.13,1.14,stone);
    box(l,l+1.5,-.886,.16,3.05,6.10);
    box(r-1.5,r,-.886,.16,3.05,6.10);
    box(l+1,r-1,-1,.1,2.86,.19,base);
    box(l+1.1,r-1.1,-1,.1,9.15,.32,light);
  }
  for(const [z,h,d,c] of [[13.45,.34,.15,light],[14,.18,.21,base],[15.55,.48,.22,base],
    [16.03,.22,.55,light],[16.25,.32,.38,base],[18.48,.2,.13,light]]){
    box(-d,3.1,-d,span+d,z,h,c);
    box(3.069,37,-.886-d,.22,z,h,c);
  }
  // Close the recess beneath the near pilaster and shade the cornice.
  box(2.97,3.16,-.02,.17,0,13.45,stone);
  for(let i=.18;i<span;i+=.44)box(-.27,.01,i,i+.21,15.24,.31,stone);
  for(let i=3.17;i<36.9;i+=.44)box(i,i+.21,-1.15,-.85,15.24,.31,stone);
  const g=mergeGeometries(parts);
  parts.forEach(p=>p.dispose());
  if(!g)throw Error("Study attributes");
  return g.rotateZ(theta).translate(x,y,0);
}

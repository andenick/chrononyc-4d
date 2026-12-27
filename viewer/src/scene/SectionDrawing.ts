import type {Source} from "./ReviewAssets";
import type {Row} from "./StreetCamera";
type XY=[number,number];
type XYZ=[number,number,number];
type Parts=XY[][][];
type Path={line:XY[]};
type Sample={base:XYZ;roof:string;ground?:string;grade:number;nInside:number;nDisplay:number;
  percentiles:number[];medianDelta:number};
export type Target={bin:string;label:string;uid:string;parts?:Parts;bbl?:string;box?:number[];references?:{year:number;label:string}[];
  pitch?:{axis:XY;xyz:number[];ridge:number};uncertainty?:string;flights?:Record<string,Sample>};
export type Series={public:false;accepted:false;cases:Target[];segments:(Path&{id:string;name:string})[];
  contacts:(Path&{bin:string;other:string})[];returns:(Path&{bin:string;name:string})[];
  piers:Record<string,{id:string;parts:Parts}[]>;plates:(Source&{bins:string[];credit:string;title:string;note:string})[]};
export type Site={slug:string;box:number[];records:(Row&{bbl?:string})[];images:Record<number,Source>;
  masks?:Record<number,{rings:XY[][]}>};
type Ctx=CanvasRenderingContext2D;
const sand="#ffbf74",ice="#80e7fb",lime="#adf6a9",red="#ff7291",mid="#263e4d";
const arch="3347227";
export function unpack(raw:string,base:XYZ){
  const binary=atob(raw);
  if(!binary.length||binary.length%6)throw Error("Invalid point data");
  const v=new DataView(Uint8Array.from(binary,x=>x.charCodeAt(0)).buffer);
  const points:XYZ[]=[];
  for(let i=0;i<v.byteLength;i+=6)
    points.push([base[0]+v.getInt16(i,true)/100,base[1]+v.getInt16(i+2,true)/100,v.getInt16(i+4,true)/100]);
  return points;
}
function road(line:XY[],xy:(p:XY)=>XY){
  const p=new Path2D();
  for(const [i,q] of line.entries()){
    if(!i)p.moveTo(...xy(q));else p.lineTo(...xy(q));
  }
  return p;
}
function label(c:Ctx,x:number,y:number,msg:string,color="#edf4f6"){
  c.font="600 24px system-ui";
  c.fillStyle=color;
  c.fillText(msg,x,y);
}
function paint(c:Ctx,path:Path2D,color:string,width:number,fill?:string){
  if(fill){c.fillStyle=fill;c.fill(path,"evenodd")}
  c.strokeStyle=color;c.lineWidth=width;c.stroke(path);
}
export function extent(t:Target,row:Row|undefined){
  const coords=(row?.parts??t.parts!).flat(2);
  const [a,b]=[0,1].map(i=>Math.min(...coords.map(p=>p[i])));
  const [r,n]=[0,1].map(i=>Math.max(...coords.map(p=>p[i])));
  let x=(a+r)/2,y=(b+n)/2,w=Math.max(76,(r-a)*1.28,(n-b)*1.28);
  if(t.bin===arch)w=72;
  if(t.bin[0]==="4"){x=0;y=2;w=116}
  if(t.bin[0]==="1"){x=-57;y=116;w=92}
  const scale=800/w;
  const xy=([u,v]:XY):XY=>[400+(u-x)*scale,400+(y-v)*scale];
  const path=(parts:Parts)=>{
    const p=new Path2D();
    for(const poly of parts)for(const ring of poly)p.addPath(road(ring,xy));
    return p;
  };
  return {x,y,w,scale,xy,path};
}
type Frame=ReturnType<typeof extent>;
export function plans(c:Ctx,frame:Frame,site:Site,group:Series,t:Target,layer:string,mode:string,cloud:boolean){
  const {xy,path,scale}=frame;
  const hits:Array<{id:string;path:Path2D}>=[];
  c.fillStyle="#102330";c.fillRect(0,0,800,800);
  for(let i=-20;i<=20;i++){
    const v=400+10*scale*i;
    c.fillStyle=mid;c.fillRect(0,v,800,1);c.fillRect(v,0,1,800);
  }
  const visible=new Set(group.cases.map(x=>x.uid));
  for(const r of site.records){
    if(!r.parts||!["pilot","building"].includes(r.kind)||visible.has(r.id))continue;
    paint(c,path(r.parts),"#476170",1.7,mid);
  }
  c.setLineDash([10,7]);
  for(const e of group.segments)paint(c,road(e.line,xy),ice,2.4);
  c.setLineDash([]);
  for(const p of [...group.cases.filter(p=>p!==t),t]){
    const rec=site.records.find(r=>r.id===p.uid);
    const parts=rec?.parts??p.parts!;
    if(!rec||p===t&&p.parts){
      c.setLineDash([10,6]);paint(c,path(p.parts!),p===t?sand:"#b9956a",p===t?4:2);c.setLineDash([]);
    }
    if(rec)paint(c,path(parts),p===t?sand:"#adc6d4",p===t?5:2.5,p===t?"#794e31":"#395465");
    hits.push({id:p.bin,path:path(parts)});
  }
  for(const s of group.contacts)if(s.bin===t.bin||s.other===t.bin)
    paint(c,road(s.line,xy),red,7);
  for(const s of group.returns)if(s.bin===t.bin)paint(c,road(s.line,xy),lime,7);
  const sample=t.flights?.[layer];
  if(sample&&cloud){
    c.fillStyle=t.bin===arch?"#b1f5ff":"#7ee6ffac";
    const dots=unpack(sample.ground??sample.roof,sample.base);
    const size=t.bin===arch?3.5:frame.w>130?1.6:3;
    for(const [u,v] of dots){
      const [x,y]=xy([u,v]);
      c.fillRect(x-size/2,y-size/2,size,size);
    }
  }
  if(t.bin===arch)for(const base of group.piers[mode])paint(c,path(base.parts),lime,4);
  if(t.bin[0]==="4"){
    for(const s of group.segments){
      const [x,y]=xy(s.line[0][0]===0?s.line[1]:s.line.at(-2)!);
      const d=Math.hypot(x-400,y-400);
      const u=400+(x-400)*309/d,v=400+(y-400)*309/d;
      c.fillStyle="#0b1a27eb";c.fillRect(u-57,v-21,114,39);
      c.textAlign="center";label(c,u,v+8,s.id,ice);c.textAlign="left";
    }
  }
  c.fillStyle="#091a24dc";c.fillRect(0,748,800,52);
  const m=frame.w>130?25:10;
  c.fillStyle=ice;c.fillRect(22,774,scale*m,4);
  label(c,34+scale*m,783,m+" m");label(c,661,783,"N  ↑",ice);
  return hits.reverse();
}

export function aerial(c:Ctx,site:Site,frame:Frame,image:HTMLImageElement,target:Target,
                       epoch:number,show:boolean,edge:boolean,full:boolean){
  if(epoch===1912){
    const [a,b,r,n]=full?[0,0,image.width,image.height]:target.box!;
    const k=800/Math.max(r-a,n-b);
    c.drawImage(image,a,b,r-a,n-b,400-(r-a)*k/2,400-(n-b)*k/2,(r-a)*k,(n-b)*k);
    return;
  }
  const [a,b,r,n]=site.box;
  const {xy,path,scale}=frame;
  c.fillStyle="#231e28";c.fillRect(0,0,800,800);
  const [x,y]=xy([a,n]);
  c.drawImage(image,x,y,(r-a)*scale,(n-b)*scale);
  for(const ring of site.masks?.[epoch]?.rings??[])
    paint(c,road(ring,xy),"#ff8291",2,"#94253b88");
  const limit=Math.ceil(x+(r-a)*scale);
  if(limit<760&&!edge){
    c.save();c.translate(limit+32,88);c.rotate(Math.PI/2);
    label(c,0,0,"OUTSIDE AERIAL FRAME",sand);c.restore();
  }
  if(edge){
    c.fillStyle="#192834";c.fillRect(390,0,410,800);
    label(c,411,62,"SIMULATED GAP",sand);
  }
  if(show){
    const parts=site.records.find(r=>r.id===target.uid)?.parts??target.parts!;
    paint(c,path(parts),"#152c37",7);paint(c,path(parts),sand,3);
  }
}

export function profile(c:Ctx,t:Target,row:Row|undefined,flight:string,axis:XY,mesh?:Float32Array){
  c.fillStyle="#102330";c.fillRect(0,0,800,800);
  if(!row?.parts||!row.height){
    label(c,46,360,"Lot outline only",sand);
    label(c,46,420,"Outside the modeled selection.");
    label(c,46,460,"Building history unresolved.");
    return;
  }
  const s=t.flights?.[flight];
  const coord=(x:number,y:number)=>x*axis[0]+y*axis[1];
  const us=row.parts.flat(2).map(([x,y])=>coord(x,y));
  const points=s?unpack(s.roof,s.base):[];
  const lo=Math.min(...us),hi=Math.max(...us);
  let zmax=row.height,bottom=0;
  for(const q of points){zmax=Math.max(zmax,q[2]);bottom=Math.min(bottom,q[2])}
  if(mesh)for(let i=2;i<mesh.length;i+=3)zmax=Math.max(zmax,mesh[i]);
  let left=lo,right=hi;
  if(mesh)for(let i=0;i<mesh.length;i+=3){
    const m=coord(mesh[i],mesh[i+1]);
    left=Math.min(m,left);right=Math.max(m,right);
  }
  const scale=Math.min(628/(right-left),560/(zmax-bottom));
  const u=(x:number)=>420+(x-(right+left)/2)*scale;
  const v=(z:number)=>690-(z-bottom)*scale;
  const step=zmax>36?10:zmax>15?5:2;
  const every=Math.max(step,Math.ceil(45/scale/step)*step);
  for(let z=0;z<=zmax;z+=every){
    c.fillStyle="#39505d";c.fillRect(84,v(z),690,2);
    label(c,12,v(z)+7,z+" m","#c6d7de");
  }
  c.fillStyle="#785038";
  if(mesh){
    for(let i=0;i<mesh.length;i+=9){
      c.beginPath();
      for(let j=i;j<i+9;j+=3)c.lineTo(u(coord(mesh[j],mesh[j+1])),v(mesh[j+2]));
      c.closePath();c.fill();
    }
  }else c.fillRect(u(lo),v(row.height),scale*(hi-lo),row.height*scale);
  c.setLineDash([10,6]);c.strokeStyle=sand;c.lineWidth=3;
  c.beginPath();c.moveTo(84,v(row.height));c.lineTo(772,v(row.height));c.stroke();c.setLineDash([]);
  c.fillStyle="#92edffdc";
  const d=points.length>3500?3:5;
  for(const [x,y,z] of points)c.fillRect(u(coord(x,y))-d/2,v(z)-d/2,d,d);
  label(c,25,47,"Inventory  "+row.height.toFixed(2)+" m",sand);
  label(c,25,85,s?"Inset median  "+s.percentiles[1].toFixed(2)+" m":"No survey selection",ice);
  label(c,25,764,"Projected inventory span  "+(hi-lo).toFixed(1)+" m");
}

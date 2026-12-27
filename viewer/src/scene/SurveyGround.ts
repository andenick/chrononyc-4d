import * as T from "three";
import excluded from "../../../research/r1/twentieth/grid/limitsC.json";
import areaMesh from "../../../research/r1/twentieth/grid/c.json";
import mesh from "../../../research/r1/nineteenth/terrain/b.json";
import {sections} from "./GradeSection";

export const firstCell=10000;
const grids:Record<string,number[][]>=mesh;
const shared:Record<string,number[][]>=areaMesh;
type View={grid?:string;key:string;eye:number[];target:number[]};

export function tiles(v:View){
  const [x,y]=v.eye,[a,b]=v.target;
  const length=Math.hypot(a-x,b-y),dx=(a-x)/length,dy=(b-y)/length;
  const base=sections[v.key].base;
  return (v.grid?shared[v.grid]:grids[v.key]).map(([s,t,...values],i)=>{
    const points=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,w],j)=>v.grid?[s+u,t+w,values[j]/1000-base]:[
      x+(s+u)*dx-(t+w)*dy,y+(s+u)*dy+(t+w)*dx,values[j]/1000-base
    ]);
    return {points,code:firstCell+i,s,t,count:values[4],heights:values.slice(0,4)};
  });
}

export function groundGeometry(v:View){
  const geometry=new T.BufferGeometry();
  const centers:number[]=[];
  const xyz:number[]=[],ink:number[]=[],serial:number[]=[];
  for(const cell of tiles(v)){
    const {points,code,t,s}=cell;
    const color=new T.Color(t?0x458f91:0x7be0bd);
    if(v.grid)color.set((s+t)%4===0?0x599c9d:0x77c8b5);
    else if(s%4===1)color.multiplyScalar(.77);
    for(const i of [0,1,2,0,2,3]){
      if(v.grid)centers.push(s,t);
      xyz.push(...points[i]);ink.push(...color.toArray());serial.push(code);
    }
  }
  geometry.setAttribute("position",new T.Float32BufferAttribute(xyz,3));
  geometry.setAttribute("color",new T.Float32BufferAttribute(ink,3));
  geometry.setAttribute("serial",new T.Float32BufferAttribute(serial,1));
  if(v.grid)geometry.setAttribute("squareCenter",new T.Float32BufferAttribute(centers,2));
  geometry.computeVertexNormals();
  return geometry;
}

export function describeGround(v:View,code:number){
  const cell=tiles(v)[code-firstCell];
  const z=cell.heights;
  const meters=(mm:number)=>(mm/1000).toFixed(3);
  if(v.grid)return `2017 · E ${cell.s} · N ${cell.t} m · ${meters(Math.min(...z))}–${meters(Math.max(...z))} m NAVD88 · ${cell.count} returns`;
  const side=cell.t===0?"center":cell.t<0?"right":"left";
  return `2017 · ${cell.s} m ahead · ${side} · ${meters(Math.min(...z))}–${meters(Math.max(...z))} m NAVD88 · ${cell.count} returns`;
}

// Oblique projection of the actual triangles. Each strip has its own height scale.
export function diagram(v:View,chosen:number){
  if(v.grid)return areaPlan(v,chosen);
  const parts=tiles(v),heights=parts.flatMap(tile=>tile.heights);
  const low=Math.min(...heights),high=Math.max(...heights);
  const length=sections[v.key].length;
  const sx=684/length,sy=58/Math.max(high-low,450);
  const selected=chosen>=firstCell?describeGround(v,chosen):"Select a square here or in the record list.";
  const point=(s:number,t:number,h:number)=>
    [38+s*sx+(t+3)*10,107-(h-low)*sy-11*t].map(n=>n.toFixed(2)).join(",");
  const surfaces=parts.sort((a,b)=>b.t-a.t).map(tile=>{
    const vertices=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b],j)=>
      point(tile.s+a,tile.t+b,tile.heights[j]));
    const shade=chosen===tile.code?"#ffbd57":tile.t?"#399099":"#7be0bd";
    const face=(i:number[])=>`<polygon points="${i.map(k=>vertices[k]).join(" ")}"/>`;
    return `<g data-code="${tile.code}" fill="${shade}">${face([0,1,2])}${face([0,2,3])}</g>`;
  }).join("");
  const windows=sections[v.key].sections;
  const step=756/windows.length;
  const plan=windows.flatMap(({s,before},i)=>[2,0,-2].map((t,j)=>{
    const tile=parts.find(p=>p.s===s&&p.t===t);
    const fill=tile?tile.code===chosen?"#ffbd57":t?"#399099":"#7be0bd":before?"#ff9080":"#596975";
    return `<rect x="${32+i*step}" y="${183+j*19}" width="${step}" height="19" fill="${fill}"
      ${tile?`data-plan="${tile.code}"`:""}/>`;
  })).join("");
  return `<div class="q-row"><b>Survey strip · ${parts.length} squares</b><span role="status">${selected}</span></div>
    <svg role="img" aria-label="Survey strip from observer to aim, left flank above center, right flank below" viewBox="0 0 820 246">
    <g stroke="#092735" stroke-linejoin="round" stroke-width="1">${surfaces}</g>
    <g fill="#e2f7ff" font-size="15"><text x="12" y="168">Observer</text>
    <text x="410" y="168" text-anchor="middle">${(low/1000).toFixed(2)}–${(high/1000).toFixed(2)} m NAVD88</text>
    <text x="808" y="168" text-anchor="end">Aim · ${length.toFixed(1)} m</text></g>
    <g stroke="#092735" stroke-width="1">${plan}</g></svg>
    <p>Above · Each view scales height separately. Seams can appear between adjacent squares. Below · Coverage by distance, left flank first. Mint and teal mark fitted ground, red marks weak support, gray marks the footprint limit. Some returns were held out for testing.${v.key==="bkFront"?" Large errors remain at the library steps.":""}</p>`;
}

function areaPlan(v:View,chosen:number){
  const cells=tiles(v);
  const omitted=excluded[v.grid as keyof typeof excluded] as [number,number,string][];
  const xs=cells.map(p=>p.s).concat(omitted.map(c=>c[0])),ys=cells.map(p=>p.t).concat(omitted.map(c=>c[1]));
  const why:Record<string,[string,string]>={
    edge:["#4f6178","Survey edge"],building:["#9763aa","Building"],spread:["#f28770","Wide spread"],sparse:["#955c32","Few returns"]
  };
  const legend=Object.entries(why).map(([k,[ink,label]])=>{
    const count=omitted.filter(row=>row[2]===k).length;
    return count?`<span><i style="background:${ink}"></i>${label} · ${count}</span>`:"";
  }).join("");
  const blanks=omitted.map(([a,b,k])=>`<rect data-gap="${k}" x="${a-1}" y="${-b-1}" width="2" height="2" fill="${why[k][0]}"/>`).join("");
  const heights=cells.flatMap(p=>p.heights),lo=Math.min(...heights),hi=Math.max(...heights);
  const [x,y]=v.eye,[u,w]=v.target;
  const left=Math.min(x,u,...xs)-4,right=Math.max(x,u,...xs)+4;
  const top=Math.max(y,w,...ys)+4,bottom=Math.min(y,w,...ys)-4;
  const caption=chosen>=firstCell?describeGround(v,chosen):"Select a grid square here or in the record list.";
  const rects=cells.map(c=>{
    const f=(c.heights.reduce((a,b)=>a+b)/4-lo)/Math.max(1,hi-lo);
    const ink=c.code===chosen?"#ffc15a":`hsl(${205-53*f} 54% ${37+40*f}%)`;
    return `<rect data-code="${c.code}" x="${c.s-1}" y="${-c.t-1}" width="2" height="2" fill="${ink}"/>`;
  }).join("");
  return `<div class="q-row"><b>Shared ground · ${cells.length} squares</b><span role="status">${caption}</span></div>
    <svg class="area-plan" role="img" aria-label="North-up survey coverage in the local grid" viewBox="${left} ${-top} ${right-left} ${top-bottom}">
      <g stroke="#0c2230" stroke-width=".09">${blanks}${rects}</g>
      <g pointer-events="none" stroke="white" stroke-width=".32">
        <path d="M${x} ${-y}L${u} ${-w}"/>
        <circle cx="${x}" cy="${-y}" r="1.15" fill="#122936"/><circle cx="${u}" cy="${-w}" r=".6" fill="white"/>
      </g>
    </svg>
    <div class="q-row g-key">${legend}</div>
    <p>Grid north up · Each square spans 2 m. Blue is lower and mint higher (${(lo/1000).toFixed(2)}–${(hi/1000).toFixed(2)} m NAVD88). White line from observer to aim. Coordinates are local to this area. Excluded cells appear only on this diagram. The grid can stop short of walls and the camera.</p>`;
}

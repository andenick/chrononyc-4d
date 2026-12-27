import * as T from "three";
import { eligible, type DatedShape } from "./SceneDates";
import { withheld } from "./EvidenceHolds";
import { label as identity } from "./IdentityNotes";
import "./linked-plan.css";

type XY=[number,number];
type Row=DatedShape & {name:string;source:string;point?:XY;parts?:XY[][][];mesh?:string};
type Frame={slug:string;records:Row[];box:number[];masks?:Record<number,{rings:XY[][]}>};
type Site={center:XY;width:number;span:number;z:number;offset:number[];
  subjects:[string,string][];dates:string[];note:string};
const latest="2026-12-26";
const sites:Record<string,Site>={
  charlotte_st:{center:[50.2949,-94.6495],width:108,span:84,z:2,offset:[410,-660,1100],
    subjects:[["2010282","1565 Charlotte"]],
    dates:["1924-07-01","1977-10-05","1981-01-01","1985-11-21","1996-07-01",latest],
    note:"BIN 2010282 · Lot 32. The three earlier address proxies lie over 100 m away. The 1912 Bromley plate has different numbering. The November 1985 deeds do not date occupancy. A missing model cannot establish clearance."},
  eastern_pkwy:{center:[-118.8057,-55.9221],width:100,span:68,z:13,offset:[-90,-960,340],
    subjects:[["3347227","Memorial Arch"]],
    dates:["1892-10-20","1892-10-21","1898-01-01","1898-12-31","1900-12-31","1901-12-31","1924-07-01",latest],
    note:"LP-00821 · The map selects the footprint. The archway is open in 3D. Parks dates the dedication to 21 Oct 1892. Later groups are year-end studies. The 1924 shadow remains displaced even with later survey heights."},
  union_square:{center:[-23.9894,-51.8855],width:56,span:29,z:1.8,offset:[115,-800,920],
    subjects:[["1676","Washington"]],
    dates:["1924-07-01","1931-07-01","1936-07-01","1951-07-01","2026-01-01",latest,"2026-12-27"],
    note:"Parks 1676 · The plinth study uses modern dimensions and an estimated axis. The gold disk is a separate plaque record. No figure or facing is inferred. Earlier placements and the 1931–36 transition remain unresolved."},
  astoria_33_31:{center:[0,2],width:156,span:137,z:3,offset:[-210,-435,1290],
    subjects:[["4008898","SE"],["4009053","NE"],["4008438","SW"],["4430932","NW"],["4430931","Same lot"]],
    dates:["1924-07-01","1925-01-01","1928-07-01","1929-01-01","1951-07-01",latest],
    note:"The northwest building shares a lot with 30-94 33 St. Select each in turn. A 1927 directory lists 31-05 33rd Street. Its connection to 33-02 in 1924 is uncertain. Door locations remain unknown."}
};

export function reviewEligible(r:DatedShape,date:string){
  if(r.kind==="monument" && date!==latest)return false;
  if(r.bin==="2010282" && date<"1986-01-01")return false;
  if(r.bin==="3347227"){
    if(date<"1892-10-21")return false;
    // No intra-year bronze group dates. The last day selects a year-end
    // comparison only. Do not substitute an earlier or later phase.
    if(["1898","1900","1901"].includes(date.slice(0,4))&&!date.endsWith("-12-31"))return false;
  }
  return eligible(r,date);
}

export function washington(r:Row){return r.id==="6rrm-vxj9-1676-0" && !!r.point}
const axis=28*Math.PI/180;
export const plinth=[[2.9718,5.1816,.254],[2.3622,4.572,3.7084]] as const;
export function plinthParts(r:Row):XY[][][]{
  const [cx,cy]=r.point!;
  const [w,h]=plinth[0];
  return [[[[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]].map(([i,j]):XY=>[
    cx+(i*w*Math.cos(axis)+j*h*Math.sin(axis))/2,
    cy+(-i*w*Math.sin(axis)+j*h*Math.cos(axis))/2])]];
}
export function plinthGeometry(r:Row){
  let base=0;
  return plinth.map(([w,h,d])=>{
    const box=new T.BoxGeometry(w,h,d).rotateZ(-axis).translate(...r.point!,base+d/2);
    base+=d;
    return box;
  });
}

const el=<E extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as E;

export function linkedPlan<R extends Row>(area:Frame & {records:R[]},choose:(row:R|null)=>void,changeDate:(iso:string)=>void){
  const site=sites[area.slug];
  const host=el("paired-panel");
  host.innerHTML=`
    <div class="link-title"><strong>Linked plan</strong><button id="pair-home">Recenter</button><button id="close-pair">Close</button></div>
    <div class="link-meta"><span id="map-caption"></span><span>Grid N ↑</span></div>
    <canvas id="locator" width="720" height="480" aria-label="Plan. Select an outline or use the subject buttons below."></canvas>
    <div id="pair-pick" role="status" aria-live="polite"></div>
    <div id="pair-subjects"></div>
    <div id="pair-steps"><button id="earlier" aria-label="Previous record date">−</button><select id="moment" aria-label="Record date"></select><button id="later" aria-label="Next record date">+</button></div>
    <div class="link-row"><label><input type="checkbox" id="base-only"> Image only</label><span id="pair-total"></span></div>
    <p id="pair-key">Mint outlines · Orange selection · Pink scan gaps</p>
    <p id="pair-context"></p>`;
  const map=el<HTMLCanvasElement>("locator"),ctx=map.getContext("2d")!,only=el<HTMLInputElement>("base-only");
  const menu=el<HTMLSelectElement>("moment");
  el("pair-context").textContent="Site note · "+site.note;
  const subjects=site.subjects.map(([id,title])=>{
    const row=area.records.find(r=>id==="1676"?washington(r):r.bin===id) as R|undefined;
    if(!row)throw Error("Missing review subject");
    const b=document.createElement("button");
    b.dataset.subject=id;b.textContent=title;b.onclick=()=>choose(row);
    b.title=row.name;el("pair-subjects").append(b);
    return {b,row};
  });
  for(const iso of site.dates)menu.add(new Option(iso,iso));
  menu.onchange=()=>changeDate(menu.value);
  el("earlier").onclick=()=>changeDate(site.dates.filter(d=>d<menu.value).at(-1)??site.dates[0]);
  el("later").onclick=()=>changeDate(site.dates.find(d=>d>menu.value)??site.dates.at(-1)!);
  let paths:[R,Path2D][]=[];
  let refresh:(()=>void)|undefined;
  let shown=false;
  only.onchange=()=>refresh?.();
  map.onclick=e=>{
    if(!shown||only.checked||!map.dataset.frame)return;
    const rect=map.getBoundingClientRect(),x=(e.clientX-rect.left)*720/rect.width,y=(e.clientY-rect.top)*480/rect.height;
    choose(paths.slice().reverse().find(([,p])=>ctx.isPointInPath(p,x,y,"evenodd"))?.[0]??null);
  };
  function clear(){
    ctx.clearRect(0,0,720,480);
    paths=[];refresh=undefined;
    delete map.dataset.frame;
    el("pair-pick").textContent="";
    delete el("pair-pick").dataset.present;
    el("pair-total").textContent="";
    el("pair-key").textContent="";
    menu.value="";
    el("map-caption").textContent="";
    for(const {b} of subjects)b.removeAttribute("aria-pressed");
  }
  function paint(year:number,date:string,rows:R[],selected:R|undefined,img:HTMLImageElement|undefined,
                 cx:number,cy:number,missing:number,phase?:number){
    if(!shown)return;
    refresh=()=>paint(year,date,rows,selected,img,cx,cy,missing,phase);
    menu.querySelector("[data-extra]")?.remove();
    if(!site.dates.includes(date)){
      const o=new Option(date,date);o.dataset.extra="true";menu.add(o);
    }
    menu.value=date;
    el<HTMLButtonElement>("earlier").disabled=date<=site.dates[0];
    el<HTMLButtonElement>("later").disabled=date>=site.dates.at(-1)!;
    for(const {b,row} of subjects)b.setAttribute("aria-pressed",String(row===selected));
    ctx.fillStyle="#101d27";ctx.fillRect(0,0,720,480);
    const width=site.width,scale=720/width;
    const u=(x:number)=>360+(x-cx)*scale,v=(y:number)=>240-(y-cy)*scale;
    const [x,y,a,b]=area.box;
    if(img)ctx.drawImage(img,u(x),v(b),(a-x)*scale,(b-y)*scale);
    paths=[];
    const ring=(p:Path2D,xy:XY[])=>{
      xy.forEach(([x,y],i)=>i?p.lineTo(u(x),v(y)):p.moveTo(u(x),v(y)));
      p.closePath();
    };
    const onMap: R[]=[];
    const scan=document.createElement("canvas");
    scan.width=180;scan.height=120;
    const alpha=scan.getContext("2d")!;
    alpha.scale(.25,.25);
    for(const coords of area.masks?.[year]?.rings??[]){
      const p=new Path2D();ring(p,coords);
      if(!only.checked){ctx.fillStyle="#fd419477";ctx.fill(p)}
      alpha.fill(p);
    }
    const gaps=!!area.masks?.[year]&&alpha.getImageData(0,0,180,120).data.some(v=>v!==0);
    for(const r of rows){
      const p=new Path2D();
      const parts=washington(r)?plinthParts(r):r.parts;
      if(parts){
        const pts=parts.flat(2);
        if(pts.every(t=>u(t[0])<0)||pts.every(t=>u(t[0])>720)||
           pts.every(t=>v(t[1])<0)||pts.every(t=>v(t[1])>480))continue;
        for(const poly of parts)for(const line of poly)ring(p,line);
      }else if(r.point){
        const [x,y]=r.point;
        if(Math.abs(x-cx)>width/2+3||Math.abs(y-cy)>width/3+3)continue;
        p.arc(u(x),v(y),scale*3,0,2*Math.PI);
      }else continue;
      onMap.push(r);
      if(!only.checked)paths.push([r,p]);
    }
    paths.sort(([a],[b])=>Number(a===selected)-Number(b===selected));
    for(const [r,p] of paths){
      const focus=r===selected;
      ctx.fillStyle=focus?"#ff6724a6":"#2ceac72b";ctx.fill(p,"evenodd");
      ctx.strokeStyle="#152a33";ctx.lineWidth=focus?10:5;ctx.stroke(p);
      ctx.strokeStyle=focus?"#ffad60":"#9ff3db";ctx.lineWidth=focus?6:2.8;ctx.stroke(p);
    }
    const included=selected&&rows.includes(selected);
    const code=selected?.bin|| (selected&&washington(selected)?"1676":selected?.id);
    const label=selected?(washington(selected)?"Washington":identity(selected))+" · "+code:"No selection";
    let state=selected?included?"Included":"Withheld":"Pick a shape in either view";
    if(selected&&!included){
      if(selected.mesh&&reviewEligible(selected,date)&&!withheld.has(selected.id))state="Asset unavailable";
      else if(selected.kind==="monument")state="Modern inventory only";
      else if(selected.bin==="3347227")state="Phase withheld";
      else if(selected.bin==="2010282")state="No supported start by this date";
      else if(selected.built===Number(date.slice(0,4)))state="Construction year uncertain";
      else if(withheld.has(selected.id))state="Disputed record";
    }
    if(included&&selected?.bin==="3347227"&&phase)state=phase+" study";
    if(included&&selected&&washington(selected))state="Plinth study";
    if(included&&selected&&!onMap.includes(selected))state+=" · outside plan";
    const status=el("pair-pick");
    status.dataset.present=String(!!included);
    status.textContent=label+" · "+state;
    el("map-caption").textContent=(img?year+(year===1947?" map":" aerial"):"Image unavailable")+" · "+width+" m";
    el("pair-total").textContent=missing?
      missing+(missing===1?" model missing":" models missing"):
      rows.length+(rows.length===1?" record in scene":" records in scene");
    el("pair-key").textContent=(only.checked?"Plan outlines and picking off": "Mint outlines · Orange selection"+(gaps?" · Pink scan gaps":""))+". Gaps do not prove vacancy.";
    map.dataset.frame=JSON.stringify({cx,cy,width,year,date,ids:paths.map(([r])=>r.id),
      gaps,selected:selected?.id??"",included:!!included,missing,photo:!!img,only:only.checked,phase:phase??null,accepted:false});
  }
  return {site,primary:subjects[0].row,paint,clear,get shown(){return shown},
    toggle(open:boolean){
      shown=open;host.hidden=!open;el("open-pair").hidden=open;
      document.querySelector(".review")!.classList.toggle("linked",open);
      for(const link of document.querySelectorAll<HTMLAnchorElement>(".review nav a")){
        const url=new URL(link.href);
        if(open)url.searchParams.set("pair","1");
        else url.searchParams.delete("pair");
        link.href=url.href;
      }
      only.checked=false;clear();
    }};
}

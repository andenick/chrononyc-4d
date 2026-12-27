import {reviewEligible} from "./LinkedPlan";
import {withheld} from "./EvidenceHolds";
import {photograph,type Source} from "./ReviewAssets";
import type {DatedShape} from "./SceneDates";
import "./change-review.css";

type XY=[number,number];
type Row=DatedShape & {name:string;bbl?:string;height?:number;source:string};
type Frame=Source & {bin:string;uid:string;neighbors:{uid:string;parts:XY[][][]}[];masks:Record<number,XY[][]>};
export type Changes={years:number[];public:false;accepted:false;cases:Frame[]};
const notes:Record<string,[number,number,string,string]>={
  "2126638":[2020,2022,"Parking stripes give way to a long pale roof. Check the 2024 details too.",
    "General construction permit X00541811 in 2021. Initial certificate in October 2022, final in 2023. The finished model stays hidden through 2022."],
  "2124572":[2006,2014,"Compare the divided surface, dark roof in 2008 and lighter cover in 2014.",
    "Job 200738835 proposed one story. Alteration 201055366 proposed three. Both 1554 and 1556 have high roofs in the 2013–14 survey. Their models start in 2014."],
  "3395389":[2006,2010,"Inspect the deep shadow in 2006 and the irregular southern end in 2008.",
    "The 2006 permit for job 302083849 names 1 Eastern Parkway. The model first appears in 2010 based on roof shape. First use is unknown."],
  "3349056":[2001,2006,"Compare the central white shape and the later tan roof equipment.",
    "Job 300951129 uses 939 Union on the earlier lot. Its permit and sign-off bracket several years. The address point spans 937–939. The 2003 model date is uncertain."],
  "1084306":[2018,2020,"Compare the low roof and the disrupted surface. A striped roof appears in 2022.",
    "Two footprints use this BIN. Demolition 123654296 and new construction 121189203 have 2019 permits. The 1994 match is disputed. Initial certificate for the new building in 2021."],
  "1087833":[2006,2008,"The long narrow roof differs from the disturbed corner in 2006.",
    "Demolition 104190750 and new building 104059787 both have 2005 permits. The earlier building lacks a start year. The 2007 model is provisional."],
  "4542385":[2010,2012,"Both sites appear within a broad brown area in 2010. A pale roof spans much of the view by 2012.",
    "Lot 57. Demolition 420050900 was signed off in 2010. The adjacent certificate names 31-34 but refers to lot 54. Do not transfer it here."],
  "4538214":[2010,2012,"Check the northern part of the roof. A continuous light area does not prove a common wall.",
    "Lot 54. The 2012 temporary certificate for 420029392 uses 31-34 and this BIN. PLUTO names lot 54 as 31-30."],
};
const label=(y:number)=>y===2001?"2001–02":String(y);

export function mountChanges(name:string,records:Row[],series:Changes,go:(id:string,sample:string)=>void){
  if(series.accepted!==false||series.public!==false||series.cases.length!==2)throw Error("Invalid date inventory");
  const rows=new Map(records.map(r=>[r.id,r]));
  const d=document.createElement("dialog");
  d.id="changes";d.setAttribute("aria-labelledby","n-title");
  d.innerHTML=`
    <div class="n-head"><h2 id="n-title">Construction dates</h2><select aria-label="Area" id="n-area"></select><button id="n-close">Close</button></div>
    <div class="n-head n-site"><select aria-label="Building" id="n-case"></select><span id="n-id"></span></div>
    <div id="n-status" role="status"></div><div id="n-fail" hidden role="alert">Source could not be verified. <button id="n-retry">Retry</button></div>
    <div class="n-grid">
      <article><label for="n-left">Reference</label><select id="n-left"></select><canvas id="n-first" width="512" height="512" aria-label="Reference aerial"></canvas></article>
      <article><label for="n-right">Compare</label><select id="n-right"></select><canvas id="n-second" width="512" height="512" aria-label="Comparison aerial"></canvas></article>
      <article><label for="n-date">Model · June 15</label><select id="n-date"></select><canvas id="n-plan" width="512" height="512" aria-label="Model plan in the same grid"></canvas></article>
    </div>
    <div class="n-bar"><label><input id="n-trace" type="checkbox"> Modern outline</label>
      <label><input id="n-sync" type="checkbox" checked> Follow comparison year</label>
      <button id="n-pin">Set as reference</button><button id="n-go">Open model in 3D</button></div>
    <div id="n-strip" role="group" aria-label="Choose comparison image"></div>
    <div class="n-notes"><p id="n-reading"></p><p id="n-filing"></p></div>
    <p class="n-credit">NYC OTI aerial mosaics · CC BY 4.0 · Cropped and compressed. Mosaic labels give survey periods only. Grid north up. Alignment unverified. Orange dashes mark the modern footprint. Model years are provisional. The 3D view uses a 2024 background. Red marks known image damage.</p>`;
  document.querySelector(".review")!.append(d);
  const get=<E extends HTMLElement=HTMLElement>(key:string)=>d.querySelector<E>("#n-"+key)!;
  const select=(key:string)=>get<HTMLSelectElement>(key);
  const area=select("area"),pick=select("case"),left=select("left"),right=select("right"),date=select("date");
  const trace=get<HTMLInputElement>("trace"),sync=get<HTMLInputElement>("sync");
  const sheet=get("strip"),status=get("status");
  const panels=["first","second","plan"].map(k=>get<HTMLCanvasElement>(k).getContext("2d")!);
  const current=()=>series.cases[pick.selectedIndex];
  for(const a of document.querySelectorAll<HTMLAnchorElement>(".review nav a")){
    const u=new URL(a.href);
    for(const key of ["section","ground","pair","street"])u.searchParams.delete(key);
    u.searchParams.set("changes","1");
    area.add(new Option(a.textContent!,u.href,false,a.textContent===name));
  }
  area.onchange=()=>location.assign(area.value);
  for(const item of series.cases)pick.add(new Option(rows.get(item.uid)!.name,item.bin));
  for(const year of series.years)for(const s of [left,right])s.add(new Option(label(year),String(year)));
  for(let y=1924;y<=2026;y++)date.add(new Option(String(y)));
  const buttons=series.years.map(y=>{
    const b=document.createElement("button"),c=document.createElement("canvas");
    c.width=c.height=128;
    c.setAttribute("aria-hidden","true");
    b.append(c,label(y));
    b.onclick=()=>{
      right.value=String(y);choose();
      if(matchMedia("(max-width:720px)").matches)d.scrollTop=0;
    };
    sheet.append(b);
    return b;
  });
  function drawCell(ctx:CanvasRenderingContext2D,index:number){
    const w=ctx.canvas.width;
    ctx.drawImage(image!,index%7*256,Math.floor(index/7)*256,256,256,0,0,w,w);
  }
  function path(rings:XY[][]){
    const p=new Path2D();
    for(const ring of rings){
      ring.forEach(([x,y],i)=>i?p.lineTo(x*2,y*2):p.moveTo(x*2,y*2));
      p.closePath();
    }
    return p;
  }
  let image:HTMLImageElement|undefined, job:AbortController|undefined;
  const asOf=()=>date.value+"-06-15";
  function paint(){
    if(!image)return;
    const f=current(),ctx=panels[2];
    const outlines= (id:string)=>f.neighbors.find(r=>r.uid===id)!.parts.map(path);
    const locator=outlines(f.uid);
    for(const [i,s] of [left,right].entries()){
      const c=panels[i];
      drawCell(c,s.selectedIndex);
      c.fillStyle="#ba344398";
      for(const ring of f.masks[+s.value]??[])c.fill(path([ring]));
      if(trace.checked){
        c.save();c.lineWidth=4;c.setLineDash([10,7]);c.strokeStyle="#ffb74d";c.shadowColor="#000";c.shadowBlur=3;
        locator.forEach(p=>c.stroke(p));c.restore();
      }
    }
    ctx.fillStyle="#0d1c2a";ctx.fillRect(0,0,512,512);
    ctx.lineWidth=1;ctx.strokeStyle="#213240";
    for(let i=0;i<=512;i+=64){ctx.strokeRect(i,0,64,512);ctx.strokeRect(0,i,512,64)}
    const items=f.neighbors.map(n=>rows.get(n.uid)!).filter(r=>!withheld.has(r.id)&&reviewEligible(r,asOf()));
    const selected=items.filter(r=>r.bin===f.bin);
    if(selected.length>1)throw Error("Overlapping date states");
    for(const r of [...items.filter(r=>r.bin!==f.bin),...selected]){
      ctx.lineWidth=2;ctx.strokeStyle="#536879";ctx.fillStyle="#243b4c";
      if(r.bin===f.bin){
        ctx.fillStyle=r.id===f.uid?"#2a958e":"#9278bd";ctx.strokeStyle="#ffffff";
      }
      for(const p of outlines(r.id)){ctx.fill(p,"evenodd");ctx.stroke(p)}
    }
    ctx.save();ctx.lineWidth=3;ctx.setLineDash([10,7]);ctx.strokeStyle="#ffb457";
    locator.forEach(p=>ctx.stroke(p));ctx.restore();
    const r=selected[0];
    const state=r?r.id===f.uid?"Current":"Former":"Absent";
    d.dataset.uid=r?.id??"";d.dataset.phase=state;
    get<HTMLButtonElement>("go").disabled=!r;
    status.textContent=(r?state+" outline · "+r.height?.toFixed(2)+" m · "+(state==="Current"?"teal":"purple"):
      "No eligible subject · Missing geometry cannot show vacancy")+
      (right.value==="2001"?" · Composite image, select 2002 separately.":"");
    buttons.forEach((b,i)=>b.setAttribute("aria-pressed",String(i===right.selectedIndex)));
    d.dataset.state="ready";
  }
  function choose(){if(sync.checked)date.value=right.value;paint()}
  async function load(reset:boolean){
    job?.abort();
    const signal=(job=new AbortController()).signal;
    image=undefined;
    d.dataset.state="loading";d.dataset.uid="";d.dataset.phase="";
    get("fail").hidden=true;status.textContent="Checking image…";
    for(const ctx of panels)ctx.clearRect(0,0,512,512);
    for(const b of buttons){b.disabled=true;b.removeAttribute("aria-pressed");b.querySelector("canvas")!.getContext("2d")!.clearRect(0,0,128,128)}
    get<HTMLButtonElement>("go").disabled=true;
    const f=current(),row=rows.get(f.uid)!;
    const [a,b,reading,filing]=notes[f.bin];
    if(reset){left.value=String(a);right.value=String(b);date.value=right.value;sync.checked=true;trace.checked=false}
    get("id").textContent="BIN "+f.bin+"   ·   BBL "+row.bbl;
    get("reading").textContent=reading;
    get("filing").textContent=filing;
    try{
      const texture=await photograph(f,signal,1);
      const img=texture.image as HTMLImageElement;
      texture.dispose();
      if(signal.aborted)return;
      if(img.width!==1792||img.height!==512)throw Error("Unexpected grid");
      image=img;
      buttons.forEach((b,i)=>{drawCell(b.querySelector("canvas")!.getContext("2d")!,i);b.disabled=false});
      paint();
    }catch{
      if(!signal.aborted){d.dataset.state="failed";status.textContent="";get("fail").hidden=false;d.scrollTop=0}
    }
  }
  pick.onchange=()=>void load(true);
  date.onchange=()=>{sync.checked=false;paint()};
  trace.onchange=left.onchange=paint;sync.onchange=right.onchange=choose;
  get("pin").onclick=()=>{left.value=right.value;paint()};
  get("retry").onclick=()=>void load(false);
  get("go").onclick=()=>{if(d.dataset.uid){d.close();go(d.dataset.uid,asOf())}};
  get("close").onclick=()=>d.close();
  d.onclose=()=>job?.abort();
  function open(){d.showModal();d.scrollTop=0;void load(!date.value||!get("id").textContent)}
  document.getElementById("open-changes")!.onclick=open;
  return open;
}

import { mountUnresolved, reviewSource } from "./Unresolved";
import { label as identity, identityNote } from "./IdentityNotes";
import type { Area } from "./HistoricalReview";
import { reviewEligible } from "./LinkedPlan";
import { checkedBytes } from "./ReviewAssets";
import { transitions } from "./TimelineHolds";
import { withheld } from "./EvidenceHolds";
import "./reader.css";

type XY=[number,number];
type Row=Area["records"][number];
const get=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById("m-"+id) as T;
const stations:Record<string,[string,string]> = {
  charlotte_st:["2009865","P.S. 61 · school yard"],
  eastern_pkwy:["3347227","Memorial Arch · piers"],
  union_square:["1017788","Savings Bank · extension"],
  astoria_33_31:["4008898","33-02 · southeast corner"],
  separate_3029669:["3029669","Empire Boulevard"]
};
function outline(rings:XY[][]){
  const path=new Path2D();
  for(const [first,...rest] of rings){
    path.moveTo(...first);
    for(const p of rest) path.lineTo(...p);
    path.closePath();
  }
  return path;
}
function note(r:Row){
  switch(r.bin){
    case "1017788":return "The building was completed in 1907. LP-1945 dates the rear extension to 1955. The combined outline is withheld through 1955.";
    case "4008898":return "The lot year is 1924. Timing relative to the flight is unknown. Do not infer a doorway from an address.";
    case "4008510":return "Laser returns from 2013–14 and 2017 drop over 16 m inside this ring. Earlier conditions and ground level remain open.";
    case "3029667":return "Museum steps removed in 1936 (LPC LP-00155). Scan artifacts cross this site in 1924 and 1947. Do not trace them.";
    case "3029669":return "Separate site · current inventory only. The two street labels conflict.";
    case "3347227":return "1892 dedication. Compare bases only. The displaced shadow and later sculpture cannot date the outline.";
    case "2009865":return "A 1919 proposal for five stories does not establish completion. Look for the yard and rear projection.";
    default:return transitions[r.id]?.note ?? (withheld.has(r.id)?"Placement or date is disputed.":"");
  }
}
export function mountMapReader(data:Area,locations:Record<string,string[]>,years:number[],embedded:boolean,
  requested:boolean,name:string,question:string,evidence:string){
  const {slug,records,box:[west,south,east,north]}=data;
  const route=(key:string,reader=true)=>(reader?"?reader=1":"")+(embedded?"#":reader?"&review=":"?review=")+key;
  const annex="separate_3029669", isolated=slug===annex;
  const [bin,label]=stations[slug];
  const central=slug==="charlotte_st"||slug==="astoria_33_31";
  const photoYear=central?1941:1940;
  document.title=name+" · 2D atlas · ChronoNYC";
  document.body.innerHTML=`
    <main id="reader">
      <header><strong>ChronoNYC <b>4D</b></strong><span>Private atlas / 2D</span>
        <select id="m-area" aria-label="Study area"></select></header>
      <section aria-label="Map viewer">
        <div id="m-years" role="group" aria-label="Image year or map edition">
          ${years.map(y=>`<button value="${y}">${y}${y===1947?"<small> map</small>":""}</button>`).join("")}
        </div>
        <div class="map-frame">
          <canvas id="m-map" tabindex="0" aria-label="North up. Arrow keys to pan, plus and minus to zoom, Home to fit. Use the record list to select."></canvas>
          <div id="m-alert"><span role="status"></span> <button hidden id="m-retry">Retry</button></div>
        </div>
        <div class="map-tools"><button id="m-lines" aria-pressed="true">Outlines</button>
          <button id="m-less" aria-label="Zoom out">−</button><button id="m-more" aria-label="Zoom in">+</button>
          <button id="m-fit">Fit</button><small id="m-scale"></small></div>
      </section>
      <aside>
        <div class="map-kicker" id="m-label"></div><h1>${name}</h1>
        <p id="m-source"></p>
        <button id="m-station">Find ${label}</button>
        <label for="m-date">Record date</label>
        <select id="m-date"><option value="follow">Follow reference year</option>
          <option value="2026-12-26">Inventory · Dec 26, 2026</option></select>
        <p id="m-status" role="status"></p>
        <label for="m-search">Address, BIN or lot</label>
        <input id="m-search" type="search" placeholder="Search all records" autocomplete="off">
        <select id="m-index" aria-label="Matching records"></select>
        <article aria-live="polite" id="m-record"></article>
        <p>Teal outlines show candidate records. Gold marks your selection. A missing outline cannot establish vacancy.</p>
        ${data.inventory&&!isolated?'<button id="open-unresolved">Inspect withheld outlines</button>':""}
        <details><summary>Evidence and controls</summary><p>${question}</p><p>${evidence}</p>
        <p>Drag to pan. Pinch or use + and − to zoom. Tap inside an outline, or choose a record to center the view. Press Home on the map to fit.</p></details>
        ${(isolated||slug==="eastern_pkwy")?`<a href="${route(isolated?"eastern_pkwy":annex)}">${isolated?"Return to Eastern Parkway":"Separate site · Empire Boulevard"} →</a>`:""}
        ${requested?`<a id="m-back" href="${route(slug,false)}">Open full comparison →</a>`:"<p>WebGL 2 is unavailable. 3D studies require a compatible browser.</p>"}
        <footer>NYC Office of Technology and Innovation · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a> · USGS 1947, 1:24,000. Cropped and projected for review. Registration unverified.</footer>
      </aside>
    </main>`;

  const area=get<HTMLSelectElement>("area");
  for(const [key,[borough,title]] of Object.entries(locations))area.add(new Option(borough+" / "+title,key));
  if(isolated)area.add(new Option("Brooklyn / Separate site",annex));
  area.value=slug;
  area.onchange=()=>location.assign(route(area.value));
  const date=get<HTMLSelectElement>("date");
  for(let y=2025;y>=1892;y--)date.add(new Option(y+" · July 1",y+"-07-01"));
  const index=get<HTMLSelectElement>("index"), search=get<HTMLInputElement>("search");
  const canvas=get<HTMLCanvasElement>("map"), ctx=canvas.getContext("2d")!;
  const span=east-west, rise=north-south;
  const paths=new Map(records.map(r=>[r,r.parts?.map(outline)??[]]));
  const lines=get("lines"), retry=get("retry");
  let year=years[0], bitmap:ImageBitmap|undefined, request:AbortController|undefined;
  let active:Row[]=[], selected:Row|undefined, overlay=true;
  let w=0,h=0,x=(west+east)/2,y=(south+north)/2,zoom=1;
  mountUnresolved(data,name,()=>selected?.id);
  const base=()=>Math.min(w/span,h/rise);
  const scale=()=>base()*zoom;
  const local=(u:number,v:number):XY=>[x+(u-w/2)/scale(),y-(v-h/2)/scale()];
  const sample=()=>date.value==="follow"?(year===1947?photoYear:year)+"-07-01":date.value;
  const damage=()=>data.masks?.[year];
  function render(){
    x=Math.max(west,Math.min(east,x));
    y=Math.max(south,Math.min(north,y));
    const s=scale();
    const tx=w/2-s*x,ty=h/2+s*y;
    ctx.resetTransform();
    ctx.clearRect(0,0,canvas.width,canvas.height);
    canvas.dataset.view=JSON.stringify({w,h,x,y,s,year,date:sample(),overlay,selected:selected?.id??"",
      count:active.length,visible:!!selected&&active.includes(selected)&&overlay&&!!bitmap});
    get("scale").textContent="↑ N · "+zoom.toFixed(1)+"×";
    if(!bitmap||!s)return;
    ctx.save();
    ctx.scale(canvas.width/w,canvas.height/h);
    ctx.translate(tx,ty);
    ctx.scale(s,s);
    ctx.imageSmoothingQuality="high";
    ctx.drawImage(bitmap,west,north*-1,span,rise);
    ctx.scale(1,-1);
    if(overlay){
      ctx.lineJoin="round";
      ctx.lineWidth=1.25/s;
      for(const ring of damage()?.rings??[]){
        const path=outline([ring]);
        ctx.fillStyle="#e7267299";ctx.strokeStyle="#ff96b4";
        ctx.fill(path);ctx.stroke(path);
      }
      for(const r of active){
        if(r===selected)continue;
        ctx.strokeStyle=r.point?"#ffe486":"#28ecdf";
        if(r.point){
          ctx.beginPath();ctx.arc(...r.point,4/s,0,2*Math.PI);ctx.stroke();
        } else for(const path of paths.get(r)!)ctx.stroke(path);
      }
      if(selected&&active.includes(selected)){
        const focus=selected.point?[new Path2D()]:paths.get(selected)!;
        if(selected.point)focus[0].arc(...selected.point,6/s,0,2*Math.PI);
        for(const path of focus){
          ctx.fillStyle="#ffc74547";ctx.fill(path,"evenodd");
          ctx.strokeStyle="#2a210f";ctx.lineWidth=5/s;ctx.stroke(path);
          ctx.strokeStyle="#ffd155";ctx.lineWidth=3/s;ctx.stroke(path);
        }
      }
    }
    ctx.restore();
  }

  function populate(){
    const q=search.value.trim().toLowerCase();
    const matches=records.filter(r=>[identity(r),r.name,r.id,r.bin,r.bbl].some(t=>t?.toLowerCase().includes(q)));
    index.replaceChildren(new Option(matches.length+" records · choose one",""));
    for(const r of matches)index.add(new Option([identity(r),r.bin||r.id].join(" · "),r.id));
    if(selected&&matches.includes(selected))index.value=selected.id;
  }
  function update(){
    const r=selected, ref=year===1947?"USGS map":"NYC aerial";
    const gap=damage();
    active=records.filter(row=>reviewEligible(row,sample())&&(isolated||!withheld.has(row.id)));
    get("label").textContent=year+"  /  "+ref;
    get("source").textContent=year===1947?
      (central?"Central Park · 1941 photo, 1943 roads.":"Brooklyn · 1940 photo, 1942 roads. Pale lines cross the scan.")+
      " Compare street patterns only. Offsets may reach tens of metres.":
      "Mosaic · flight dates may vary."+(gap?" Pink marks scan damage. Exclude it from interpretation.":"");
    get("status").textContent=sample()+(overlay&&year!==1947&&Number(sample().slice(0,4))!==year?" · Different years":"")+" · "+active.length+" eligible"+(overlay?"":" · outlines off");
    get("record").textContent=r?[identity(r),identityNote(r),[r.bin&&"BIN "+r.bin,r.bbl&&r.bbl!=="None"&&"BBL "+r.bbl].filter(Boolean).join(" · "),
      active.includes(r)?(overlay?"Eligible":"Outlines off"):"Withheld for this view",
      gap?.affected.includes(r.id)?"Intersects scan damage.":"",note(r),
      year===1947&&r.bin==="2009865"?"The outline falls over the printed park. The school cannot be located from this sheet.":"",
      year===1947&&r.bin==="3347227"?"The cross is a map symbol. It cannot establish pier locations.":"",
      year===1924&&r.bin==="4008898"?"The modern outline extends into the apparent road on this image. Registration is uncertain.":"",reviewSource(r)+" · "+r.id].filter(Boolean).join("\n"):"";
    lines.setAttribute("aria-pressed",String(overlay));
    render();
  }
  function select(r?:Row,focus=false){
    selected=r;
    if(r&&focus){
      const points=r.point?[r.point]:r.parts!.flat(2);
      const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
      const l=Math.min(...xs),b=Math.min(...ys),width=Math.max(...xs)-l,height=Math.max(...ys)-b;
      x=l+width/2;y=b+height/2;
      const school=r.bin==="2009865";
      if(school)y-=23;
      zoom=Math.min(20,Math.max(1,Math.min(w/(width+60),h/(height+(school?112:60)))/base()));
      overlay=true;
    }
    if(search.value&&!focus){search.value="";populate()}
    index.value=r?.id??"";
    update();
  }
  function pick(u:number,v:number){
    if(!bitmap||!overlay)return;
    const [a,b]=local(u,v);
    const inside=active.find(r=>r.point&&Math.hypot(a-r.point[0],b-r.point[1])*scale()<7)
      ??active.find(r=>paths.get(r)!.some(path=>ctx.isPointInPath(path,a,b,"evenodd")));
    select(inside);
  }
  function fit(){x=(west+east)/2;y=(south+north)/2;zoom=1;render()}
  function move(factor:number,u=w/2,v=h/2,dx=0,dy=0){
    const [a,b]=local(u,v);
    zoom=Math.max(1,Math.min(64,zoom*factor));
    x=a-(u+dx-w/2)/scale();y=b+(v+dy-h/2)/scale();
    render();
  }
  function resize(){
    w=canvas.clientWidth;h=canvas.clientHeight;
    const ratio=Math.min(2,devicePixelRatio);
    canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
    render();
  }
  async function load(next:number){
    year=next;
    request?.abort();bitmap?.close();bitmap=undefined;
    const current=request=new AbortController();
    const signal=AbortSignal.any([current.signal,AbortSignal.timeout(20000)]);
    const alert=get("alert"), message=alert.querySelector("span")!;
    canvas.dataset.state="loading";
    alert.hidden=false;message.textContent="Checking "+year+"…";retry.hidden=true;
    for(const b of get("years").querySelectorAll("button"))b.setAttribute("aria-pressed",String(Number(b.value)===year));
    update();
    try {
      const bytes=await checkedBytes(data.images[year],signal);
      const decoded=await createImageBitmap(new Blob([bytes]));
      if(signal.aborted){decoded.close();signal.throwIfAborted()}
      bitmap=decoded;
      render();
      alert.hidden=true;canvas.dataset.state="ready";
    } catch {
      if(current!==request)return;
      canvas.dataset.state="error";
      message.textContent=year+" reference unavailable or unverified.";
      retry.hidden=false;
    }
  }

  date.onchange=update;
  index.onchange=()=>select(records.find(r=>r.id===index.value),true);
  search.oninput=()=>{selected=undefined;populate();update()};
  get("station").onclick=()=>{
    search.value="";populate();select(records.find(r=>r.bin===bin),true);
  };
  if(data.bankPhoto&&slug==="union_square")bankPlate(data.bankPhoto,()=>get("station").click());
  lines.onclick=()=>{overlay=!overlay;update()};
  get("more").onclick=()=>move(1.6);
  get("less").onclick=()=>move(1/1.6);
  get("fit").onclick=fit;
  retry.onclick=()=>void load(year);
  for(const b of get("years").querySelectorAll("button"))b.onclick=()=>void load(+b.value);
  canvas.onkeydown=e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    switch(e.key){
      case "Home":fit();break;
      case "ArrowUp":move(1,w/2,h/2,0,48);break;
      case "ArrowDown":move(1,w/2,h/2,0,-48);break;
      case "ArrowLeft":move(1,w/2,h/2,48);break;
      case "ArrowRight":move(1,w/2,h/2,-48);break;
      case "+":case "=":move(1.6);break;
      case "-":move(1/1.6);break;
      default:return;
    }
    e.preventDefault();
  };
  canvas.addEventListener("wheel",e=>{
    if(e.ctrlKey||e.metaKey)return;
    e.preventDefault();
    move(e.deltaY>0?1/1.2:1.2,e.offsetX,e.offsetY);
  },{passive:false});
  const fingers=new Map<number,XY>();
  const pos=(e:PointerEvent):XY=>{
    const rect=canvas.getBoundingClientRect();
    return [e.clientX-rect.left,e.clientY-rect.top];
  };
  let tap:XY|undefined;
  function gesture(){
    const [a,b=a]=fingers.values();
    return {u:(a[0]+b[0])/2,v:(a[1]+b[1])/2,d:Math.hypot(a[0]-b[0],a[1]-b[1])};
  }
  canvas.onpointerdown=e=>{
    if(e.button!==0)return;
    canvas.setPointerCapture(e.pointerId);
    tap=fingers.size?undefined:pos(e);
    fingers.set(e.pointerId,pos(e));
  };
  canvas.onpointermove=e=>{
    if(!fingers.has(e.pointerId))return;
    const [u,v]=pos(e);
    if(tap&&Math.hypot(u-tap[0],v-tap[1])<5)return;
    tap=undefined;
    const prev=gesture();
    fingers.set(e.pointerId,[u,v]);
    const next=gesture();
    move(prev.d>1?next.d/prev.d:1,prev.u,prev.v,next.u-prev.u,next.v-prev.v);
  };
  canvas.onpointerup=e=>{
    if(fingers.delete(e.pointerId)&&tap)pick(...pos(e));
    tap=undefined;
  };
  canvas.onpointercancel=canvas.onlostpointercapture=e=>{
    if(fingers.delete(e.pointerId))tap=undefined;
  };
  populate();
  new ResizeObserver(resize).observe(canvas);
  resize();
  void load(year);
}

function bankPlate(photo:NonNullable<Area["bankPhoto"]>,center:()=>void){
  const box=document.createElement("details");
  box.id="m-plate";
  box.innerHTML=`<summary>Bank photograph · 1907 issue</summary>
    <p>Wurts Bros. · Union Square Savings Bank, Henry Bacon, architect. Published in <i>Architecture</i>, May 1907, plate XLI. Exposure date unknown.</p>
    <p role="status"></p><button hidden>Retry photo</button>
    <img hidden alt="Four columns at the front of the bank. Five tall openings along the side.">
    <p>Compare the facade with the corner. The photograph does not locate the rear wall. US public domain · Internet Archive scan.</p>`;
  get("station").after(box);
  const image=box.querySelector("img")!,message=box.querySelector('[role="status"]')!;
  const retry=box.querySelector("button")!;
  let job:AbortController|undefined;
  async function loadPhoto(){
    const current=job=new AbortController();
    const signal=AbortSignal.any([current.signal,AbortSignal.timeout(20000)]);
    retry.hidden=true;
    message.textContent="Checking photograph…";
    let url="";
    try {
      const bytes=await checkedBytes(photo,signal);
      url=URL.createObjectURL(new Blob([bytes],{type:"image/jpeg"}));
      image.src=url;
      await image.decode();
      signal.throwIfAborted();
      image.hidden=false;message.textContent="";
    } catch {
      if(current!==job)return;
      message.textContent="Photograph unavailable or unverified.";
      retry.hidden=false;
    } finally {
      if(url)URL.revokeObjectURL(url);
    }
  }
  retry.onclick=()=>void loadPhoto();
  box.ontoggle=()=>{
    if(box.open){
      center();
      if(image.hidden)void loadPhoto();
    } else {job?.abort();job=undefined}
  };
}

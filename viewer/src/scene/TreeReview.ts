import "./tree-review.css";
type Row={id:string,xy:number[],common:string,condition:string,observed?:string,dbh?:number,stump?:string,
  latin?:string,lon:number,lat:number,legacy?:string,profile?:string};
type Area={size:number[],sets:Record<string,Row[]>,photos:Record<string,[string,string][]>};
type Notes=Record<string,{title:string,history:string,source:string,conflicts:Record<string,string>}>;
type Group={x:number,y:number,members:Row[]};
const years=["1995","2005","2015"];
const editions=["1996","2006","2014","2016","2024"];
const sources=["kyad-zm4j","29bw-z7pj","uvpi-gqnh"];
const el=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T;
const select=(id:string)=>el<HTMLSelectElement>(id);
const canvas=(id:string)=>el<HTMLCanvasElement>(id);
const key=(r:Row)=>r.xy.join(",");
const label=(r:Row)=>r.common||"Species unrecorded";
const same=(r:Row)=>r.condition==="Stump"||r.condition==="Dead"||r.condition==="Planting Space";
function tone(g:Group){
  if(g.members.length>1)return "#ffcd66";
  if(same(g.members[0]))return "#ff8b86";
  if(g.members[0].condition==="Unknown")return "#d1bdff";
  return "#65f3ca";
}

async function tile([sha,body]:[string,string],c:CanvasRenderingContext2D,x:number,y:number){
  const bytes=Uint8Array.from(atob(body),a=>a.charCodeAt(0));
  const pin=await crypto.subtle.digest("SHA-256",bytes);
  if(Array.from(new Uint8Array(pin),b=>b.toString(16).padStart(2,"0")).join("")!==sha)
    throw Error("Checksum");
  const bmp=await createImageBitmap(new Blob([bytes]),{colorSpaceConversion:"none"});
  try{
    if(bmp.width!==256||bmp.height!==256)throw Error("Wrong size");
    c.drawImage(bmp,x,y);
  }finally{bmp.close()}
}

export function start(data:{areas:Record<string,Area>},notes:Notes){
  const paired=new URL(location.href).searchParams.has("paired");
  const [initial,series,tree]=location.hash.slice(1).split("/");
  document.body.innerHTML=`
  <header><strong>ChronoNYC <b>4D</b></strong><span>Street tree records</span>
  <select id="place" aria-label="Study area"></select><a id="back" ${paired?"":"hidden"}>← Scene</a></header>
  <main><section>
   <nav aria-label="Census period"><span>Census</span>${years.map(y=>'<button data-year="'+y+'">'+y+'–'+String(+y+1).slice(2)+'</button>').join("")}</nav>
   <div id="field"><div id="map">
    <canvas id="photo" aria-label="Aerial survey context"></canvas>
    <canvas id="pins" aria-label="Tree census locations. Choose a record from the list for keyboard navigation."></canvas>
   </div><div id="warning" role="status"></div></div>
   <div class="controls">
    <label>Aerial <select id="epoch">${editions.map(y=>'<option>'+y+'</option>').join("")}</select></label>
    <button id="fit">Fit</button><button id="near">Close-up</button>
    <button id="layer" aria-pressed="true">Points</button>
    <span id="scale"></span>
   </div>
   <div id="legend"><span>Record</span><span>Shared position</span><span>Dead, stump or space</span><span>Unknown</span></div>
  </section>
  <aside>
    <small id="kicker"></small><h1 id="title"></h1>
    <div id="summary"></div>
    <div class="filters"><input id="search" aria-label="Search species or ID" type="search" placeholder="Species or ID">
    <select id="kind" aria-label="Filter records"><option value="">All records</option><option value="shared">Shared position</option>
    <option value="warning">Later planting</option><option value="pilot">Pilot sample</option><option value="other">Dead, stump or space</option>
    <option value="unknown">Unknown condition</option></select></div>
    <div class="pager"><button id="prev" aria-label="Previous record">←</button><select id="record" aria-label="Census record"></select><button id="next" aria-label="Next record">→</button></div>
    <div id="count" role="status"></div>
    <article id="card">
      <h2 id="name"></h2><em id="latin"></em>
      <div id="identity"></div><div id="details"></div>
      <div id="shared" class="callout"></div>
      <button id="cycle">Next at this position</button>
      <p id="legacy"></p><p id="conflict" class="callout"></p>
    </article>
    <p id="caution"></p>
    <details id="place-history"><summary>What changed here</summary><p id="history"></p><p id="ref"></p></details>
    <details><summary>Sources and limits</summary>
      <p id="source"></p><p>NYC OTI aerial tiles · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · joined, cropped and scaled. Layer years are approximate. No aerial establishes a species, exact tree position or survival.</p>
      <p>Private R1 · Unregistered. An observation describes its survey only. Exact planting dates and continuity need independent records.</p>
    </details>
  </aside></main>`;
  const place=select("place"),epoch=select("epoch"),list=select("record"),kind=select("kind");
  const search=el<HTMLInputElement>("search"),photo=canvas("photo"),pins=canvas("pins");
  const ground=photo.getContext("2d")!,marks=pins.getContext("2d")!;
  for(const k of Object.keys(data.areas))place.add(new Option(notes[k].title,k));
  place.value=Object.hasOwn(data.areas,initial)?initial:"astoria_33_31";
  let year=years.includes(series)?series:"2015";
  let groups=new Map<string,Group>(),selected:Row|undefined,shown:Row[]=[],close=false,visible=true,revision=0;
  let image:HTMLCanvasElement|undefined,offset=[0,0];
  const area=()=>data.areas[place.value];
  const rows=()=>area().sets[year];
  const note=()=>notes[place.value];
  const group=(r:Row)=>groups.get(key(r))!;
  const conflict=(r:Row)=>year==="2015"?note().conflicts[r.id]:"";
  function redraw(){
    if(!image)return;
    const near=selected&&close;
    const w=near?512:image.width,h=near?512:image.height;
    offset=near?selected!.xy.map(a=>Math.floor(a)-256):[0,0];
    const [x,y]=offset;
    photo.width=pins.width=w;photo.height=pins.height=h;
    el("map").style.setProperty("--aspect",String(w/h));
    ground.fillStyle="#13272b";ground.fillRect(0,0,w,h);
    ground.drawImage(image,-x,-y);
    marks.clearRect(0,0,w,h);
    const r=near?4:7;
    if(visible){
      // Paint the entire selected marker last, not just its focus ring.
      const active=selected?group(selected):undefined;
      const draw=(g:Group)=>{
        if(g.x<x-r||g.x>x+w+r||g.y<y-r||g.y>y+h+r)return;
        marks.fillStyle=tone(g);marks.strokeStyle="#08202a";marks.lineWidth=near?1.6:3;
        marks.beginPath();marks.arc(g.x-x,g.y-y,r,0,Math.PI*2);marks.fill();marks.stroke();
      }
      for(const g of groups.values())if(g!==active)draw(g);
      if(selected&&active){
        draw(active);
        const [u,v]=selected.xy;
        for(const [color,width] of [["#071d28",near?6:13],["#ffffff",near?3:7]] as const){
          marks.strokeStyle=color;marks.lineWidth=width;
          marks.beginPath();marks.arc(u-x,v-y,near?13:34,0,Math.PI*2);marks.stroke();
        }
      }
    }
    el("scale").textContent=w+" × "+h+" px";
    el("near").setAttribute("aria-pressed",String(Boolean(near)));
    el("fit").setAttribute("aria-pressed",String(!near));
    el("layer").setAttribute("aria-pressed",String(visible));
    photo.dataset.ready=[place.value,year,epoch.value].join("/");
    pins.dataset.origin=offset.join(",");
    pins.dataset.selected=selected?.id??"";
  }

  async function load(){
    const ticket=++revision;
    const a=area(),refs=a.photos[epoch.value];
    image=undefined;delete photo.dataset.ready;
    ground.clearRect(0,0,photo.width,photo.height);
    marks.clearRect(0,0,pins.width,pins.height);
    el("warning").textContent="Checking aerial tiles…";
    const c=document.createElement("canvas");
    [c.width,c.height]=a.size;
    const context=c.getContext("2d")!,n=c.width/256;
    try{
      for(let j=0;j<c.height/256;j++){
        if(ticket!==revision)return;
        await Promise.all(Array.from({length:n},(_,i)=>tile(refs[j*n+i],context,i*256,j*256)));
      }
      if(ticket!==revision)return;
      image=c;
      el("warning").textContent="";
      redraw();
    }catch{
      if(ticket===revision)el("warning").textContent="Source unavailable. Reopen a verified copy.";
    }
  }

  function display(row?:Row){
    selected=row;
    const index=row?shown.indexOf(row):-1;
    list.selectedIndex=index;
    el("count").textContent=row?(index+1)+" of "+shown.length+" matching · map shows all":"No match · clear filters or pick a point";
    el("card").hidden=!row;
    for(const id of ["prev","next","near"])el<HTMLButtonElement>(id).disabled=!row;
    if(row){
      el("name").textContent=label(row);
      el("latin").textContent=row.latin??"";
      el("identity").textContent="#"+row.id+" · "+row.condition+" · "+(row.observed??year+"–"+(+year+1));
      el("details").textContent=(row.stump?"Stump diameter "+row.stump+" in · ":row.dbh!=null&&row.dbh>0?"Trunk diameter "+row.dbh+" in · ":"")+row.lat.toFixed(6)+", "+row.lon.toFixed(6);
      const n=group(row).members.length;
      el("shared").textContent=n>1?n+" rows at these coordinates. Individual trunk positions are unresolved.":"";
      el("cycle").hidden=n<2;
      el("legacy").textContent=row.legacy?"Pilot sample · "+(row.profile?"Render profile “"+row.profile+"” controls color and timing only.":"Excluded from living canopy. Earlier profile “"+row.legacy+"”."):"";
      el("conflict").textContent=conflict(row)||"";
    }
    redraw();
  }

  function filter(preferred?:Row){
    const term=search.value.trim().toLowerCase();
    shown=rows().filter(r=>(!term||[r.id,r.common,r.latin].join(" ").toLowerCase().includes(term))&&
      (!kind.value||({shared:group(r).members.length>1,warning:!!conflict(r),pilot:!!r.legacy,other:same(r),unknown:r.condition==="Unknown"} as Record<string,boolean>)[kind.value]));
    list.replaceChildren(...shown.map(r=>new Option("#"+r.id+" · "+label(r),r.id)));
    display(preferred&&shown.includes(preferred)?preferred:shown[0]);
  }
  function choose(row:Row){
    if(!shown.includes(row)){search.value=kind.value="";filter(row)}
    else display(row);
  }
  function survey(y:string,preferred?:string){
    year=y;groups=new Map();
    search.value=kind.value="";
    for(const row of rows()){
      if(!groups.has(key(row)))groups.set(key(row),{x:row.xy[0],y:row.xy[1],members:[]});
      group(row).members.push(row);
    }
    for(const b of document.querySelectorAll<HTMLElement>("[data-year]"))b.setAttribute("aria-pressed",String(b.dataset.year===year));
    const info=note();
    el("kicker").textContent="NYC Parks · "+year+" census";
    el("title").textContent=info.title;
    el("summary").textContent=rows().length.toLocaleString("en-US")+" rows · "+groups.size.toLocaleString("en-US")+" positions";
    el("history").textContent=info.history;el("ref").textContent=info.source;
    el("source").textContent="NYC Parks · https://data.cityofnewyork.us/d/"+sources[years.indexOf(y)]+" · Survey status labels differ across editions.";
    el("caution").textContent=year==="2015"?"Collection dates describe observations. Later survival and exact planting remain open.":"Address-based survey. One point may stand for many trees. Street positions are approximate.";
    el<HTMLAnchorElement>("back").href="./index.html#"+place.value;
    epoch.value=year==="2015"?"2016":String(+year+1);
    void load();
    const favorites:Record<string,string>={charlotte_st:"194624",eastern_pkwy:"189700"};
    const pick=rows().find(r=>r.id===(preferred||(year==="2015"?favorites[place.value]:null)))||
      (year==="2015"?rows().find(r=>conflict(r)):rows().reduce((a,b)=>group(a).members.length>=group(b).members.length?a:b));
    filter(pick);
  }
  function step(n:number){
    if(selected)display(shown[(shown.indexOf(selected)+shown.length+n)%shown.length]);
  }
  el("prev").onclick=()=>step(-1);el("next").onclick=()=>step(1);
  el("cycle").onclick=()=>{
    if(!selected)return;
    const a=group(selected).members;
    choose(a[(a.indexOf(selected)+1)%a.length]);
  };
  list.onchange=()=>display(shown[list.selectedIndex]);
  search.oninput=kind.onchange=()=>filter();
  place.onchange=()=>{close=false;survey(year)};
  epoch.onchange=()=>void load();
  el("near").onclick=()=>{close=true;redraw()};
  el("fit").onclick=()=>{close=false;redraw()};
  el("layer").onclick=()=>{visible=!visible;redraw()};
  document.querySelectorAll<HTMLButtonElement>("[data-year]").forEach(b=>b.onclick=()=>survey(b.dataset.year!));
  pins.onclick=e=>{
    if(!visible||!image)return;
    const box=pins.getBoundingClientRect(),s=pins.width/box.width;
    const x=(e.clientX-box.left)*s+offset[0],y=(e.clientY-box.top)*pins.height/box.height+offset[1];
    let best=14*s,match:Group|undefined;
    for(const g of groups.values()){
      const dist=Math.hypot(x-g.x,y-g.y);
      if(dist<best){match=g;best=dist}
    }
    if(match)choose(match.members[0]);
  };
  window.addEventListener("hashchange",()=>location.reload());
  survey(year,tree);
}

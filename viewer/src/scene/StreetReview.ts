import {photograph,type Source} from "./ReviewAssets";
import {streetCamera,frame,type Row,type Street,type Plate} from "./StreetCamera";
import "./street-review.css";

export function mountStreet(area:string,rows:Row[],data:Street,images:Record<number,Source>,box:number[]){
  if(data.public!==false||data.accepted!==false||!data.cases.every(s=>
    rows.some(r=>r.bin===s.bin&&r.id===s.uid)&&s.dates.includes("2026-12-26")))throw Error("Invalid street inventory");
  const d=document.createElement("dialog");
  d.id="street";d.setAttribute("aria-labelledby","s-title");
  d.innerHTML=`
    <div class="s-head"><h2 id="s-title">Street studies</h2><select id="s-area" aria-label="Study area"></select>
      <button id="s-close">Close</button></div>
    <div class="s-control">
      <select id="s-subject" aria-label="Building"></select>
      <select id="s-view" aria-label="Camera"></select>
      <select id="s-date" aria-label="Model date"></select>
    </div>
    <div class="s-grid">
      <div>
        <div class="s-bar"><span id="s-bin"></span><span id="s-state" role="status"></span></div>
        <div class="s-frame"><canvas id="street-model" width="960" height="640" aria-label="Uncalibrated perspective model"></canvas>
          <div id="s-error" hidden role="alert">Model unavailable. <button id="s-retry">Retry</button></div></div>
        <div class="s-options">
          <label><input type="checkbox" id="s-solo"> Isolate</label>
          <label><input type="checkbox" id="s-mask"> Silhouette</label>
          <span>55° horizontal · 1.65 m eye</span></div>
        <label id="s-choice" hidden><input type="checkbox" id="s-revision"><span id="s-change"></span></label>
        <p id="s-camera"></p>
      </div>
      <div>
        <div class="s-bar"><span id="s-source-title"></span><span id="s-source-type"></span></div>
        <div class="s-reference"><canvas id="s-ref" width="768" height="768" aria-label="Independent reference"></canvas>
          <div id="s-ref-error" hidden role="alert">Image unavailable. <button id="s-recover">Retry</button></div></div>
        <div class="s-actions"><select id="s-plate" aria-label="Reference"></select>
          <button id="s-whole">Full page</button></div>
        <p id="s-detail"></p>
      </div>
    </div>
    <div class="s-note"><strong id="s-name"></strong><p id="s-note"></p><div id="s-source"></div></div>
    <details id="s-data"><summary>Height and story records</summary><div id="s-filings"></div>
    <p>Positive values only. Filings may describe different portions or work. Rows can repeat a job. Dates of construction and surveyed roof heights cannot be established from these ranges.</p></details>
    <div id="s-credit"></div>`;
  document.querySelector(".review")!.append(d);
  const el=<E extends HTMLElement=HTMLElement>(name:string)=>d.querySelector<E>("#s-"+name)!;
  const select=(id:string)=>el<HTMLSelectElement>(id);
  const site=select("area"),building=select("subject"),date=select("date"),view=select("view"),plate=select("plate");
  const mask=el<HTMLInputElement>("mask"),solo=el<HTMLInputElement>("solo");
  const revision=el<HTMLInputElement>("revision");
  const canvas=d.querySelector<HTMLCanvasElement>("#street-model")!;
  const ref=el<HTMLCanvasElement>("ref");
  for(const link of document.querySelectorAll<HTMLAnchorElement>(".review nav a")){
    const url=new URL(link.href);
    for(const key of ["pair","ground"])url.searchParams.delete(key);
    url.searchParams.set("street","1");
    site.add(new Option(link.textContent!,url.href,false,link.textContent===area));
  }
  site.onchange=()=>location.assign(site.value);
  for(const s of data.cases)building.add(new Option(s.label,s.bin));
  let render:ReturnType<typeof streetCamera>|undefined;
  let request:AbortController|undefined,loading:AbortController|undefined,full=false;
  const active=()=>data.cases[building.selectedIndex];
  const selectedPlate=()=>active().plates.find(x=>x.path===plate.value);
  function updateContext(){
    const s=active();
    el("bin").textContent="BIN "+s.bin;
    el("name").textContent=s.label;
    el("source").textContent=s.source;
    el("note").textContent=s.note;
    const row=rows.find(r=>r.id===s.uid)!;
    const body=el("filings");
    body.textContent="Inventory height "+row.height+" m";
    for(const [name,code] of [["DOB legacy","ic3t-wcy2"],["DOB NOW","w9ak-ipjd"],["HPD","kj4p-ruqc"]]){
      const values=s.filings[code];
      const p=document.createElement("p");
      p.textContent=name+" · "+values.rows+" rows"+(values.stories.values.length?
        " · Stories "+values.stories.values.join(", "):"")+(values.feet.values.length?" · Feet "+values.feet.values.join(", "):"");
      body.append(p);
    }
  }
  async function draw(){
    const s=active(),p=frame(s,view.value);
    request?.abort();
    const job=request=new AbortController();
    d.dataset.state="loading";
    delete canvas.dataset.pose;
    canvas.style.visibility="hidden";
    el("state").textContent="Preparing model…";
    el("error").hidden=true;
    const allowed=s.split?date.value==="2026-12-26":!!s.variant&&date.value>="1905";
    el("choice").hidden=!allowed;
    el("change").textContent=s.split?"Test split roof at 41 · modern only":"Test raised side groups · 1905 comparison";
    if(!allowed)revision.checked=false;
    solo.disabled=!!s.split&&revision.checked;
    if(solo.disabled)solo.checked=false;
    const warning=revision.checked?(s.split?.note??"Sculpture heights are estimates. Roof orientation unchanged."):
      s.split&&!allowed?"Try the 2026 date for a modern roof study at 41.":"";
    el("camera").textContent=warning+" "+p.note+" Flat grade and studio light. Ground grid every 5 m.";
    try{
      render??=streetCamera(canvas,rows);
      await render.prepare(s,date.value,AbortSignal.any([job.signal,AbortSignal.timeout(20000)]),revision.checked);
      if(job.signal.aborted)return;
      const visible=render.render(s,date.value,view.value,mask.checked,solo.checked);
      el("state").textContent=visible?(mask.checked?"White · target mask":s.bin==="3347227"?"Ochre and teal · subject":"Ochre · subject in model"):"Withheld for this date";
      canvas.style.visibility="visible";
      d.dataset.state="ready";
    }catch{
      if(job.signal.aborted)return;
      el("state").textContent="Unavailable";
      d.dataset.state="error";
      el("error").hidden=false;
    }
  }
  function showImage(im:HTMLImageElement,p:Plate|undefined,y:number){
    const c=ref.getContext("2d")!;
    if(p){
      const rotated=p.rotate===90;
      const w=rotated?im.height:im.width,h=rotated?im.width:im.height;
      const [x0,y0,x1,y1]=full?[0,0,w,h]:p.box;
      const factor=Math.min(1,1800/Math.max(x1-x0,y1-y0));
      ref.width=Math.round((x1-x0)*factor);ref.height=Math.round((y1-y0)*factor);
      c.scale(factor,factor);c.translate(-x0,-y0);
      if(rotated){c.translate(w,0);c.rotate(Math.PI/2)}
      c.drawImage(im,0,0);
      el("detail").textContent=p.note;
      el("credit").textContent=p.credit+" · Source date independent of model. No photographic pose solved.";
      ref.setAttribute("aria-label",p.title);
    }else{
      ref.width=ref.height=768;
      const [x0,y0,x1,y1]=box;
      const [x,y2]=active().pose.target;
      const u=(x-x0)/(x1-x0)*im.width,v=(y1-y2)/(y1-y0)*im.height;
      const w=145*im.width/(x1-x0),h=145*im.height/(y1-y0);
      c.drawImage(im,u-w/2,v-h/2,w,h,0,0,768,768);
      c.beginPath();c.arc(384,384,20,0,Math.PI*2);
      c.strokeStyle="#182631";c.lineWidth=9;c.stroke();c.strokeStyle="#94ffe9";c.lineWidth=5;c.stroke();
      el("detail").textContent="145 m across · Grid north up. The ring locates the study site. No verified street photograph for this comparison.";
      el("credit").textContent="NYC OTI · CC BY 4.0 · Cropped and projected. Image and model dates are independent.";
      ref.setAttribute("aria-label",y+" aerial mosaic");
    }
  }
  async function reference(){
    loading?.abort();
    const job=loading=new AbortController(),p=selectedPlate(),y=Number(plate.value);
    el("whole").hidden=!p;
    el("whole").textContent=full?"Detail":"Full page";
    el("ref-error").hidden=true;
    el("detail").textContent=el("credit").textContent="";
    ref.style.visibility="hidden";ref.width=ref.width;
    el("source-title").textContent=p?p.title:y+" aerial";
    el("source-type").textContent=p?"Print":"Locator";
    d.dataset.image="loading";
    try{
      const t=await photograph(p??images[y],AbortSignal.any([job.signal,AbortSignal.timeout(20000)]),1);
      t.dispose();
      if(job.signal.aborted)return;
      showImage(t.image as HTMLImageElement,p,y);
      ref.style.visibility="visible";d.dataset.image="ready";
    }catch{
      if(job.signal.aborted)return;
      el("ref-error").hidden=false;d.dataset.image="error";
    }
  }
  function setup(){
    const s=active();
    updateContext();
    date.replaceChildren(...s.dates.map(v=>new Option(v,v)));
    date.value=s.witness?.year??"2026-12-26";
    const opts=[["eye","Level view"],["study","Look up"],["recipe","Original test · level"],["recipeTilt","Original test · tilted"]];
    if(s.witness)opts.unshift(["archive","Archive comparison"]);
    if(s.witness?.reverse)opts.push(["reverse","North comparison"]);
    view.replaceChildren(...opts.map(([id,name])=>new Option(name,id)));
    if(!s.witness)view.value="study";
    plate.replaceChildren(...s.plates.map(p=>new Option(p.title,p.path)),...[1924,1951,1996,2024].map(y=>new Option(y+" aerial",String(y))));
    if(!s.plates.length)plate.value="2024";
    mask.checked=solo.checked=revision.checked=full=false;
    void draw();void reference();
  }
  for(const control of [date,view,mask,solo,revision])control.onchange=()=>void draw();
  plate.onchange=()=>{
    if(active().witness?.reverse&&selectedPlate()&&["archive","reverse"].includes(view.value)){
      view.value=plate.selectedIndex===0?"archive":"reverse";
      void draw();
    }
    full=false;void reference();
  };
  building.onchange=setup;
  el("whole").onclick=()=>{full=!full;void reference()};
  el("retry").onclick=()=>void draw();
  el("recover").onclick=()=>void reference();
  el("close").onclick=()=>d.close();
  d.onclose=()=>{request?.abort();loading?.abort()};
  canvas.addEventListener("webglcontextlost",event=>{
    event.preventDefault();request?.abort();canvas.style.visibility="hidden";delete canvas.dataset.pose;
    d.dataset.state="lost";el("state").textContent="Graphics paused";
  });
  canvas.addEventListener("webglcontextrestored",()=>queueMicrotask(()=>{if(d.open)void draw()}));
  function open(){
    d.showModal();d.scrollTop=0;
    if(!view.length){building.value=(data.cases.find(x=>x.plates.length)??data.cases[0]).bin;setup()}
    else{void draw();void reference()}
  }
  document.getElementById("open-street")!.onclick=open;
  return open;
}

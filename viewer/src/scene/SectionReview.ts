import {landmarkGeometry, photograph} from "./ReviewAssets";
import {plans,profile,aerial,extent,type Series,type Site} from "./SectionDrawing";
import "./section-review.css";

export function mountSections(name:string,site:Site,series:Series){
  if(series.public!==false||series.accepted!==false||!series.cases.length)throw Error("Section inventory");
  const d=document.createElement("dialog");
  d.id="sections";d.setAttribute("aria-labelledby","m-title");
  d.innerHTML=`
    <div class="m-head"><h2 id="m-title">Site sections</h2>
      <select id="m-area" aria-label="Area"></select><button id="m-close">Close</button></div>
    <div class="m-top"><select id="m-case" aria-label="Study record"></select>
      <div id="m-identity"></div></div>
    <div class="m-grid">
      <article><h3>01　Historical reference</h3>
        <select id="m-epoch" aria-label="Source date"></select>
        <canvas id="m-photo" width="800" height="800" aria-label="Historical image"></canvas>
        <div class="m-ctrl"><label><input type="checkbox" id="m-outline"> Modern edge</label>
          <label><input type="checkbox" id="m-edge"> Test gap</label>
          <button id="m-full">Full page</button></div>
        <p id="m-observation"></p></article>
      <article><h3>02　Modern plan</h3>
        <select id="m-base" aria-label="Plan comparison"></select>
        <canvas id="m-plan" width="800" height="800" aria-label="Modern study plan. Select a highlighted footprint or use the study record list."></canvas>
        <div class="m-ctrl"><label><input type="checkbox" id="m-cloud" checked> Survey dots</label><span id="m-scale"></span></div>
        <p id="m-legend"></p></article>
      <article><h3>03　Measured profile</h3>
        <select id="m-flight" aria-label="Independent flight"><option value="9306">2017 · NYC Topobathy</option>
          <option value="4920">2013–14 · USGS Post Sandy</option></select>
        <canvas id="m-profile" width="800" height="800" aria-label="Projected model and sampled first returns"></canvas>
        <div class="m-ctrl"><select id="m-axis" aria-label="Projection axis"></select></div>
        <label hidden><input id="m-pitch" type="checkbox"> Test modern gable</label>
        <p id="m-values"></p></article>
    </div>
    <div id="m-message" role="status"></div>
    <div id="m-fail" hidden role="alert">Comparison unavailable. Unverified panels hidden. <button id="m-retry">Retry</button></div>
    <details id="m-info"><summary>How to read the survey and sources</summary>
    <p>Model and flights are modern. Changing the reference cannot date a wall. The plan is grid north up. Aerials use the same frame. Printed plates retain their own orientation. Red shading marks known image damage. A gap cannot establish vacancy.</p>
    <p>A dashed orange line marks inventory height. Brown shows a projected model or footprint extrusion. Cyan dots in the profile show the highest first return per 25 cm cell, clipped to the footprint. They can include trees, terraces and roof equipment. The projected inventory span includes the entire footprint, including setbacks. All depths collapse onto a single plane. It cannot establish wall thickness or locate doors.</p>
    <p>Inset statistics use classes 1 and 6 at least 1.5 m inside the outline, before thinning. Ground is the median exterior class 2 elevation within 8 m. Shared survey datums and unresolved registration limit precision.</p>
    <p id="m-credit"></p><p>NOAA Digital Coast 9306 and 4920 · NYC Open Data · Private review only.</p></details>`;
  document.querySelector(".review")!.append(d);
  const get=<E extends HTMLElement=HTMLElement>(id:string)=>d.querySelector<E>("#m-"+id)!;
  const sel=(id:string)=>get<HTMLSelectElement>(id);
  const input=(id:string)=>get<HTMLInputElement>(id);
  const canvas=(id:string)=>get<HTMLCanvasElement>(id);
  const area=sel("area"),pick=sel("case"),date=sel("epoch"),base=sel("base"),flight=sel("flight"),axis=sel("axis");
  const pitch=input("pitch");
  const dots=input("cloud"),edge=input("edge"),trace=input("outline");
  const plan=canvas("plan").getContext("2d")!,photo=canvas("photo").getContext("2d")!,side=canvas("profile").getContext("2d")!;
  const bronx=site.slug==="charlotte_st",queens=site.slug==="astoria_33_31",manhattan=site.slug==="union_square";
  const hasBook=!!series.plates.length;
  for(const a of document.querySelectorAll<HTMLAnchorElement>(".review nav a")){
    const u=new URL(a.href);
    for(const k of ["ground","pair","street"])u.searchParams.delete(k);
    u.searchParams.set("section","1");
    area.add(new Option(a.textContent!,u.href,false,a.textContent===name));
  }
  area.onchange=()=>location.assign(area.value);
  series.cases.forEach(t=>pick.add(new Option(t.label,t.bin)));
  if(hasBook)date.add(new Option("1912 · Bromley atlas","1912"));
  for(const v of [1924,1951,1996,2024])date.add(new Option(v+" · Aerial mosaic",String(v)));
  const target=()=>series.cases[pick.selectedIndex];
  const cloud=new Map<string,Float32Array>();
  const images=new Map<string,HTMLImageElement>();
  let job:AbortController|undefined,full=false;
  let hits:ReturnType<typeof plans>=[];
  const set=(id:string,text:string)=>get(id).textContent=text;
  function sourceControls(){
    const book=date.value==="1912";
    trace.parentElement!.hidden=edge.parentElement!.hidden=book;
    get("full").hidden=!book;
    set("full",full?"Detail":"Full page");
  }
  async function draw(){
    const t=target(),bn=t.bin,row=site.records.find(r=>r.id===t.uid),arch=bn==="3347227";
    const epoch=Number(date.value),plate=series.plates.find(p=>p.bins.includes(bn));
    const sample=t.flights?.[flight.value];
    job?.abort();
    const task=job=new AbortController(),signal=AbortSignal.any([task.signal,AbortSignal.timeout(25000)]);
    sourceControls();hits=[];
    d.dataset.state="loading";get("fail").hidden=true;
    for(const c of [plan,side,photo])c.clearRect(0,0,800,800);
    for(const id of ["legend","values","credit","observation","scale"])set(id,"");
    set("message","Checking local sources…");
    set("identity","BIN "+bn+"  ·  Lot "+(t.bbl??row?.bbl??"unresolved"));
    try{
      const frame=extent(t,row);
      const source=epoch===1912?plate!:site.images[epoch];
      if(!images.has(source.sha256)){
        const img=await photograph(source,signal,1);
        img.dispose();signal.throwIfAborted();
        images.set(source.sha256,img.image as HTMLImageElement);
      }
      let mesh:Float32Array|undefined;
      if(row?.mesh){
        const asset=arch?row.studies?.find(s=>s.year===1901):row.bin==="3029665"?row.studies?.find(s=>s.year===1941):
          {path:row.mesh,sha256:row.mesh_sha256!};
        if(!asset)throw Error("No study");
        if(!cloud.has(asset.sha256)){
          const geo=await landmarkGeometry(asset,signal);
          const a=new Float32Array(geo.getAttribute("position").array);
          geo.dispose();signal.throwIfAborted();cloud.set(asset.sha256,a);
        }
        mesh=cloud.get(asset.sha256);
      }
      signal.throwIfAborted();
      const guide=series.returns.find(e=>e.bin===bn&&e.name===axis.value);
      let direction:[number,number]=axis.value==="north"?[0,1]:[1,0];
      if(guide){
        const [[x,y],[u,v]]=guide.line;
        const len=Math.hypot(u-x,v-y);
        direction=[(u-x)/len,(v-y)/len];
      }
      if(t.pitch){
        const [x,y]=t.pitch.axis;
        if(axis.value==="gable")direction=[x,y];
        if(axis.value==="ridge")direction=[-y,x];
        if(pitch.checked)mesh=new Float32Array(t.pitch.xyz);
      }
      aerial(photo,site,frame,images.get(source.sha256)!,t,epoch,trace.checked,edge.checked,full);
      hits=plans(plan,frame,site,series,t,flight.value,base.value,dots.checked);
      profile(side,t,row,flight.value,direction,mesh);
      set("scale",Math.round(frame.w)+" m across");
      const note=t.references?.find(e=>e.year===epoch)?.label;
      set("observation",epoch===1912?plate!.note+" No spatial fit.":
          (edge.checked?"Simulated image loss. ":"")+(note??"Grid north up. Compare location only. Modern outlines may be displaced."));
      set("credit",epoch===1912?plate!.credit:"NYC OTI · CC BY 4.0 · Cropped and reprojected aerial, "+epoch+".");
      set("legend",arch?"Green test bases may hide cyan ground returns. Orange marks the inventory. The 1901 profile stays fixed.":
        (queens||manhattan?"Green marks street edges. Pink marks touching footprints. Select another outline to compare.":
        bronx?"Dashed outlines show current lots. Selectable sites include missing models.":"Selected in orange. Dots show first returns."));
      set("values",sample?sample.nInside.toLocaleString("en-US")+" inset samples · middle 80% from "+
          sample.percentiles[0].toFixed(2)+" to "+sample.percentiles[2].toFixed(2)+" m. Local grade "+sample.grade.toFixed(2)+" m NAVD88.":
          "Outside the survey sample. No height assigned from a neighboring lot.");
      const issue=t.uncertainty??(arch?"The passage is open but can disappear in side view. The 1901 study reaches 29.6 m. Both mesh bases overlap measured ground. The end controls are unverified.":
          manhattan?"Two roofs share one lot. HPD associates four and sixteen stories with BIN 1078690. This cannot assign either roof. High points near the join may be from next door.":
          queens?"33 Street · 190748 and 24511. 31 Avenue · 9130 and 9131. Contact does not prove a party wall. No doors assigned.":
          "The 29.3 m study drum rises above returns at its position. The surveys cannot date earlier roofs.");
      const extra:Record<string,string>={
        "4430932":"The sloping returns are inconclusive. Keep the roof shape open.",
        "4008581":"The 0.19 m gap to 4430931 in the outline data is too small to verify here.",
        "4430931":"A different building on the NW lot. The 0.19 m gap to 4008581 is unresolved.",
        "4008898":"Look along 33 St for lower returns near 4008928. A lower rear roof is possible."
      };
      const trial=t.pitch&&pitch.checked?" Modern test only. Ridge "+t.pitch.ridge.toFixed(2)+" m, fitted to 2017. Compare with the earlier flight.":"";
      set("message",t.label+"   ·   "+issue+" "+(extra[t.bin]??"")+trial);
      d.dataset.state="ready";
    }catch{
      if(task.signal.aborted)return;
      for(const c of [plan,side,photo])c.clearRect(0,0,800,800);
      hits=[];set("message","");get("fail").hidden=false;d.dataset.state="error";
    }
  }
  function refresh(){
    const t=target(),arch=t.bin==="3347227";
    full=false;
    base.replaceChildren(...(arch?[new Option("1901 study · base at 0.10 m","study"),
      new Option("Original · base at 0.10 m","released"),new Option("Inventory ends · control","ends")]:
      [new Option(queens?"33 St × 31 Ave":manhattan?"31 Union Square West":bronx?"Block "+(t.bbl??"").slice(1,6):"Grand Army Plaza","site")]));
    base.disabled=!arch;
    if(!t.flights&&!flight.querySelector('[value="absent"]')){
      flight.add(new Option("No flight sample","absent"));flight.value="absent";
    }
    if(t.flights&&flight.value==="absent"){flight.remove(2);flight.value="9306"}
    pitch.parentElement!.hidden=!t.pitch;
    pitch.checked=false;
    dots.disabled=flight.disabled=!t.flights;
    axis.replaceChildren(...series.returns.filter(e=>e.bin===t.bin).map(e=>new Option(e.name+" · along edge",e.name)),
      new Option("West to east","east"),new Option("South to north","north"));
    if(t.pitch){
      axis.add(new Option("Across short side","gable"));
      axis.add(new Option("Along long side","ridge"));
    }
    axis.disabled=!site.records.some(r=>r.id===t.uid);
    void draw();
  }
  pick.onchange=refresh;
  date.onchange=()=>{full=false;void draw()};
  for(const child of [dots,flight,axis,trace,edge,base,pitch])child.onchange=()=>void draw();
  get("full").onclick=()=>{full=!full;void draw()};
  get("retry").onclick=()=>void draw();
  canvas("plan").onclick=e=>{
    const rect=canvas("plan").getBoundingClientRect();
    const hit=hits.find(m=>plan.isPointInPath(m.path,(e.clientX-rect.x)*800/rect.width,(e.clientY-rect.y)*800/rect.height,"evenodd"));
    if(hit&&hit.id!==pick.value){pick.value=hit.id;refresh()}
  };
  get("close").onclick=()=>d.close();
  d.onclose=()=>job?.abort();
  function open(){d.showModal();d.scrollTop=0;refresh()}
  document.getElementById("open-sections")!.onclick=open;
  return open;
}

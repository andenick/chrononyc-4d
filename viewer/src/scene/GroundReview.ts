import { photograph, type Source } from "./ReviewAssets";
import "./ground-review.css";

type XY=[number,number];
type Reading={state:"observed"|"masked"|"missing";delta:XY|null};
type Mark={id:string;label:string;feature:string;ref:XY;reason:string;uncertainty_m:number;
  observations:Record<number,Reading>};
export type Ground={width:number;height:number;accepted:false;fitted:false;marks:Mark[]};
const years=[1924,1951,1996];
const teal="#74f6db",amber="#ffbe62";

export function usableGround(g:Ground){
  return g?.accepted===false && g.fitted===false && g.width>0 && g.height>0 &&
    Array.isArray(g.marks)&&g.marks.length>0 && new Set(g.marks.map(m=>m.id)).size===g.marks.length &&
    g.marks.every(m=>typeof m.label==="string" && m.uncertainty_m>0 &&
      m.ref?.length===2 && m.ref.every((v,i)=>v>=0&&v<(i?g.height:g.width)) &&
      years.every(y=>{
        const o=m.observations?.[y];
        return o?.state==="observed"?o.delta?.length===2&&o.delta.every(Number.isFinite):
          (o?.state==="masked"||o?.state==="missing")&&o.delta===null;
      }));
}

export function mountGround(g:Ground,area:string,box:number[],sources:Record<number,Source>,
    focus:(y:number,xy:XY,span:number,label:string)=>void){
  const dialog=document.createElement("dialog");
  dialog.id="ground";
  dialog.setAttribute("aria-labelledby","ground-title");
  dialog.innerHTML=`
    <div class="g-row"><div><small id="g-site"></small><h2 id="ground-title">Aerial alignment</h2></div>
      <div class="g-row"><select id="g-area" aria-label="Change study area"></select><button id="g-close">Close</button></div></div>
    <div class="g-controls">
      <div id="g-years">${years.map(y=>'<button data-epoch="'+y+'">'+y+'</button>').join("")}</div>
      <div class="g-choose"><button id="g-prev" aria-label="Previous landmark">←</button>
      <select id="g-mark" aria-label="Landmark"></select>
      <button id="g-next" aria-label="Next landmark">→</button></div>
    </div>
    <div id="g-error" role="alert" hidden>Image verification failed. Both images hidden. <button id="g-retry">Retry</button></div>
    <div class="g-sources">
      <div><div class="g-row"><strong id="g-earlier"></strong><span id="g-confidence"></span></div>
        <div class="g-pane"><canvas id="g-old" width="640" height="400" aria-label="Historical aerial crop"></canvas>
        <canvas id="g-vectors" width="640" height="400" aria-hidden="true"></canvas></div></div>
      <div><div class="g-row"><strong>2024</strong><span>Reference · grid N ↑</span></div>
        <div class="g-pane"><canvas id="g-new" width="640" height="400" aria-label="2024 aerial crop"></canvas>
        <canvas id="g-origin" width="640" height="400" aria-hidden="true"></canvas></div></div>
    </div>
    <div class="g-row g-actions">
      <button id="g-zoom">Zoom in</button><button id="g-hide" aria-pressed="false">Hide marks</button>
      <button id="g-jump">View in 3D</button><span id="g-scale"></span>
    </div>
    <div class="g-bottom">
      <div><div id="g-delta" role="status"></div><h3 id="g-label"></h3>
        <p id="g-note"></p><p id="g-radius"></p><p id="g-count"></p></div>
      <div><canvas id="g-overview" width="440" height="300" aria-label="Map of candidate landmarks. Use the landmark menu for keyboard selection."></canvas>
        <div class="g-legend">2024 overview · arrows enlarged 8×</div></div>
    </div>
    <div class="g-legend">NYC OTI aerial mosaics · CC BY 4.0 · Cropped and projected. The images share a grid. No alignment correction applied. Differences can reflect changes on the ground, image distortion or reading error.</div>`;
  document.querySelector(".review")!.append(dialog);
  const el=<E extends HTMLElement=HTMLElement>(id:string)=>dialog.querySelector<E>("#g-"+id)!;
  const ctx=(name:string)=>el<HTMLCanvasElement>(name).getContext("2d",{willReadFrequently:true})!;
  const button=(id:string)=>el<HTMLButtonElement>(id);
  const menu=el<HTMLSelectElement>("mark");
  el("site").textContent="Private study · Grid north";
  const areas=el<HTMLSelectElement>("area");
  for(const link of document.querySelectorAll<HTMLAnchorElement>(".review nav a")){
    const url=new URL(link.href);
    url.searchParams.set("ground","1");
    url.searchParams.delete("pair");
    areas.add(new Option(link.textContent!,url.href,false,link.textContent===area));
  }
  areas.onchange=()=>location.assign(areas.value);
  g.marks.forEach(m=>menu.add(new Option(m.id+" · "+m.label,m.id)));
  const [x0,y0,x1,y1]=box,rx=(x1-x0)/g.width,ry=(y1-y0)/g.height;
  const width=x1-x0,height=y1-y0,scale=Math.min(424/width,284/height);
  const overview=([u,v]:XY):XY=>[220+(u*rx-width/2)*scale,150+(v*ry-height/2)*scale];
  let year=1924,index=0,span=96,hidden=false;
  let job:AbortController|undefined;
  const loaded=new Map<number,HTMLImageElement>();
  const selected=()=>g.marks[index];
  const trigger=document.getElementById("open-ground")!;
  function symbol(c:CanvasRenderingContext2D,x:number,y:number,r:number,color:string){
    c.beginPath();c.arc(x,y,r,0,2*Math.PI);
    c.strokeStyle="#061720";c.lineWidth=5;c.stroke();
    c.strokeStyle=color;c.lineWidth=2.6;c.stroke();
  }
  function vector(c:CanvasRenderingContext2D,x:number,y:number,dx:number,dy:number){
    if(Math.hypot(dx,dy)<5)return;
    const a=Math.atan2(dy,dx),len=Math.min(10,Math.hypot(dx,dy)*.5);
    c.beginPath();c.moveTo(x,y);c.lineTo(x+dx,y+dy);
    for(const angle of [a-.48,a+.48]){
      c.moveTo(x+dx,y+dy);c.lineTo(x+dx-len*Math.cos(angle),y+dy-len*Math.sin(angle));
    }
    c.lineWidth=4;c.strokeStyle="#071620";c.stroke();
    c.lineWidth=2;c.strokeStyle=amber;c.stroke();
  }
  function draw(){
    const mark=selected(),reading=mark.observations[year],delta=reading.delta;
    const [u,v]=mark.ref;
    for(const [name,epoch] of [["old",year],["new",2024]] as const){
      const c=ctx(name);
      c.fillStyle="#0a141e";c.fillRect(0,0,640,400);
      const w=span/rx,h=span*.625/ry;
      c.drawImage(loaded.get(epoch)!,u-w/2,v-h/2,w,h,0,0,640,400);
    }
    const c=ctx("overview"),[ox,oy]=overview([0,0]);
    c.fillStyle="#08151e";c.fillRect(0,0,440,300);
    c.drawImage(loaded.get(2024)!,ox,oy,width*scale,height*scale);
    c.fillStyle="#00162366";c.fillRect(0,0,440,300);
    for(const m of g.marks){
      const [x,y]=overview(m.ref),d=m.observations[year].delta;
      if(d)vector(c,x,y,d[0]*scale*8,-d[1]*scale*8);
      symbol(c,x,y,m===mark?9:4,m===mark?teal:d?amber:"#ddd");
    }
    const signed=(n:number)=>Math.abs(n)<.05?"0.0":(n>0?"+":"")+n.toFixed(1);
    const distance=delta?Math.hypot(...delta):0;
    el("confidence").textContent=delta?(hidden?"Marks hidden":"Older reading · orange"):"No usable reading";
    el("delta").textContent=delta?
      distance.toFixed(1)+" m offset  ·  E "+signed(delta[0])+" m  ·  N "+signed(delta[1])+" m":
      reading.state==="masked"?"Reading withheld near a scan gap":"No reliable match for this year";
    el("label").textContent=mark.id+" · "+mark.label;
    el("note").textContent=mark.feature+" · "+mark.reason;
    el("radius").textContent="Estimated reading radius "+mark.uncertainty_m+" m. Mint marks the 2024 reference."+
      (delta && distance<=mark.uncertainty_m?" The offset is within that radius.":"");
    const count=g.marks.filter(m=>m.observations[year].delta).length;
    el("count").textContent=count+" of "+g.marks.length+" candidates paired in "+year+". Historical positions unverified.";
    el("scale").textContent=span+" m across";
    for(const layer of ["vectors","origin"]){
      const overlay=ctx(layer);
      overlay.clearRect(0,0,640,400);
      if(hidden||(layer==="vectors"&&!delta))continue;
      symbol(overlay,320,200,14,teal);
      if(layer==="vectors"&&delta){
        const dx=delta[0]*640/span,dy=-delta[1]*640/span;
        vector(overlay,320,200,dx,dy);
        symbol(overlay,320+dx,200+dy,7,amber);
      }
      overlay.fillStyle="#071620cc";overlay.fillRect(11,356,10*640/span+16,33);
      overlay.fillStyle="white";overlay.font="bold 15px system-ui";
      overlay.fillText("10 m",19,375);overlay.fillRect(19,381,10*640/span,3);
    }
    dialog.dataset.mark=mark.id;
    dialog.dataset.epoch=String(year);
    dialog.dataset.span=String(span);
    dialog.dataset.state="ready";
    button("jump").disabled=false;
  }
  async function render(){
    job?.abort();
    const active=job=new AbortController();
    dialog.dataset.state="loading";
    button("jump").disabled=true;
    menu.selectedIndex=index;
    el("error").hidden=true;
    el("earlier").textContent=String(year);
    for(const b of dialog.querySelectorAll<HTMLButtonElement>("[data-epoch]"))
      b.setAttribute("aria-pressed",String(Number(b.dataset.epoch)===year));
    // Reset the backing stores too. After long sweeps a reused GPU overlay
    // retained marks even after clearRect in software Chromium.
    for(const k of ["old","new","origin","vectors","overview"]){
      const canvas=el<HTMLCanvasElement>(k);
      canvas.width=canvas.width;
    }
    for(const k of ["confidence","note","label","radius","count","scale"])el(k).textContent="";
    el("delta").textContent="Checking both images…";
    try{
      const signal=AbortSignal.any([active.signal,AbortSignal.timeout(20000)]);
      await Promise.all([year,2024].map(async key=>{
        if(loaded.has(key))return;
        const texture=await photograph(sources[key],signal,1);
        const im=texture.image as HTMLImageElement;
        texture.dispose();
        if(im.width!==g.width||im.height!==g.height)throw Error("Wrong image size");
        if(!signal.aborted)loaded.set(key,im);
      }));
      if(!active.signal.aborted)draw();
    }catch{
      if(active.signal.aborted)return;
      dialog.dataset.state="error";
      el("delta").textContent="";
      el("error").hidden=false;
    }
  }
  function choose(n:number){
    index=(n+g.marks.length)%g.marks.length;
    void render();
  }
  function open(){
    dialog.showModal();
    dialog.scrollTop=0;
    void render();
  }
  trigger.onclick=open;
  dialog.onclose=()=>{job?.abort();loaded.clear()};
  button("close").onclick=()=>dialog.close();
  button("retry").onclick=()=>void render();
  button("prev").onclick=()=>choose(index-1);
  button("next").onclick=()=>choose(index+1);
  menu.onchange=()=>choose(menu.selectedIndex);
  el("years").onclick=e=>{
    const y=Number((e.target as HTMLElement).dataset.epoch);
    if(years.includes(y)){year=y;void render()}
  };
  el("overview").onclick=e=>{
    if(dialog.dataset.state!=="ready")return;
    const bounds=el("overview").getBoundingClientRect();
    const x=(e.clientX-bounds.left)*440/bounds.width,y=(e.clientY-bounds.top)*300/bounds.height;
    const hits=g.marks.map(({ref},i)=>{
      const [a,b]=overview(ref);return {i,d:Math.hypot(a-x,b-y)};
    }).sort((a,b)=>a.d-b.d);
    if(hits[0].d<=18){choose(hits[0].i);dialog.scrollTop=0}
  };
  button("hide").onclick=()=>{
    hidden=!hidden;
    button("hide").textContent=hidden?"Show marks":"Hide marks";
    button("hide").setAttribute("aria-pressed",String(hidden));
    void render();
  };
  button("zoom").onclick=()=>{
    span=span===96?56:96;
    button("zoom").textContent=span===96?"Zoom in":"Zoom out";
    void render();
  };
  button("jump").onclick=()=>{
    const [u,v]=selected().ref;
    dialog.close();
    const status=selected().observations[year].delta?"Provisional match":"No older match";
    focus(year,[x0+u*rx,y1-v*ry],span,selected().id+" at 2024 reference · "+status);
  };
  return open;
}

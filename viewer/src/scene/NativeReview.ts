import "./native.css";
type ImageDataRef={sha256:string,body:string};
type Grid={origin:number[],size:number[],columns:number[],rows:number[]};
type Sheet=Grid&ImageDataRef&{sheet:string,number:string,parent:string};
type Area=Grid&{title:string,gaps:{axis:string,start:number,end:number}[],topo:Sheet};
type Sources={areas:Record<string,Area>,tiles:Record<string,ImageDataRef>,size:number};
const el=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T;
const select=(id:string)=>el<HTMLSelectElement>(id);
const canvas=(id:string)=>el<HTMLCanvasElement>(id);
const years=["1924","1947","1951","1996","2024"];
const options=(names:string[])=>names.map(x=>'<option>'+x+'</option>').join("");
const code=(col:number,row:number)=>String.fromCharCode(col+65)+(row+1);

async function paste(ctx:CanvasRenderingContext2D,ref:ImageDataRef,x:number,y:number,w=256,h=256){
  const bytes=Uint8Array.from(atob(ref.body),c=>c.charCodeAt(0));
  const sha=await crypto.subtle.digest("SHA-256",bytes);
  if(Array.from(new Uint8Array(sha),b=>b.toString(16).padStart(2,"0")).join("")!==ref.sha256)
    throw Error("Source checksum failed");
  const image=await createImageBitmap(new Blob([bytes]),{colorSpaceConversion:"none"});
  try{
    if(image.width!==w||image.height!==h)throw Error("Invalid source dimensions");
    ctx.drawImage(image,x,y);
  }finally{image.close()}
}

export function start(data:Sources){
  const size=data.size;
  const [place,epoch,cell]=location.hash.slice(1).split("/");
  const paired=new URL(location.href).searchParams.has("paired");
  document.body.innerHTML=`
    <header><strong>ChronoNYC <b>4D</b></strong><span>Source windows &nbsp; / &nbsp; Private R1</span>
    <select id="area" aria-label="Location"></select>
    <a id="return" ${paired?"":"hidden"}>← Scene</a></header>
    <main><section>
    <nav aria-label="Source year">${years.map(y=>'<button data-year="'+y+'">'+(y==="1947"?"1947 map":y)+'</button>').join("")}</nav>
    <div id="field"><canvas id="screen" width="640" height="640" aria-label="Original raster window"></canvas></div>
    <footer><button id="scale" aria-pressed="false">1:1 pixels</button>
    <label>Right side <select id="other"><option value="">Off</option></select></label>
    <input type="range" min="0" max="640" id="split" aria-label="Divider" hidden>
    <span id="status" role="status"></span></footer>
    </section><aside>
    <small id="tag"></small><h1 id="title"></h1>
    <canvas id="overview" width="560" height="320" aria-label="Window position. Use window list to navigate."></canvas>
    <div class="pages"><button id="prev" aria-label="Previous window">←</button>
    <select id="page" aria-label="Window"></select><button id="next" aria-label="Next window">→</button></div>
    <div id="warning"></div>
    <output id="sample">Point at the image for source coordinates.</output>
    <p id="credit"></p><details><summary>Sources and terms</summary><p id="origin"></p></details><p>No alignment certified. Dark margins are outside the source window. Images show recorded layers, exact exposures unknown.</p>
    </aside></main>`;
  const area=select("area"),page=select("page"),other=select("other");
  for(const [key,a] of Object.entries(data.areas))area.add(new Option(a.title,key));
  area.value=Object.hasOwn(data.areas,place)?place:"union_square";
  let year=years.includes(epoch)?epoch:"1924",index=0,saved=0,seq=0,exact=false;
  const split=el<HTMLInputElement>("split"),screen=canvas("screen"),mini=canvas("overview");
  const ctx=screen.getContext("2d")!,ov=mini.getContext("2d")!;
  const cache=new Map<string,HTMLCanvasElement>();
  const current=()=>data.areas[area.value];
  const map=()=>year==="1947";
  const grid=()=>map()?current().topo:current();
  const origin=()=>{
    const {rows,columns}=grid();
    return [columns[index%columns.length],rows[Math.floor(index/columns.length)]];
  };
  async function source(y:string,ticket:number){
    const a=current(),key=area.value+"/"+y;
    const hit=cache.get(key);
    if(hit){
      // Keep the left layer resident while replacing the right layer.
      cache.delete(key);
      cache.set(key,hit);
      return hit;
    }
    const c=document.createElement("canvas"),paint=c.getContext("2d")!;
    if(y==="1947"){
      [c.width,c.height]=a.topo.size;
      await paste(paint,a.topo,0,0,c.width,c.height);
    }else{
      [c.width,c.height]=a.size;
      for(let j=0;j<c.height;j+=256){
        if(ticket!==seq)return c;
        await Promise.all(Array.from({length:c.width/256},(_,i)=>{
          const ref=data.tiles[[y,a.origin[0]+i,a.origin[1]+j/256].join("/")];
          return paste(paint,ref,i*256,j);
        }));
      }
    }
    if(seq===ticket){
      if(cache.size>=2)cache.delete(cache.keys().next().value!);
      cache.set(key,c);
    }
    return c;
  }
  function render(){
    const a=cache.get(area.value+"/"+year)!;
    const [x,y]=origin();
    ctx.fillStyle="#13272b";ctx.fillRect(0,0,size,size);
    ctx.imageSmoothingEnabled=false;
    ctx.drawImage(a,-x,-y);
    if(other.value){
      const t=Number(split.value);
      ctx.save();ctx.beginPath();ctx.rect(t,0,size-t,size);ctx.clip();
      ctx.drawImage(cache.get(area.value+"/"+other.value)!,-x,-y);ctx.restore();
    }
    mini.width=560;mini.height=Math.round(560*a.height/a.width);
    ov.drawImage(a,0,0,mini.width,mini.height);
    ov.scale(mini.width/a.width,mini.height/a.height);
    ov.beginPath();ov.rect(0,0,a.width,a.height);ov.rect(x,y,size,size);
    ov.fillStyle="#041d2b94";ov.fill("evenodd");
    ov.lineWidth=a.width/90;ov.strokeStyle="#ffb45f";ov.strokeRect(x,y,size,size);
    el("status").textContent=exact?"Actual pixels":"Fit to view";
    screen.dataset.ready=area.value+"/"+year+"/"+page.value;
  }
  function prompt(){
    el("sample").textContent="Point or tap to read source pixels. Origin at top left.";
  }
  async function load(){
    const ticket=++seq;
    delete screen.dataset.ready;
    prompt();
    ctx.clearRect(0,0,size,size);ov.clearRect(0,0,mini.width,mini.height);
    el("status").textContent="Checking source…";
    split.hidden=!other.value;
    const a=current(),g=grid();
    el("title").textContent=a.title;
    el("tag").textContent=(map()?"USGS · "+a.topo.sheet:"Aerial · XYZ 18")+" / "+g.size.join(" × ");
    el("credit").textContent=map()?
      "USGS "+a.topo.number+" · 1947 edition from "+(a.topo.sheet==="CENTRAL"?1941:1940)+" photography. Original sheet crop, separate scale.":
      "NYC Office of Technology and Innovation · CC BY 4.0 · Joined tiles, cropped for inspection. Adjacent windows overlap by 15%.";
    const layers:Record<string,string>={"1924":"Ortho_1924_Mosaic","1951":"NYC_Orthos_1951","1996":"Ortho_1996_Mosaic","2024":"NYC_Orthos_2024"};
    el("origin").textContent=map()?"USGS historical topographic map · sheet SHA-256 "+a.topo.parent:
      "https://creativecommons.org/licenses/by/4.0/ · "+[year,other.value].filter(Boolean).map(y=>
      "https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/"+layers[y]+"/MapServer").join(" · ");
    el("warning").textContent=(year==="1924"||other.value==="1924")&&a.gaps.length?
      "Exclude 1924 scan damage · "+a.gaps.map(b=>b.axis+" "+b.start+"–"+(b.end-1)).join(", ")+" px":"";
    el<HTMLAnchorElement>("return").href="./index.html#"+area.value+"/"+year;
    el<HTMLButtonElement>("prev").disabled=!index;
    el<HTMLButtonElement>("next").disabled=index===page.length-1;
    page.selectedIndex=index;
    try{
      await source(year,ticket);
      if(seq!==ticket)return;
      if(other.value)await source(other.value,ticket);
      if(seq===ticket)render();
    }catch{
      if(seq===ticket)el("status").textContent="Source unavailable or damaged. Reopen a verified copy.";
    }
  }
  function change(y:string,reset=false){
    // Center the park in B3, away from the damaged northern approach.
    if(reset)saved=area.value==="union_square"?7:Math.floor((current().rows.length-1)/2)*current().columns.length+Math.floor((current().columns.length-1)/2);
    else if(!map())saved=index;
    year=y;
    for(const b of document.querySelectorAll<HTMLElement>("[data-year]"))
      b.setAttribute("aria-pressed",String(b.dataset.year===year));
    const {rows,columns}=grid();
    index=map()?0:saved;
    page.replaceChildren();
    const n=rows.length*columns.length;
    for(let i=0;i<n;i++){
      const pos=code(i%columns.length,Math.floor(i/columns.length));
      page.add(new Option(pos+" · "+(i+1)+" of "+n,pos));
      if(reset&&cell===pos&&place===area.value)index=i;
    }
    other.innerHTML='<option value="">Off</option>'+options(years.filter(t=>t!==year&&t!=="1947"));
    other.disabled=map();
    void load();
  }
  function go(i:number){index=i;void load()}
  area.onchange=()=>change(year,true);
  page.onchange=()=>go(page.selectedIndex);
  el("prev").onclick=()=>go(index-1);el("next").onclick=()=>go(index+1);
  document.querySelectorAll<HTMLButtonElement>("[data-year]").forEach(b=>b.onclick=()=>change(b.dataset.year!));
  other.onchange=()=>{split.value="320";void load()};
  split.oninput=()=>{if(screen.dataset.ready){render();prompt()}};
  mini.onclick=e=>{
    const {columns,rows,size:[w,h]}=grid();
    function nearest(xs:number[],v:number){
      return xs.reduce((best,p,i)=>Math.abs(p+size/2-v)<Math.abs(xs[best]+size/2-v)?i:best,0);
    }
    go(nearest(columns,e.offsetX*w/mini.clientWidth)+columns.length*nearest(rows,e.offsetY*h/mini.clientHeight));
  };
  function scale(){
    el("field").classList.toggle("actual",exact);
    screen.style.width=exact?size/devicePixelRatio+"px":"";
    el("scale").setAttribute("aria-pressed",String(exact));
    if(screen.dataset.ready)render();
  }
  window.addEventListener("resize",scale);
  el("scale").onclick=()=>{exact=!exact;scale()};
  function sample(e:PointerEvent){
    if(!screen.dataset.ready)return;
    const [x,y]=origin(),r=screen.getBoundingClientRect(),a=current();
    const i=Math.floor((e.clientX-r.left)*size/r.width),j=Math.floor((e.clientY-r.top)*size/r.height);
    const u=x+i,v=y+j,yr=other.value&&i>=Number(split.value)?other.value:year;
    const [w,h]=grid().size;
    let note="Outside source · no observation";
    if(u>=0&&v>=0&&u<w&&v<h){
      if(map())note="Sheet pixel "+(a.topo.origin[0]+u)+", "+(a.topo.origin[1]+v)+" · crop "+a.topo.sha256.slice(0,12);
      else{
        const tx=a.origin[0]+Math.floor(u/256),ty=a.origin[1]+Math.floor(v/256);
        const key=[yr,tx,ty].join("/");
        const gap=yr==="1924"&&a.gaps.some(b=>{const p=b.axis==="x"?u:v;return p>=b.start&&p<b.end});
        note=(gap?"EXCLUDE · scan damage · ":"")+yr+" · mosaic "+u+", "+v+" · tile "+tx+", "+ty+" · local "+u%256+", "+v%256+" · "+data.tiles[key].sha256.slice(0,12);
      }
    }
    el("sample").textContent=note;
  }
  screen.onpointermove=screen.onpointerdown=sample;
  window.addEventListener("hashchange",()=>location.reload());
  change(year,true);
}

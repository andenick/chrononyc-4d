import { readingGuide, through1810, type Regional } from "./EarlyHistory";
import { checkedBytes, type Source } from "./ReviewAssets";
import "./archive.css";
import { pavingRow, orientArch, scanStops, showStop } from "./PavingRow.js";

type Trace={url:string; locator:string; sha256:string};
type Note={correction?:string;correction_report?:string;scope?:string;reason?:string;context?:boolean; observation:string; limit:string; next_check:string; report:string; trace?:Trace[]};
type Question={id:string; question:string; period:string; notes:Note[]};
type Plate=Source & {
  key:string; label:string; stamp:string; title:string; text:string; credit:string; limit:string;
  box:[number,number,number,number,number]; focus:[number,number]; witnesses:string[]; related?:string[];
};
type Catalog={regional?:Regional;pier?:Source;scopes?:Record<string,string>;area:string; public:false; cards:Plate[]; rows:Question[]};

function put<T extends keyof HTMLElementTagNameMap>(parent:HTMLElement, tag:T, text="", cls=""){
  const n=document.createElement(tag);
  if(cls)n.className=cls;
  n.textContent=text;
  parent.append(n);
  return n;
}

const normalize=(s:string)=>s.toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g," ").trim();

function showScan(card:Plate, url:string, trigger:HTMLButtonElement, release=false){
  const box=put(document.body,"dialog","","scan-reader");
  box.setAttribute("aria-label",card.title);
  const nav=put(box,"div");
  const back=put(nav,"button","← Return");
  const zoom=put(nav,"button","Fit page");
  const pan=put(box,"section");
  pan.tabIndex=0;
  pan.setAttribute("aria-label","Pan across the record");
  const page=put(pan,"img");
  page.alt=card.text;
  const [native,x,y,w,h]=card.box;
  let enlarged=card.key!=="comparison.jpg";
  const fitText=card.key==="parks169";
  const textZoom=fitText?put(nav,"button","Read larger"):null;
  const stops=scanStops(card.key);
  let next=0;
  if(stops.length){
    const detail=put(nav,"button",stops[0][0],"scan-stop");
    detail.onclick=()=>{
      enlarged=true;
      pan.classList.remove("whole");
      zoom.textContent="Fit page";
      showStop(page,pan,native,w,stops[next]);
      next=(next+1)%stops.length;
      detail.textContent=stops[next][0];
    };
  }
  let closeUp=false;
  if(textZoom)textZoom.onclick=()=>{
    enlarged=true;
    closeUp=!closeUp;
    size();
    pan.focus();
  };
  function size(){
    pan.setAttribute("aria-label","Pan across the record");
    if(card.key==="arch1894.jpg"||card.key==="rand1895.jpg"){
      zoom.textContent=enlarged?"Fit page":"Arch detail";
      orientArch(page,enlarged?"detail":"fit",card.key);
      return;
    }
    pan.classList.toggle("whole",!enlarged);
    if(textZoom)textZoom.textContent=closeUp&&enlarged?"Fit lines":"Read larger";
    zoom.textContent=enlarged?"Fit page":"Enlarge";
    if(!enlarged){
      page.style.width="";
      pan.scrollTo(0,0);
      return;
    }
    const ratio=card.key==="pic1920_19"?1.18:1.5;
    const min=card.key==="pic1920_19"?1100:card.key==="w294"?865:native;
    const width=fitText?(closeUp?native:Math.min(native,(pan.clientWidth-12)*native/w)):
      Math.min(native,Math.max(min,pan.clientWidth*ratio));
    page.style.width=width+"px";
    const scale=page.width/native;
    pan.scrollLeft=card.key==="pic1920_19"&&pan.clientWidth<640?180*scale:
      (x+w*card.focus[0])*scale-pan.clientWidth/2;
    if(fitText)pan.scrollLeft=(x+(closeUp?0:w/2))*scale-(closeUp?8:pan.clientWidth/2);
    pan.scrollTop=(y+h*card.focus[1])*scale-pan.clientHeight/2;
  }
  box.onclose=()=>{if(release)URL.revokeObjectURL(url);box.remove();trigger.focus({preventScroll:true})};
  back.onclick=()=>box.close();
  zoom.onclick=()=>{enlarged=!enlarged;closeUp=false;size();if(enlarged)pan.focus()};
  page.onload=size;
  page.src=url;
  box.showModal();
  size();
}

export function mountArchive(area:string, revision:string, anchor:string, comparePier?:(source:Source)=>void){
  const shelf=document.createElement("div");
  shelf.id="archive";
  shelf.setAttribute("role","region");
  shelf.setAttribute("aria-label","Historical sources");
  document.getElementById(anchor)!.after(shelf);
  const launch=put(shelf,"button","View archive","archive-toggle");
  launch.setAttribute("aria-controls","archive-body");
  launch.setAttribute("aria-expanded","false");
  const body=put(shelf,"div");
  body.id="archive-body";
  body.hidden=true;
  let controller:AbortController|undefined;
  let url="";
  let catalog:Catalog|undefined;
  let active=0;

  function reset(){
    controller?.abort();
    controller=new AbortController();
    if(url)URL.revokeObjectURL(url);
    url="";
    return controller.signal;
  }
  function failure(target:HTMLElement, retry:()=>void){
    target.replaceChildren();
    const p=put(target,"p","This source could not be verified. The map is still available.");
    p.setAttribute("role","alert");
    put(target,"button","Retry source","archive-retry").onclick=retry;
  }
  function align(el:HTMLElement){
    const stage=document.getElementById("stage");
    if(stage&&getComputedStyle(stage).position==="sticky"){
      const top=stage.offsetHeight+document.getElementById("dates")!.offsetHeight+6;
      window.scrollBy(0,el.getBoundingClientRect().top-top);
    }else if(document.getElementById("m-map")){
      el.scrollIntoView({block:"start"});
      window.scrollBy(0,-8);
    }
  }
  function draw(data:Catalog){
    body.replaceChildren();
    const tabs=put(body,"div","","archive-tabs");
    const plates=put(tabs,"button","References");
    const questions=put(tabs,"button","120 questions");
    const content=put(body,"div");
    function render(page=false){
      reset();
      content.replaceChildren();
      plates.setAttribute("aria-pressed",String(!page));
      questions.setAttribute("aria-pressed",String(page));
      if(page)register();
      else showPlates();
    }
    function listing(host:HTMLElement,rows:Question[],fromRegister=false){
      host.replaceChildren();
      const count=rows.reduce((n,r)=>n+r.notes.length,0);
      const status=put(host,"p",rows.length?
        rows.length+(rows.length===1?" open question":" open questions")+" · "+count+(count===1?" observation":" observations"):"No results. Change the search or filter.");
      status.setAttribute("role","status");
      for(const row of rows){
        const details=put(host,"details");
        details.dataset.question=row.id;
        details.ontoggle=()=>{if(details.open)align(details)};
        const summary=put(details,"summary");
        put(summary,"span",row.period+" · "+row.id);
        put(summary,"strong",row.question);
        if(!row.notes.length)put(details,"p","No reference in this register. Conditions here remain unknown.");
        for(const note of row.notes){
          const entry=put(details,"div","","archive-entry");
          if(note.scope && data.scopes){
            put(entry,"small",data.scopes[note.scope]+" · "+note.reason,"archive-reason");
          } else if(note.context)put(entry,"small","Context only · No site geometry");
          if(note.correction){
            put(entry,"p","Correction · "+note.correction+". See "+note.correction_report,"archive-correction");
            put(entry,"small","Superseded observation");
          }
          put(entry,"strong",note.observation);
          put(entry,"p","Limit · "+note.limit);
          put(entry,"p","Next check · "+note.next_check);
          for(const trace of note.trace??[]){
            put(entry,"p",trace.locator,"archive-locator");
            put(entry,"code",trace.url);
            if(trace.sha256)put(entry,"code","SHA-256 "+trace.sha256);
          }
          put(entry,"code","docs/program/"+note.report);
          if(fromRegister)for(const card of data.cards){
            if(!note.trace?.some(t=>card.witnesses.includes(t.sha256)))continue;
            const inspect=put(entry,"button","Inspect "+card.label,"entry-source");
            inspect.onclick=async()=>{
              const signal=reset();
              const failed=entry.querySelector("[role=alert]");
              failed?.remove();
              try{
                const bytes=await checkedBytes(card,signal);
                signal.throwIfAborted();
                if(!inspect.isConnected)return;
                const image=URL.createObjectURL(new Blob([bytes],{type:card.path.endsWith(".jpg")?"image/jpeg":"image/png"}));
                showScan(card,image,inspect,true);
              }catch{
                if(!signal.aborted)put(entry,"p","Cannot verify this file. Try again.").setAttribute("role","alert");
              }
            };
          }
        }
      }
    }
    function register(){
      const label=put(content,"label","Search this area");
      label.htmlFor="archive-search";
      const search=put(content,"input");
      search.id="archive-search";
      search.type="search";
      search.placeholder="Address, ID or phrase";
      const period=put(content,"select");
      period.id="archive-period";
      period.setAttribute("aria-label","Historical period");
      period.add(new Option("All periods",""));
      if(data.regional)period.add(new Option("Through 1810","early"));
      for(const label of new Set(data.rows.map(r=>r.period)))period.add(new Option(label,label));
      const filter=put(content,"select");
      filter.setAttribute("aria-label","Available evidence");
      filter.id="archive-filter";
      for(const [k,t] of [["all","All questions"],["source","With observations"],["trace","With a source locator"],["report","Report only"],["empty","Needs evidence"]])
        filter.add(new Option(t,k));
      const scope=put(content,"select");
      scope.id="archive-scope";
      scope.setAttribute("aria-label","Scope of observations");
      scope.add(new Option("All scopes",""));
      scope.hidden=!data.scopes;
      if(data.scopes){
        for(const [k,t] of Object.entries(data.scopes))scope.add(new Option(t,k));
        put(content,"small","Site evidence concerns this location. All reconstructions remain under review.");
      }
      const guide=put(content,"div","","early-history");
      const list=put(content,"div","","archive-list");
      let shownPeriod:string|undefined;
      const update=()=>{
        if(filter.value==="empty")scope.value="";
        scope.disabled=filter.value==="empty";
        const phrase=normalize(search.value);
        const matches=(s:string)=>s.includes(phrase);
        const found:Question[]=[];
        const rows=data.rows.filter(r=>period.value==="early"?through1810(r):!period.value||r.period===period.value);
        if(shownPeriod!==period.value){
          shownPeriod=period.value;
          readingGuide(guide,period.value&&rows.some(through1810)?data.regional:undefined,rows);
        }
        for(const r of rows){
          if(filter.value==="empty"&&r.notes.length)continue;
          const head=normalize([r.id,r.period,r.question].join(" "));
          const notes=r.notes.filter(n=>{
            if(scope.value && n.scope!==scope.value)return false;
            if(filter.value==="trace"&&!n.trace?.length)return false;
            if(filter.value==="report"&&n.trace?.length)return false;
            return matches(head+" "+normalize([n.observation,n.limit,n.next_check,n.report,n.reason,n.correction,
              ...(n.trace??[]).flatMap(t=>[t.locator,t.url,t.sha256])].join(" ")));
          });
          if(notes.length||(!scope.value&&!r.notes.length&&["all","empty"].includes(filter.value)&&matches(head)))
            found.push({...r,notes});
        }
        listing(list,found,true);
      };
      search.oninput=filter.onchange=scope.onchange=period.onchange=update;
      update();
      search.focus({preventScroll:true});
      align(tabs);
    }
    function showPlates(){
      const select=put(content,"select");
      select.id="archive-select";
      select.setAttribute("aria-label","Historical reference");
      for(const [i,card] of data.cards.entries())select.add(new Option(card.label,String(i)));
      select.selectedIndex=active;
      const output=put(content,"article");
      async function show(){
        const signal=reset();
        active=select.selectedIndex;
        const card=data.cards[active];
        output.replaceChildren();
        output.dataset.state="loading";
        const wait=put(output,"p","Checking source…");
        wait.setAttribute("role","status");
        try{
          const bytes=await checkedBytes(card,signal);
          signal.throwIfAborted();
          const blob=new Blob([bytes],{type:card.path.endsWith(".jpg")?"image/jpeg":"image/png"});
          url=URL.createObjectURL(blob);
          const img=new Image();
          img.src=url;
          img.alt=card.text;
          await img.decode();
          signal.throwIfAborted();
          const [native,x,y,w,h]=card.box;
          const arch=card.key==="arch1894.jpg"||card.key==="rand1895.jpg";
          const [width,height]=arch?[img.naturalHeight,img.naturalWidth]:[img.naturalWidth,img.naturalHeight];
          if(width!==native||x+w>native||y+h>height)throw Error("Incorrect crop");
          output.replaceChildren();
          const button=put(output,"button","","archive-crop");
          button.style.aspectRatio=w+"/"+h;
          img.style.cssText="width:"+100*native/w+"%;left:"+(-100*x/w)+"%;top:"+(-100*y/h)+"%";
          if(arch)orientArch(img,"card",card.key);
          button.append(img);
          button.setAttribute("aria-label","Inspect "+card.title);
          const open=put(output,"button","Enlarge reference","archive-enlarge");
          open.onclick=()=>showScan(card,url,open);
          button.onclick=()=>showScan(card,url,button);
          if((arch||card.key==="eagle1893.jpg")&&document.getElementById("orbit")){
            const pair=put(output,"div","","archive-tabs");
            for(const date of ["1892","1901"]){
              const view=put(pair,"button",date+" study");
              view.onclick=()=>{
                document.getElementById("orbit")!.click();
                document.querySelector<HTMLButtonElement>('.milestones button[value="'+date+'"]')!.click();
                align(select);
              };
            }
            const pier=data.pier;
            if(pier&&comparePier){
              const trial=put(output,"button","Toggle pier study","pier-compare");
              trial.onclick=()=>{comparePier(pier);align(select)};
              put(output,"small","Try three shafts and two roundels per front pier on the 1892 base. Spacing and depth estimated. Image date uncertain. Toggle again to restore.");
            }
          }
          if(card.key==="pic1920_19"){
            const row=pavingRow(output,url);
            row.ontoggle=()=>{if(row.open)align(row)};
          }
          put(output,"h2",card.title);
          put(output,"p",card.text);
          put(output,"p",card.credit,"archive-credit");
          put(output,"p",card.limit,"archive-limit");
          const witnesses=new Set(card.witnesses);
          const records=data.rows.map(q=>({...q,notes:q.notes.filter(n=>
            n.trace?.some(t=>witnesses.has(t.sha256)))})).filter(q=>q.notes.length);
          if(records.length){
            put(output,"strong","Observations citing this reference");
            listing(put(output,"div","","archive-list"),records);
          }
          if(card.related){
            const related=data.rows.map(q=>({...q,notes:q.notes.filter(n=>
              n.trace?.some(t=>card.related?.includes(t.sha256)))})).filter(q=>q.notes.length);
            put(output,"strong","Supporting sources outside this image");
            listing(put(output,"div","","archive-list"),related);
          }
          put(output,"code","Displayed file · SHA-256 "+card.sha256);
          output.dataset.state="ready";
          if(document.activeElement===launch||document.activeElement===select||document.activeElement===plates)
            align(select);
        }catch{
          if(signal.aborted)return;
          reset();
          output.dataset.state="error";
          failure(output,show);
        }
      }
      select.onchange=show;
      void show();
    }
    plates.onclick=()=>render();
    questions.onclick=()=>render(true);
    render();
  }
  async function load(){
    body.replaceChildren();
    const signal=reset();
    try{
      if(!catalog){
        const wait=put(body,"p","Checking the archive…");
        wait.setAttribute("role","status");
        const bytes=await checkedBytes({path:"review/archive/"+area+".json",sha256:revision},signal);
        signal.throwIfAborted();
        const data:Catalog=JSON.parse(new TextDecoder().decode(bytes));
        if(data.public!==false||data.area!==area||(data.cards.length!==3&&(area!=="eastern_pkwy"||![4,5,6].includes(data.cards.length)))||data.rows.length!==120)
          throw Error("Archive mismatch");
        catalog=data;
      }
      draw(catalog);
    }catch{
      if(!signal.aborted)failure(body,load);
    }
  }
  launch.onclick=()=>{
    body.hidden=!body.hidden;
    launch.setAttribute("aria-expanded",String(!body.hidden));
    launch.textContent=body.hidden?"View archive":"Close archive";
    if(body.hidden){
      reset();
      body.replaceChildren();
      align(launch);
    }else void load();
  };
}

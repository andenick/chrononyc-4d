// Inspection only. Never add these traces to live geometry, hit targets or dates.
import type { Area } from "./HistoricalReview";
import { checkedBytes } from "./ReviewAssets";
import { frontage } from "./Frontage";
import catalog from "./unresolved.json";
import "./unresolved.css";

type Row=Area["records"][number];
const years=[1924,1951,1996,2024];
const side=432;
const cautions:Record<string,string>={
  "ipkp-snf6-143745-304914b7bf67cd21-0":"A 2021 permit describes bracing the remaining historic façade. Demolition and replacement filings alone cannot establish full clearance.",
  "ipkp-snf6-472178-cfd951c4043039fe-0":"The archive reports a merger. A 2023 filing describes demolition work on selected floors. The date of the exterior change is unresolved.",
  "ipkp-snf6-693442-773151ee90f7587a-0":"Check the merger alongside BIN 1080754. Selected-floor work alone cannot establish removal of the whole building.",
  "ipkp-snf6-816225-a15fa886fa0d4e71-0":"Heights on file differ (16 and 60.81 ft). A 70 ft proposal is on record. Two roof bands measured in 2014 fit the 2017 survey better than one flat height.",
  "ipkp-snf6-883208-5ef57bf87cc0b454-0":"The 2011 index and housing registrations swap numbers on lots 56 and 157. Both give 31-34 for lot 55. A 0.5 m test shift reverses the overlap ranking. Door location unknown.",
  "ipkp-snf6-836898-0d739c931c3a4e88-0":"Condo records and current address points disagree on this block. Review the adjacent case 16 too.",
  bldg_bx_b2965_2117970:"A 1997 filing distinguishes the main school and the metal-sided MINI. A pale roof appears in 2018, exposed ground in 2020 and courts in 2022. Removal date unresolved.",
  bldg_bx_b2965_2127567:"Garage · no footprint year. Suppress the 1940 fallback. A newer filing cannot date this garage.",
  bldg_bx_b2977_2088011:"The 1988 date conflicts with a later job. The separate garage shares this lot. A street address cannot disambiguate them.",
  bldg_bk_gap_bailey_fountain_1932:"The basin appears west of this box. The Parks point lies about 9 m outside its edge.",
  bldg_bk_gap_mckim_columns_1901:"This box spans paths. The six modeled bases miss four persistent marks. A shadow or mark cannot establish a footing.",
  bldg_bk_mt_prospect_reservoir_1856:"Changing grades, tree cover and different recorded heights prevent a direct match.",
};

export function reviewSource(row:Row){
  return row.id==="bldg_bk_gap_mckim_columns_1901"?"Disputed landmark reference":row.source;
}

function explain(row:Row,reason:string){
  if(cautions[row.id])return cautions[row.id];
  if(row.kind==="proxy")return "This 1565 proxy is over 100 m from the current address. No verified match to the earlier building.";
  if(reason==="Disputed interval")return "All intervening years are disputed. Related records may reuse a building number.";
  if(reason==="Reversed years")return "The recorded end precedes the start. Swapping the years would invent a history.";
  if(reason==="Adjacent years"||reason==="Same year")return "There is no full intervening year. A short existence or an administrative update is possible.";
  return "No verified interval here. A later roof at the same site cannot supply a missing date.";
}

export function mountUnresolved(area:Area,name:string,selected:()=>string|undefined){
  const button=document.getElementById("open-unresolved");
  const items=catalog[area.slug as keyof typeof catalog];
  if(!button||!items)return;
  const byId=new Map(area.records.map(r=>[r.id,r]));
  button.textContent="Inspect withheld outlines · "+items.length;
  if(items.some(i=>!byId.get(i.id)?.parts?.length || (i.other&&!byId.get(i.other)?.parts?.length) ||
    (i.alternate && (!byId.get(i.alternate.id)?.parts?.length || byId.get(i.alternate.id)?.bin!==i.alternate.bin)))){
    button.textContent="Inspection index unavailable";
    (button as HTMLButtonElement).disabled=true;
    return;
  }
  const dialog=document.createElement("dialog");
  dialog.id="unresolved";
  dialog.setAttribute("aria-labelledby","u-title");
  document.body.append(dialog);
  dialog.innerHTML=`<div class="u-head"><div><small id="u-area"></small>
    <h2 id="u-title">Withheld outlines</h2></div><button id="u-close">Close</button></div>
    <div class="u-layout"><div id="u-sidebar">
      <label for="u-site">Choose a record</label><select id="u-site"></select>
      <div class="u-move"><button id="u-prev">← Back</button><span id="u-count"></span><button id="u-next">Next →</button></div>
      <div id="u-modes" role="group" aria-label="Comparison layer">
        <button data-trace="clean">Aerials</button><button data-trace="held">Withheld</button>
        <button data-trace="current">Current</button>
      </div>
      <button id="u-second" data-trace="alternate" hidden></button>
      <div id="u-status" role="status"></div><button id="u-retry" hidden>Retry images</button>
      <button id="u-frontage" hidden>1904 photo &amp; 1912 atlas →</button>
      <div class="u-detail"><strong id="u-label"></strong><p id="u-why"></p>
        <p id="u-entry"></p><p id="u-note"></p><p id="u-match"></p><p id="u-id"></p>
      </div>
      <div class="u-foot"><p id="u-width"></p><p>One fixed window across four NYC OTI aerial mosaics. Flight dates can vary. Pink hatching marks scan gaps. All alignments are provisional.</p>
      <p>Outlines are for inspection only. No change to the scene date or historical model.</p></div>
    </div>
    <div id="u-grid">`+years.map(y=>`<figure><figcaption>`+y+`</figcaption>
    <canvas width="432" height="432" aria-label="`+y+` aerial"></canvas></figure>`).join("")+`</div></div>`;
  const el=(id:string)=>dialog.querySelector<HTMLElement>("#u-"+id)!;
  el("area").textContent=name+" / Private study";
  const site=el("site") as HTMLSelectElement;
  for(const [i,item] of items.entries()){
    const r=byId.get(item.id)!;
    site.add(new Option((i+1)+" · "+(r.bin?"BIN "+r.bin:r.name.split(" (")[0].replace("McKim, Mead & White Columns & Park Pavilions","Columns & pavilions").replace("Mount Prospect Reservoir & Standpipe Tower","Reservoir & tower")),item.id));
  }
  const canvases=Array.from(dialog.querySelectorAll("canvas"));
  const modes=Array.from(dialog.querySelectorAll<HTMLButtonElement>("[data-trace]"));
  const home="ipkp-snf6-143745-304914b7bf67cd21-0";
  if(byId.has(home))el("frontage").onclick=frontage(area.sections?.plates??[]);
  let mode="clean",request:AbortController|undefined;
  const photos=new Map<number,ImageBitmap>();
  function clear(){
    request?.abort();
    for(const image of photos.values())image.close();
    photos.clear();
    for(const c of canvases){
      delete c.dataset.frame;
      c.getContext("2d",{willReadFrequently:true})!.clearRect(0,0,side,side);
    }
  }
  function show(){
    const item=items[site.selectedIndex];
    el("frontage").hidden=item.id!==home;
    const row=byId.get(item.id)!,other=byId.get(item.other);
    const second=item.alternate && byId.get(item.alternate.id);
    const alt=el("second");
    alt.hidden=!second;
    alt.textContent=second?"Alternate · 2026 BIN "+second.bin:"";
    if((!other&&mode==="current") || (!second&&mode==="alternate"))mode="clean";
    const xy=row.parts!.flat(2),xs=xy.map(p=>p[0]),ys=xy.map(p=>p[1]);
    const x=Math.min(...xs),y=Math.min(...ys),X=Math.max(...xs),Y=Math.max(...ys);
    const width=Math.max(60,1.5*Math.max(X-x,Y-y)),cx=(X+x)/2,cy=(Y+y)/2;
    const scale=side/width;
    const [w,s,e,n]=area.box;
    const trace=mode==="held"?row:mode==="current"?other:mode==="alternate"?second:null;
    const key=row.bin?"BIN "+row.bin:row.name;
    el("count").textContent=(site.selectedIndex+1)+" / "+items.length;
    el("label").textContent=key;
    el("why").textContent=item.reason+" · "+(row.kind==="historic"?
      "Years on file "+(row.built===1800?"?":row.built||"?")+" → "+(row.end||"?"):"Model interval "+row.start+" → "+row.stop);
    const record=item.entry;
    el("entry").textContent=record?
      "City status · "+record.status+" · record edited "+record.edit+" · base lot "+record.lot+
      (record.jobs?". Same-lot demolition filings · "+record.jobs:""):"";
    el("entry").hidden=!record;
    el("note").textContent=explain(row,item.reason);
    el("match").textContent=other?
      "Largest overlap ("+item.n+" intersecting) · BIN "+other.bin+" covers "+item.percent+
      "% of this outline. Shared ground is "+item.union+"% of their combined area."+
      (item.alternate?" Next · BIN "+item.alternate.bin+" covers "+item.alternate.percent+"% ("+item.alternate.union+"% of combined).":"")+
      (item.crop?" Outside this frame · "+item.crop+"% of the comparison.":"")+" Identity unconfirmed.":
      "No intersecting outline in this snapshot sample. Coverage is incomplete. Do not infer vacancy.";
    el("id").textContent=reviewSource(row)+" · "+row.id+(other?"\nLargest · "+other.id:"")+
      (second?"\nAlternate · "+second.id:"");
    el("width").textContent=width.toFixed(1)+" m across · North up";
    if(photos.size===years.length)el("status").textContent=mode==="held"?"Gold · disputed outline":
      mode==="current"?"Teal · 2026 BIN "+other?.bin:
      mode==="alternate"?"Teal · alternate 2026 BIN "+second?.bin:"Source imagery only";
    modes.forEach(b=>{
      b.disabled=b.dataset.trace==="current"&&!other;
      b.setAttribute("aria-pressed",String(b.dataset.trace===mode));
    });
    dialog.dataset.trace=mode;
    dialog.dataset.uid=row.id;
    for(const [i,c] of canvases.entries()){
      const year=years[i],image=photos.get(year);
      if(!image||photos.size!==years.length)continue;
      const g=c.getContext("2d",{willReadFrequently:true})!;
      g.save();
      g.clearRect(0,0,side,side);
      g.imageSmoothingQuality="high";
      g.translate(side/2-cx*scale,side/2+cy*scale);
      g.scale(scale,scale);
      g.drawImage(image,w,-n,e-w,n-s);
      g.scale(1,-1);
      const path=(ring:number[][])=>{
        const p=new Path2D();
        ring.forEach(([u,v],j)=>j?p.lineTo(u,v):p.moveTo(u,v));
        p.closePath();
        return p;
      };
      if(mode!=="clean"){
        for(const ring of area.masks?.[year]?.rings??[]){
          g.save();
          g.clip(path(ring));
          g.resetTransform();
          g.strokeStyle="#cc2363";g.lineWidth=2;
          for(let a=-side;a<side;a+=10){
            g.beginPath();g.moveTo(a,0);g.lineTo(a+side,side);g.stroke();
          }
          g.restore();
        }
      }
      if(trace){
        g.lineJoin="round";
        for(const ring of trace.parts!.flat()){
          const p=path(ring);
          g.strokeStyle="#071820";g.lineWidth=5/scale;g.stroke(p);
          g.strokeStyle=mode==="held"?"#ffcb45":"#40f4dd";g.lineWidth=2.8/scale;g.stroke(p);
        }
      }
      g.restore();
      c.dataset.frame=JSON.stringify({year,cx,cy,width,id:row.id,trace:trace?.id??null});
    }
  }
  async function openImages(){
    clear();
    const task=request=new AbortController();
    const signal=AbortSignal.any([task.signal,AbortSignal.timeout(30000)]);
    dialog.dataset.state="loading";
    el("status").textContent="Checking four mosaics…";
    el("retry").hidden=true;
    show();
    try{
      await Promise.all(years.map(async year=>{
        const data=await checkedBytes(area.images[year],signal);
        const img=await createImageBitmap(new Blob([data]),{colorSpaceConversion:"none"});
        if(signal.aborted){img.close();signal.throwIfAborted()}
        photos.set(year,img);
      }));
      if(task.signal.aborted)return;
      show();
      dialog.dataset.state="ready";
    }catch{
      if(task.signal.aborted)return;
      clear();
      dialog.dataset.state="error";
      el("status").textContent="Image check failed. All four views are withheld.";
      el("retry").hidden=false;
    }
  }
  button.onclick=()=>{
    const current=items.findIndex(r=>r.id===selected());
    if(current>=0)site.selectedIndex=current;
    mode="clean";
    dialog.showModal();
    dialog.scrollTop=0;
    void openImages();
  };
  el("retry").onclick=()=>void openImages();
  el("close").onclick=()=>dialog.close();
  dialog.onclose=clear;
  modes.forEach(b=>b.onclick=()=>{mode=b.dataset.trace!;show()});
  site.onchange=show;
  function step(i:number){site.selectedIndex=(site.selectedIndex+items.length+i)%items.length;show()}
  el("prev").onclick=()=>step(-1);
  el("next").onclick=()=>step(1);
}

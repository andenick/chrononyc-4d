import { mountArchive } from "./ArchiveShelf";
import { mountUnresolved, reviewSource } from "./Unresolved";
import {mountContext} from "./StreetContext";
import { mountCameraReview } from "./CameraReview";
import { mountMapReader } from "./MapReader";
import { mountChanges, type Changes } from "./ChangeReview";
import { mountSections } from "./SectionReview";
import type { Series } from "./SectionDrawing";
import { mountStreet } from "./StreetReview";
import type { Street } from "./StreetCamera";
import { mountGround, usableGround, type Ground } from "./GroundReview";
import { mountPrints, type Print } from "./ReviewPrints";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { checkedBytes, photograph, landmarkGeometry, type Source } from "./ReviewAssets";
import { LineSegments2 } from "three/addons/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/addons/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/addons/lines/LineMaterial.js";
import { withheld } from "./EvidenceHolds";
import { mountSurvey, validateInventory, type Inventory, type Plan } from "./Survey";
import { linkedPlan, reviewEligible, washington, plinthGeometry } from "./LinkedPlan";
import { transitions } from "./TimelineHolds";
import { limit, totals } from "./RecordCoverage";
import { label, identityNote } from "./IdentityNotes";
import { garageYears } from "./Garages";
import "./review.css";

type XY = [number,number];
type Observation = {
  id:string; name:string; kind:"building"|"historic"|"monument"|"pilot"|"proxy"|"context"; prior?:"inside"|"edge"|"outside";
  parts?:XY[][][]; point?:XY; bin?:string; bbl?:string; source:string;
  mesh?:string; mesh_sha256?:string; studies?:Array<Source & {year:number}>; height?:number; built?:number; end?:number; start?:string; stop?:string;
};
export type Area = {
  dates?:Changes;
  sections?:Series;
  street?:Street;
  ground?:Ground;
  surveyRoof?:{bin:string;ground:number;solids:Array<{height:number;name:string;parts:XY[][][]}>};
  bankPhoto?:Source;
  illustrations?:Print[];
  inventory?:Inventory; slug:string; public:false; records:Observation[]; box:[number,number,number,number];
  prior_box?:[number,number,number,number];
  masks?:Record<number,{rings:XY[][];affected:string[]}>;
  images:Record<number,{original_window_rmse?:number;path:string;sha256:string;rmse?:number;excluded?:number}>;
};
const locations:Record<string, [string,string,string,string]> = {
  charlotte_st:["Bronx","Charlotte Street","1565","Three proxy states share an address with BIN 2010282. The proxy gap from Sep 1980 through Feb 1984 is unmodeled. 414 dossiers are outside the tile selection."],
  eastern_pkwy:["Brooklyn","Eastern Parkway","3347227","Check both Arch piers against their bases. The displaced shadow cannot establish their position. 101 dossiers are outside the tile selection."],
  union_square:["Manhattan","Union Square","1017788","Compare the park paths and southern plaza across the 1930s. Current monument points cannot establish earlier placements."],
  astoria_33_31:["Queens","33rd St & 31st Ave","4008898","Verify corner returns and entrances independently. A billing address alone cannot locate a door. The elevated train runs along 31st Street."],
};
const annex="separate_3029669";
const corners:Record<string,string> = {
  "4008898":"33-02 31 Ave · 31-05 and 31-07 33 St",
  "4009053":"33-01 31 Ave · 30-95 33 St",
  "4008438":"31-04 33 St · 32-18 31 Ave",
  "4430932":"32-17 31 Ave. The 30-98 33 St point has status 4, meaning unresolved. The 30-94 address belongs to BIN 4430931",
  "4430931":"30-94 33 St · same lot as BIN 4430932",
  "1078690":"19 E 16 St and 31 Union Sq",
  "1078701":"21 E 16 St and 31 Union Sq W (AddressPoint 1061103)",
};
const dom = <T extends HTMLElement = HTMLElement>(id:string) => document.getElementById(id) as T;
const years = [1924,1947,1951,1996,2024];

// Distinguish pilot validity intervals from city year fields. The latter only
// filter a what-if layer. Demolition and construction years are ambiguous.
// Curated pairs select observations, never enable disputed geometry or infer
// a structure's presence from one publication date.
const cases:Record<string,[string,string,number[],string][]>={
  charlotte_st:[
    ["2009865","P.S. 61",[1924,1951],"Record and Guide, 1919, p. 300. Plan 470 proposes five stories. Compare roof edges. Neither the proposal nor a roof match establishes completion."],
    ["2117970","Bristow & Jennings",[1996,2024],"Compare a roof with open courts. The disputed building stays hidden. The change date is unknown."],
  ],
  eastern_pkwy:[
    ["3347227","Memorial Arch",[1924,2024],"Compare the pier bases. The shadow is displaced. For a schematic chronology, open 3D and choose a milestone."],
    ["3029665","Central Library",[1924,1951],"Compare the site before and after the 1941 opening. The portal study has an estimated width."],
  ],
  union_square:[
    ["1017788","20 Union Square",[1951,1996],"LPC LP-1945, pp. 4–5. The rear extension dates to 1955. We hide the modern footprint through that year."],
  ],
  astoria_33_31:[
    ["4008898","33-02 31st Avenue",[1924,1951],"A 1924 construction field leaves the flight date unresolved. The outline is withheld for that year."],
    ["4009053","Across 31st Avenue",[1947,2024],"DCP plan CP 417, adopted 1943 and effective 1947. Center grade 39.7 at 33rd Street on a local datum. Surface elevation unverified."],
  ],
};
function validScene(d:Area,slug:string){
  const pair=(p:XY)=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
  const box=(b:Area["box"])=>Array.isArray(b)&&b.length===4&&b.every(Number.isFinite)&&b[2]>b[0]&&b[3]>b[1];
  return d.public===false && (!d.ground||usableGround(d.ground)) && (!d.inventory||validateInventory(d.inventory)) && d.slug===slug && box(d.box) && (!d.prior_box||box(d.prior_box)) &&
    Array.isArray(d.records) && d.records.length>0 && d.records.every(r=>
      typeof r.id==="string"&&typeof r.name==="string"&&(r.point?pair(r.point):
      !!r.parts?.length&&r.parts.every(poly=>poly.length&&poly.every(ring=>ring.length>=3&&ring.every(pair)))) &&
      (!r.studies||Array.isArray(r.studies))) &&
    years.every(y=>typeof d.images[y].path==="string"&&/^[0-9a-f]{64}$/.test(d.images[y].sha256));
}

export async function startReview(slug:string, embedded?:Area, compact=false, revision?:string, archive?:string) {
  const isolated=slug===annex;
  if (!isolated && !Object.hasOwn(locations,slug)) throw Error("Unknown review area");
  let data:Area;
  try {
    const path="review/"+slug+"/scene.json";
    data=embedded ?? (compact ? JSON.parse(new TextDecoder().decode(
      await checkedBytes({path,sha256:revision!},AbortSignal.timeout(20000))
    )) : await fetch("./"+path,{
      cache:"no-cache",signal:AbortSignal.timeout(20000),redirect:"error"
    }).then(response=>{
      if(!response.ok)throw Error("Missing scene");
      return response.json();
    }));
    if(!validScene(data,slug))throw Error("Invalid area");
    if(data.inventory){
      const {total,other,held}=data.inventory;
      const ids=[...data.records,...other].map(r=>r.id);
      if(new Set(ids).size!==ids.length || total!==ids.length+held+Number(slug==="eastern_pkwy"))
        throw Error("Inventory mismatch");
    }
  } catch {
    document.body.innerHTML='<main class="review"><section id="recovery"><h1>Study area unavailable</h1><p id="load-error" role="alert">The area record could not be verified. Check the local files or try again.</p><button id="retry">Retry</button> <a href="?review=union_square">Union Square</a> · <a href="?review=charlotte_st">Charlotte Street</a></section></main>';
    dom("retry").onclick=()=>{void startReview(slug,embedded,compact,revision,archive)};
    return;
  }
  const evidence:Record<string,string>={
    charlotte_st:"NYC Address Points and PLUTO tie 1565 to BIN 2010282. Earlier proxy centers are over 100 m away. The 1985 ACRIS agreement covers 80 lots. HUD’s example at 1505 Boston Road is outside that list.",
    eastern_pkwy:"NYC Parks lists the Arch dedication in 1892 and the Quadriga in 1898. The plaza model combines phases. Belcher Hyde plates 23–24 also show a pre-Bailey fountain and a separate reservoir. The 1867 Water Works report, pp. 45–47, gives a 20 ft reservoir depth.",
    union_square:"The New York Times, 6 Sep 1882, places the labor procession review at the plaza cottage. LPC LP-1537 dates the Bank of the Metropolis to 1902–03. Two roof records share its lot. The separate Savings Bank at 20 Union Square was extended in 1955.",
    astoria_33_31:"Address Points 11224 and 11225 distinguish two structures on lot 4006160072. Search that BBL and compare their returns. An address point cannot establish a historic doorway. DOT dates the corridor project end to September 23, 2025.",
  };
  evidence[annex]="PLUTO lists 35 Washington Avenue for lot 3011830051. AddressPoint lists 35 Empire Boulevard inside the same footprint. Both observations are retained.";
  const [borough,name,example,question]=isolated?
    ["Brooklyn","Empire Boulevard","3029669","Separate site · investigate the two street labels. Only a modern outline is available. No historic use or height is inferred."]:locations[slug];
  const expanded=!!data.prior_box;
  const examples:Record<string,[string,string,string]> = {
    charlotte_st:["bldg_bx_b2966_2010278","1500 Boston Rd",
      "The Real Estate Record lists this address in May 1920. The model starts in 1933. The earlier building’s shape is unknown."],
    eastern_pkwy:["bldg_bk_gap_mckim_columns_1901","Columns & pavilions",
      "Laser returns from 2013–14 and 2017 are more scattered on the west. Tree cover complicates the comparison. The pavilion outlines remain disputed."],
    union_square:["6rrm-vxj9-1676-0","George Washington",
      "Photographs published by the Shepps in 1894 show Washington at the southeast and Lincoln at the southwest. Their move dates are unresolved."],
    astoria_33_31:["5zhs-2jue-212751-0","33-02 31st Ave",
      "In the 1924 aerial, a pale strip runs about 10 m east of the modern road center. It crosses this footprint. The curb position is uncertain."]
  };
  const clockCase=data.records.find(r=>r.id===examples[slug]?.[0]);
  const added=data.records.filter(r=>r.prior && r.prior!=="inside");
  const isPilot=slug==="charlotte_st" || slug==="eastern_pkwy";
  const daylight=embedded&&!isolated&&document.body.dataset.paired==="solar";
  const forest=embedded&&!isolated&&document.body.dataset.paired==="trees";
  const surveys=embedded&&!isolated&&document.body.dataset.paired==="survey";
  const paired=embedded&&document.body.dataset.paired==="true";
  document.title=name+" · ChronoNYC 4D";
  document.body.innerHTML=`
    <main class="review">
      <header><a href="${embedded?"#union_square":"./"}" class="wordmark">ChronoNYC <b>4D</b></a>
      <nav aria-label="Study area">${Object.entries(locations).map(([key,[,n]])=>
        `<a href="${embedded?"#":"?review="}${key}" ${(isolated?"eastern_pkwy":slug)===key?'aria-current="page"':""}>${n}</a>`).join("")}</nav></header>
      <div class="work">
        <section id="stage" aria-label="Historical comparison">
          <canvas id="review-scene" aria-label="3D review. Select an address in the list for keyboard access."></canvas>
          <div class="caption"><strong id="vintage"></strong><span id="view-label"></span></div>
          <div class="compass" id="north">N ↑</div>
          <div id="progress" role="status" hidden>Checking reference…</div>
          <div id="context-loss" role="alert" hidden>Graphics paused. Your view will return when the browser restores graphics. Reload if this persists.</div>
          <div id="failure" hidden><span id="load-error" role="alert"></span> <button id="retry">Retry</button></div>
          <div class="tools"><button id="plan">Plan</button><button id="orbit">3D</button>
          <button id="closer" aria-label="Zoom in">+</button><button id="farther" aria-label="Zoom out">−</button><button id="reset">Fit</button></div>
        </section>
        <aside>
          <small>${borough} &nbsp; / &nbsp; Private R1</small>
          <h1>${name}</h1>
          <div id="dates" aria-label="Mosaic year or USGS map edition">${years.map(y=>`<button data-year="${y}">${y===1947?"Map":y}</button>`).join("")}</div>
          ${clockCase?`<section id="clock" aria-label="Compare record dates">
            <strong>${examples[slug][1]}</strong>
            <div class="pair"><button id="then"></button><button id="now">2026 records</button></div>
            <p role="status" id="clock-note"></p>
            <p id="clock-evidence">${examples[slug][2]}</p>
          </section>`:""}
          ${isolated?"":'<button id="open-pair">Compare map &amp; 3D</button><section id="paired-panel" hidden></section>'}
        ${data.inventory&&!isolated?'<button id="open-unresolved">Inspect withheld outlines</button>':""}
          ${data.dates&&!isolated?'<button id="open-changes">Compare construction dates</button>':""}
          ${data.sections&&!isolated?'<button id="open-sections">Compare site sections</button>':""}
          ${data.street&&!isolated?'<button id="open-street">Compare street views</button>':""}
          ${data.street&&!isolated?'<button id="open-camera">Inspect 3D camera views</button>':""}
          ${data.street&&!isolated?'<button id="open-context">Check street sightlines</button>':""}
          ${data.ground&&!isolated?'<button id="open-ground">Inspect aerial alignment</button>':""}
          ${paired?'<p><a id="native" href="./Native.html">Inspect original pixels ↗</a></p>':""}
          ${daylight?'<p><a id="light" href="./Light.html?paired=1#'+slug+'">Explore sunlight and seasons ↗</a></p>':""}
          ${forest?'<p><a id="trees" href="./Trees.html?paired=1#'+slug+'">Inspect street tree censuses ↗</a></p>':""}
          ${surveys?'<p><a id="surveys" href="./Surveys.html?paired=1#'+slug+'">Compare the 1888–89 survey ↗</a></p>':""}
          <p id="source-note"></p><label for="layer">Compare with</label>
          <select id="layer"><option value="photo">Aerial only</option><option value="outline">Footprint outlines</option>${isolated?"":'<option value="mass">3D massing</option>'}${expanded?'<option value="audit">Coverage and scan gaps</option>':""}${data.inventory?'<option value="inventory">Modern records</option>':""}<option value="swipe">Swipe against 2024</option></select>
          <section id="extra" hidden>
            <p id="extra-count"></p>
            <label for="extra-kind">Record type</label>
            <select id="extra-kind"><option value="">All types</option></select>
            <label for="extra-search">Find an excluded record</label>
            <input type="search" id="extra-search" placeholder="Address, BIN or source ID">
            <select id="extra-list" aria-label="Matching inventory records"></select>
            <button id="example">Return to example</button>
            <p id="extra-note" aria-live="polite" tabindex="-1"></p>
          </section>
          <div id="audit" hidden>
            <strong id="audit-title"></strong><p id="audit-note"></p>
            <div class="pair"><button id="cycle">Next edge record</button><button id="damaged">Next scan gap</button></div>
          </div>
          <div id="studies" hidden>
            <label><input id="phase" type="checkbox"> Compare landmark studies</label>
            <div class="milestones">${[1892,1898,1900,1901,1941].map(y=>`<button value="${y}">${y}</button>`).join("")}</div>
            <p id="phase-note"></p>
          </div>
          <div id="model-year"><label for="study-date">Record filter · independent of photo</label>
          <input id="study-date" type="date" min="1800-01-01" max="2026-12-31" value="2026-12-26" aria-describedby="date-error">
          <div role="status" id="date-error"></div>
          <div class="pair"><button id="match-year">Source year</button><button id="latest">Dec 26, 2026</button></div>
          <label id="held-row"><input id="held" type="checkbox"> Include disputed geometry</label>
          <details id="counts"><summary>Where are the records?</summary><p id="tally"></p></details></div>
          <div id="swipe-row" hidden><label for="split">Left image share · 2024 on right</label>
          <input type="range" min="0" max="100" value="50" id="split"></div>
          <p class="notice" id="notice" aria-live="polite"></p>
          <div id="lookup"><label for="find">Find a name, address, BIN or BBL</label>
          <input id="find" type="search" placeholder="Try ${example}" autocomplete="off">
          <select id="choices" aria-label="Matching observations"></select>
          <div id="record" tabindex="-1" role="region" aria-label="Selected observation" aria-live="polite"></div></div>
          ${expanded && (slug==="eastern_pkwy"||isolated)?`<a class="subarea" href="${embedded?"#":"?review="}${isolated?"eastern_pkwy":annex}">${isolated?"← Back to Eastern Parkway":"Separate case · BIN 3029669 →"}</a>`:""}
          ${data.inventory?`<details open id="fixed-plans"><summary>Compare at a fixed scale</summary>
            <div id="plan-list" class="pair"></div><p id="plan-status"></p>
          </details>`:""}
          ${cases[slug]?`<details open id="cases"><summary>Study a change</summary>${cases[slug].map(([bin,title,dates,note])=>
            `<h3>${title}</h3><div class="pair">${dates.map(y=>`<button data-case="${bin}" value="${y}" aria-label="${title}, ${y}">${y===1947?"1947 map":y}</button>`).join("")}</div><p>${note}</p>`).join("")}</details>`:""}
          <details open><summary>What to check</summary><p>${question}</p><p>${evidence[slug]}</p></details>
          ${isPilot&&!embedded&&!compact?`<a href="?pilot=${slug}">Open detailed pilot →</a>`:""}
          <a id="map-link" href="?reader=1${embedded?"#":"&review="}${slug}">Open lightweight 2D map →</a>
          <footer>USGS · 1947 sheets, 1:24,000. NYC Office of Technology and Innovation · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a> · Cropped and projected for comparison. Native grid, ground checks pending. Colors identify record types.</footer>
        </aside>
      </div>
    </main>`;
  const canvas=dom<HTMLCanvasElement>("review-scene"), stage=dom("stage");
  const requested=new URL(location.href).searchParams.get("reader")==="1";
  let context:WebGL2RenderingContext|null=null;
  if(!requested){
    try { context=canvas.getContext("webgl2",{antialias:true,alpha:false}) } catch { /* use 2D */ }
  }
  if(!context){
    mountMapReader(data,locations,years,!!embedded,requested,name,question,evidence[slug]);
    if(archive)mountArchive(slug,archive,"m-source");
    return;
  }
  let pier:Source|undefined;
  if(archive)mountArchive(slug,archive,"dates",togglePiers);
  function togglePiers(source:Source){
    if(pier){pier=undefined;rebuild();return}
    pier=source;
    if(layer.value==="mass"&&phase.checked&&!pair?.shown&&date.value==="1892-12-31"&&selected?.bin==="3347227"){
      rebuild();
      return;
    }
    releasePair();
    phase.checked=true;
    date.value="1892-12-31";
    layer.value="mass";
    focusRecord("3347227");
  }
  const narrow=matchMedia("(max-width:830px)");
  let reveal:string|undefined;
  function showRecord(){
    const target=reveal;
    reveal=undefined;
    if(!target||!narrow.matches)return;
    const record=dom(target);
    if(!record.getClientRects().length)return;
    record.focus({preventScroll:true});
    // The date strip can wrap under text zoom. Measure its actual footprint
    // instead of assuming it takes up a fixed part of the viewport.
    const strip=dom("dates");
    const sticky=getComputedStyle(strip).position==="sticky";
    const inset=sticky?dom("stage").offsetHeight+strip.offsetHeight:0;
    window.scrollBy(0,record.getBoundingClientRect().top-inset-10);
  }
  // A later focus choice takes precedence over a delayed load.
  document.addEventListener("focusin",()=>{reveal=undefined});
  // Chromium can move backward into an offscreen date subfield without
  // honoring scroll-margin. Reserve both sticky rows for keyboard focus.
  document.querySelector(".review aside")!.addEventListener("focusin", event => {
    const target = event.target;
    if (!(target instanceof HTMLElement) || target.closest("#dates")) return;
    requestAnimationFrame(() => {
      const strip = dom("dates");
      if(target!==document.activeElement)return;
      if(document.querySelector(".review.linked") && narrow.matches && getComputedStyle(dom("stage")).position==="sticky"){
        const top=dom("stage").getBoundingClientRect().bottom+6;
        if(target.closest("#pair-steps,#pair-subjects")){
          const upper=dom("locator").getBoundingClientRect().top;
          const lower=dom("pair-steps").getBoundingClientRect().bottom;
          // Keep the selected outline and its time controls together.
          window.scrollBy(0,Math.max(upper-top,lower-innerHeight+5));
        }else{
          const bounds=target.getBoundingClientRect();
          if(bounds.top<top)window.scrollBy(0,bounds.top-top);
        }
        return;
      }
      if(getComputedStyle(strip).position !== "sticky")return;
      const clearance = strip.getBoundingClientRect().bottom + 8;
      const rect=target.getBoundingClientRect();
      if(rect.top<clearance)window.scrollBy(0,rect.top-clearance);
      else if(rect.bottom>innerHeight-6 && rect.height<innerHeight-clearance-6)
        window.scrollBy(0,rect.bottom-innerHeight+6);
    });
  });
  if(isolated)dom("orbit").hidden=true;
  const renderer=new THREE.WebGLRenderer({canvas,context,antialias:true,alpha:false});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  const scene=new THREE.Scene();
  scene.background=new THREE.Color("#12202b");
  const camera=new THREE.OrthographicCamera(-1,1,1,-1,1,4000);
  camera.up.set(0,0,1);
  camera.position.set(0,-.01,1400);
  const controls=new OrbitControls(camera,canvas);
  controls.maxPolarAngle=Math.PI*.46;
  controls.screenSpacePanning=false;
  controls.minZoom=.6; controls.maxZoom=30;
  const [w,s,e,n]=data.box, cx=(w+e)/2, cy=(n+s)/2;
  const center=new THREE.Vector3(cx,cy,0);
  const photo=new THREE.Mesh(new THREE.PlaneGeometry(e-w,n-s),new THREE.MeshBasicMaterial());
  photo.position.set(cx,cy,0);
  scene.add(photo);
  const sun=new THREE.DirectionalLight(0xfff8e0,2.05);
  sun.position.set(-.5,-.8,1);
  scene.add(sun,new THREE.HemisphereLight(0xffffff,0xa6bed2,1.6));
  const layer=dom<HTMLSelectElement>("layer"), date=dom<HTMLInputElement>("study-date");
  const split=dom<HTMLInputElement>("split"), find=dom<HTMLInputElement>("find"), choices=dom<HTMLSelectElement>("choices");
  let appliedDate=date.value;
  const initial=Number(location.hash.split("/")[1]);
  let year=paired&&years.includes(initial)?initial:1924, selected:Observation|undefined;
  const textures=new Map<number,THREE.Texture>();
  const meshes=new Map<string,THREE.BufferGeometry>();
  const landmark=new Map<string,THREE.BufferGeometry>();
  const phase=dom<HTMLInputElement>("phase");
  const hasStudies=data.records.some(r=>r.studies?.length);
  const studyFor=(r:Observation)=>phase.checked || (r.bin==="3347227" && date.value<"1902") ?
    r.studies?.filter(x=>x.year<=Number(date.value.slice(0,4))).at(-1):undefined;
  let request:AbortController|undefined;
  let pending=false;
  const held=dom<HTMLInputElement>("held");
  dom("held-row").hidden=!isPilot;
  const damaged=()=>data.masks?.[year]?.affected??[];
  const admitted=(r:Observation)=>layer.value==="audit"?
    (r.prior!=="inside" || damaged().includes(r.id)):
    reviewEligible(r,date.value) && (isolated || held.checked || !withheld.has(r.id));
  let frameCenter:XY=[cx,cy];
  let frozen=false;
  const pair=isolated?null:linkedPlan<Observation>(data, r=>selectHit(r),iso=>{
    date.value=iso;rebuild();
  });
  function releasePair(){
    if(!pair?.shown)return;
    pair.toggle(false);
    delete canvas.dataset.camera;
    frozen=false;
  }
  const overlays=new THREE.Group();
  scene.add(overlays);
  // Use screen-space strokes over plan views only. A transparent silhouette
  // drawn over a nearer wall would misidentify a building in an oblique view.
  const strokes=[new LineMaterial({color:0x132431,linewidth:5,transparent:true,depthWrite:false}),
                 new LineMaterial({color:0xff7229,linewidth:2.5,transparent:true,depthWrite:false})];
  const damageInk=new THREE.MeshBasicMaterial({color:0xff2876,transparent:true,opacity:.52,depthWrite:false});
  const limitInk=new THREE.LineBasicMaterial({color:0x61eeff,depthTest:false});
  function auditMarks(show:boolean){
    for(const child of overlays.children) (child as THREE.Mesh).geometry.dispose();
    overlays.clear();
    if(!show)return;
    if(!isolated && data.prior_box){
      const [a,b,c,d]=data.prior_box;
      const frame=[[a,b],[a,d],[c,d],[c,b]].map(([x,y])=>new THREE.Vector3(x,y,.04));
      overlays.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(frame),limitInk));
    }
    for(const ring of data.masks?.[year]?.rings??[]){
      const shape=new THREE.Shape(ring.map(([x,y])=>new THREE.Vector2(x,y)));
      const mask=new THREE.Mesh(new THREE.ShapeGeometry(shape),damageInk);
      mask.position.z=.02;
      overlays.add(mask);
    }
  }
  const bodies=new THREE.Group();
  scene.add(bodies);
  const targets=new Map<number,Observation>();
  const flatMaterial=new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:THREE.DoubleSide});
  const clay=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide,flatShading:true});
  const ink=new THREE.LineBasicMaterial({vertexColors:true,depthTest:true,transparent:true,opacity:.93});
  let groundNote:{year:number;label:string}|undefined;
  let previousMode="plan";
  let locked:Plan|undefined;
  function freePlan(){
    if(!locked)return;
    locked=undefined;
    survey?.mark();
    delete canvas.dataset.pose;
  }
  let enteringInventory=false;
  const survey=data.inventory?mountSurvey(data.inventory,data.records.length,plan=>{
    layer.value="photo";
    selected=undefined;
    choices.value="";
    phase.checked=held.checked=false;
    controls.target.set(...plan.center,0);
    view("plan");
    locked=plan;
    survey?.mark(plan);
    camera.position.set(plan.center[0]-.001*Math.sin(plan.north),plan.center[1]-.001*Math.cos(plan.north),1400);
    controls.update();
    fit();
    rebuild();
  },item=>{
    if(narrow.matches)reveal=enteringInventory?"layer":"extra-note";
    const pts=item.paths.flat().map(p=>new THREE.Vector2(...p));
    view("plan",true);
    if(pts.length){
      const bounds=new THREE.Box2().setFromPoints(pts);
      const size=bounds.getSize(new THREE.Vector2());
      const p=bounds.getCenter(new THREE.Vector2());
      controls.target.set(p.x,p.y,0);
      camera.zoom=Math.min(16,(camera.right-camera.left)/Math.max(size.x*1.6,55),
        (camera.top-camera.bottom)/Math.max(size.y*1.85,55));
      camera.updateProjectionMatrix();
      view("plan");
    }
    rebuild();
  }):undefined;
  survey?.mark();
  controls.addEventListener("start",()=>{
    if(groundNote){
      groundNote=undefined;
      if(!lost&&!pending)dom("view-label").textContent="Aerial mosaic · "+date.value+" records";
    }
    freePlan();frozen=false;
  });
  let lost=false;
  function draw(){
    if(lost)return;
    const {clientWidth:width,clientHeight:height}=canvas;
    // Measure the wipe on the visible mosaic, excluding letterbox margins.
    camera.updateMatrixWorld();
    if(pair?.shown||data.ground)canvas.dataset.camera=JSON.stringify({xyz:camera.position.toArray(),quaternion:camera.quaternion.toArray(),
      projection:camera.projectionMatrix.toArray(),target:controls.target.toArray()});
    const px=(east:number)=>new THREE.Vector3(east,cy,0).project(camera).x*width/2+width/2;
    const left=THREE.MathUtils.clamp(px(w),0,width);
    const right=THREE.MathUtils.clamp(px(e),0,width);
    const x=Math.round(left+(right-left)*Number(split.value)/100);
    canvas.dataset.wipe=[left,x,right].map(Math.round).join(",");
    const current=textures.get(year);
    const wipe=layer.value==="swipe";
    photo.visible=!pending && !!current && (!wipe || textures.has(2024));
    if(photo.visible)photo.material.map=current!;
    renderer.info.autoReset=false;
    renderer.info.reset();
    renderer.render(scene,camera);
    if(wipe && photo.visible){
      renderer.setScissor(x,0,width-x,height);
      renderer.setScissorTest(true);
      photo.material.map=textures.get(2024)!;
      renderer.render(scene,camera);
      renderer.setScissorTest(false);
    }
    if(locked)canvas.dataset.pose=JSON.stringify({...locked,xyz:camera.position.toArray(),
      quaternion:camera.quaternion.toArray(),near:camera.near,far:camera.far,
      projection:camera.projectionMatrix.toArray(),css:[width,height],pixels:[canvas.width,canvas.height],
      dpr:renderer.getPixelRatio(),origin:"local scene metres",distortion:"none",crop:"full canvas"});
    canvas.dataset.draws=String(renderer.info.render.calls);
    dom("north").style.transform="rotate("+controls.getAzimuthalAngle()+"rad)";
  }
  controls.addEventListener("change",draw);
  function fit(){
    const width=canvas.clientWidth,height=canvas.clientHeight;
    if(!width||!height)return;
    const scale=Math.max((e-w)/width,(n-s)/height)*1.06;
    camera.left= -width*scale/2; camera.right=-camera.left;
    if(locked)camera.zoom=width*scale/locked.span;
    camera.top=height*scale/2; camera.bottom=-camera.top;
    if(frozen&&pair?.shown)camera.zoom=Math.min(30,Math.max(.6,Math.min(width,height)*scale/pair.site.span));
    camera.updateProjectionMatrix();
    if(lost)return;
    renderer.setSize(width,height,false);
    draw();
  }
  function view(mode:string,home=false){
    freePlan();
    groundNote=undefined;
    previousMode=mode;
    frozen=false;
    if(home){
      controls.target.copy(center);
      // Keep the old frame and scan bands clear of floating tools at Fit.
      camera.zoom=layer.value==="audit"?Math.max(.6,1-150/canvas.clientHeight):1;
      camera.updateProjectionMatrix();
    }
    controls.enableRotate=mode==="orbit";
    controls.mouseButtons.LEFT=mode==="orbit"?THREE.MOUSE.ROTATE:THREE.MOUSE.PAN;
    controls.touches.ONE=mode==="orbit"?THREE.TOUCH.ROTATE:THREE.TOUCH.PAN;
    const offset=new THREE.Vector3(420,-940,890);
    // For a selected perimeter building, start on the unobstructed park side.
    // The geometry of foreground buildings still occludes the target on rotation.
    if(slug==="union_square" && !home && selected && controls.target.length()>10){
      offset.set(-controls.target.x,-controls.target.y,0).setLength(940);
      offset.z=1050;
    }
    if(!home && phase.checked && selected?.bin==="3029665")offset.set(-820,520,480);
    if(!home && phase.checked && selected?.bin==="3347227")offset.set(-90,-960,340);
    camera.position.copy(controls.target).add(mode==="orbit"?offset:new THREE.Vector3(0,-.001,1400));
    controls.update();
    for(const id of ["plan","orbit"]) dom(id).setAttribute("aria-pressed",String(id===mode));
    draw();
  }

  // One non-indexed mesh and one edge batch. Preserve all courtyard rings
  // and multipart identities. Flat polygons double as hit targets in plan.
  function rebuild(){
    const invalid=!date.value||!date.validity.valid;
    if(invalid)date.value=appliedDate;
    dom("date-error").textContent=invalid?"Invalid date. Kept "+appliedDate+".":"";
    appliedDate=date.value;
    canvas.dataset.pier="off";
    if(!phase.checked||layer.value!=="mass"||date.value!=="1892-12-31"||selected?.bin!=="3347227"||pair?.shown) pier=undefined;
    if(pair?.shown&&layer.value!=="mass")releasePair();
    stage.classList.toggle("outline",layer.value==="outline");
    stage.classList.toggle("detail",layer.value==="inventory" || (layer.value==="mass"&&phase.checked&&!pair?.shown));
    stage.classList.toggle("inventory",layer.value==="inventory");
    if(paired)dom<HTMLAnchorElement>("native").href="./Native.html?paired=1#"+slug+"/"+year;
    for(const el of document.querySelectorAll<HTMLElement>("[data-year]"))el.setAttribute("aria-pressed",String(Number(el.dataset.year)===year));
    request?.abort();
    if(lost){
      dom("vintage").textContent=String(year);
      return;
    }
    const controller=request=new AbortController();
    const signal=AbortSignal.any([controller.signal,AbortSignal.timeout(20000)]);
    const required=layer.value==="swipe"?[year,2024]:[year];
    const active=layer.value==="mass"?data.records.filter(r=>r.mesh&&admitted(r)):[];
    const needed=active.map(r=>{
      const variant=studyFor(r);
      // Never let the composite stand in for a missing Arch phase.
      if(r.bin==="3347227"&&(phase.checked||date.value<"1902")){
        const target=[1892,1898,1900,1901].filter(y=>String(y)<=date.value.slice(0,4)).at(-1);
        if(!variant||variant.year!==target)return {id:r.id,source:null};
      }
      if(pier&&r.bin==="3347227"&&variant?.year===1892)return {id:r.id,source:pier};
      return {id:r.id,source:variant??{path:r.mesh!,sha256:r.mesh_sha256!}};
    });
    const jobs:Promise<void>[]=[];
    for(const y of required) {
      if(textures.has(y))continue;
      jobs.push(photograph(data.images[y],signal,renderer.capabilities.getMaxAnisotropy()).then(tex=>{
        if(signal.aborted)tex.dispose();
        else textures.set(y,tex);
      }));
    }
    for(const {source} of needed){
      if(!source||meshes.has(source.sha256))continue;
      jobs.push(landmarkGeometry(source,signal).then(geo=>{
        if(signal.aborted)geo.dispose();
        else meshes.set(source.sha256,geo);
      }));
    }
    const end=()=>{
      if(controller.signal.aborted)return;
      pending=false;
      // Bound texture residency to two decoded images after each switch.
      for(const y of textures.keys())if(!required.includes(y)&&textures.size>2){
        textures.get(y)!.dispose();
        textures.delete(y);
      }
      landmark.clear();
      for(const {id,source} of needed){
        if(!source)continue;
        const geo=meshes.get(source.sha256);
        if(geo)landmark.set(id,geo);
        if(geo&&source===pier)canvas.dataset.pier="estimated";
      }
      const missing=required.filter(y=>!textures.has(y));
      const unavailable=needed.length-landmark.size;
      const issue=[
        missing.length?"Reference "+missing.join(" and ")+" unavailable or unverified. Image hidden.":"",
        unavailable?unavailable+" landmark model(s) unavailable. Missing geometry withheld.":""
      ].filter(Boolean).join(" ");
      dom("progress").hidden=true;
      dom("load-error").textContent=issue;
      dom("failure").hidden=!issue;
      canvas.dataset.displayedYear=missing.length?"":String(year);
      canvas.dataset.meshCount=String(landmark.size);
      canvas.dataset.state=issue?"error":"ready";
      stage.setAttribute("aria-busy","false");
      bodies.visible=overlays.visible=true;
      compose();
      showRecord();
      canvas.dataset.area=slug;
    };
    if(!jobs.length){end();return}
    pending=true;
    pair?.clear();
    canvas.dataset.selectedId=canvas.dataset.selection="";
    for(const b of document.querySelectorAll("[data-case],.milestones button"))b.setAttribute("aria-pressed","false");
    targets.clear();
    bodies.visible=overlays.visible=false;
    dom("failure").hidden=true;
    dom("progress").hidden=false;
    dom("vintage").textContent=String(year);
    dom("view-label").textContent="Waiting for reference";
    dom("source-note").textContent="";
    dom("notice").textContent="Checking the requested layer…";
    dom("record").textContent="";
    canvas.dataset.displayedYear="";
    canvas.dataset.meshCount="0";
    canvas.dataset.state="loading";
    stage.setAttribute("aria-busy","true");
    draw();
    void Promise.allSettled(jobs).then(end);
  }
  dom("retry").onclick=rebuild;
  function compose(){
    for(const child of bodies.children) (child as THREE.Mesh).geometry.dispose();
    bodies.clear();
    targets.clear();
    const mass=layer.value==="mass";
    const linked=!!pair?.shown;
    const audit=layer.value==="audit";
    const compare=mass||layer.value==="outline"||audit;
    auditMarks(audit);
    const rows=compare?data.records.filter(r=>admitted(r)&&(!mass||!r.mesh||landmark.has(r.id))):[];
    dom("studies").hidden=!mass||!hasStudies;
    if(hasStudies&&mass){
      const phases=rows.flatMap(r=>{
        const variant=studyFor(r);
        return variant?[variant.year===1941?"Library · 1941 portal study":"Arch · "+variant.year+" study"]:[];
      });
      dom("phase-note").textContent=phase.checked||phases.length?
        (phases.join(" / ")||"No study visible for this date.")+" · Milestones only. Sculptures are schematic."+
          (rows.some(r=>studyFor(r)?.year===1941)?" Library portal width estimated. The outline may include later additions.":""):
        "Original models combine phases. Choose a milestone to inspect a schematic variant.";
      for(const b of document.querySelectorAll<HTMLButtonElement>(".milestones button"))
        b.setAttribute("aria-pressed",String(phase.checked && date.value.slice(0,4)===b.value));
    }
    const pieces:THREE.BufferGeometry[]=[];
    const points:number[]=[], colors:number[]=[], focus:number[]=[];
    const extra=layer.value==="inventory";
    survey?.show(extra);
    if(extra&&survey)for(const path of survey.selected().paths)
      for(let i=1;i<path.length;i++)focus.push(...path[i-1],.15,...path[i],.15);
    let face=0;
    for(const r of rows) {
      const hue=!linked&&mass&&phase.checked&&r===selected&&studyFor(r)?"#dcc6a4":r===selected?"#ff5621":audit?(damaged().includes(r.id)?"#fff4ff":"#ffbf4d"):withheld.has(r.id)?"#f476b8":r.kind==="historic"?"#f9bc55":r.point?"#f9bc55":mass?"#c6dcd7":"#52f9e9";
      const color=new THREE.Color(hue);
      const depth=mass && r.height?r.height:0;
      const studyBase=linked&&washington(r);
      const marker=r.point && Array.from({length:25},(_,i):XY=>[r.point![0]+3*Math.cos(i*Math.PI/12),r.point![1]+3*Math.sin(i*Math.PI/12)]);
      for(const poly of r.parts??(marker?[[marker]]:[])){
        const [outer,...holes]=poly.map(ring=>ring.map(([x,y])=>new THREE.Vector2(x,y)));
        const shape=new THREE.Shape(outer);
        shape.holes.push(...holes.map(ring=>new THREE.Path(ring)));
        if(mass && landmark.has(r.id) && poly!==r.parts?.[0])continue;
        const raw=studyBase?mergeGeometries(plinthGeometry(r)):mass && landmark.has(r.id)?landmark.get(r.id)!.clone():depth?new THREE.ExtrudeGeometry(shape,{depth,bevelEnabled:false}):new THREE.ShapeGeometry(shape);
        const geo=raw.index?raw.toNonIndexed():raw;
        if(raw!==geo)raw.dispose();
        geo.translate(0,0,.08);
        const count=geo.getAttribute("position").count;
        const tint=new THREE.BufferAttribute(new Float32Array(count*3),3);
        for(let i=0;i<count;i++)tint.setXYZ(i,color.r,color.g,color.b);
        geo.setAttribute("color",tint);
        for(let f=0;f<count/3;f++)targets.set(face++,r);
        pieces.push(geo);
        if(!studyBase&&(!mass||!depth)){
          for(const ring of poly)for(let i=1;i<ring.length;i++){
            if(!mass&&r===selected){
              focus.push(...ring[i-1],.15,...ring[i],.15);
              continue;
            }
            points.push(...ring[i-1],depth+.14,...ring[i],depth+.14);
            colors.push(color.r,color.g,color.b,color.r,color.g,color.b);
          }
        }
      }
    }
    if(pieces.length){
      const merged=mergeGeometries(pieces);
      pieces.forEach(p=>p.dispose());
      bodies.add(new THREE.Mesh(merged,mass?clay:flatMaterial));
    }
    if(points.length){
      const lines=new THREE.BufferGeometry();
      lines.setAttribute("position",new THREE.Float32BufferAttribute(points,3));
      lines.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));
      bodies.add(new THREE.LineSegments(lines,ink));
    }
    if(focus.length)strokes.forEach((material,i)=>{
      const line=new LineSegments2(new LineSegmentsGeometry().setPositions(focus),material);
      line.renderOrder=10+i;
      overlays.add(line);
    });
    dom("model-year").hidden=!compare||audit||isolated;
    dom("counts").hidden=!data.inventory;
    if(data.inventory&&compare&&!audit){
      const missing=mass?data.records.filter(r=>r.mesh&&admitted(r)&&!landmark.has(r.id)).length:0;
      dom("tally").textContent=totals(data,date.value,held.checked,missing);
    }
    dom("audit").hidden=!audit;
    if(audit){
      dom("audit-title").textContent=isolated?"Outside the original Brooklyn image":added.length+" records gained full image coverage";
      dom("audit-note").textContent=(isolated?"Current outline only. ":"Cyan marks the previous boundary. Gold outlines crossed it or lay outside. ")+
        (damaged().length?"Pink marks scan damage. Intersecting records in white · "+damaged().length+".":"No damaged band marked for this layer.");
      dom("damaged").hidden=!damaged().length;
      dom("cycle").textContent=isolated?"Locate site":"Next edge record";
    }
    for(const b of document.querySelectorAll<HTMLButtonElement>("[data-case]"))
      b.setAttribute("aria-pressed",String(layer.value==="outline"&&b.dataset.case===selected?.bin&&
        Number(b.value)===year&&date.value===(year===1947?1941:year)+"-07-01"&&!held.checked));
    dom("lookup").hidden=!compare;
    dom("swipe-row").hidden=layer.value!=="swipe";
    dom("vintage").textContent=layer.value==="swipe"?year+"  /  2024":String(year);
    const sheet=year===1947;
    layer.querySelector<HTMLOptionElement>('[value="photo"]')!.textContent=sheet?"Map only":"Aerial only";
    const swipe=layer.querySelector<HTMLOptionElement>('[value="swipe"]')!;
    swipe.disabled=year===2024;
    const source=sheet?"USGS edition":"Aerial mosaic";
    const central=slug==="charlotte_st"||slug==="astoria_33_31";
    const image=data.images[year];
    dom("view-label").textContent=audit?"Coverage · mixed dates":compare?source+" · "+date.value+" records":source;
    if(groundNote&&(groundNote.year!==year||!mass||selected||pair?.shown))groundNote=undefined;
    if(groundNote)dom("view-label").textContent=date.value+" records · "+groundNote.label;
    if(mass&&phase.checked)dom("view-label").textContent=source+" · "+date.value+(canvas.dataset.pier==="estimated"?" · Estimated piers":" schematic study");
    if(sheet&&(slug==="union_square"||slug==="astoria_33_31"))
      dom("view-label").textContent+=" · Street offsets of tens of metres";
    const mixed=compare&&!audit&&!sheet&&year!==Number(date.value.slice(0,4));
    const diff=Number(date.value.slice(0,4))-year;
    const gap=Math.abs(diff);
    const difference=gap+" yr "+(diff>0?"later":"earlier");
    dom("view-label").classList.toggle("different",mixed);
    if(mixed)dom("view-label").textContent+=" · Different years ("+difference+")";
    if(clockCase){
      const active=selected===clockCase && layer.value==="outline" && !held.checked;
      dom("clock").hidden=sheet||linked;
      dom("then").textContent=year+" records";
      for(const id of ["then","now"])
        dom(id).setAttribute("aria-pressed",String(active && date.value===(id==="then"?year:2026)+"-07-01"));
      const reason=limit(clockCase,date.value,false)
        .replace("Outside date range",slug==="charlotte_st"?"Outside model dates":"Build year unresolved")
        .replace("Inventory snapshot only","Point dated Dec 26, 2026 only");
      dom("clock-note").textContent=!active?"Switch July 1 records over the same image.":
        (reason?"Withheld · "+reason+". ":"Outline shown. ")+
        (diff?"Records "+difference+" than the image.":"Matching years do not prove the shape.");
    }
    if(compare&&!audit&&selected&&!admitted(selected))
      dom("view-label").textContent+=" · Selection withheld";
    if(!sheet&&layer.value==="outline"&&!isolated){
      dom("view-label").textContent="Aerial · "+date.value+" records"+
        (mixed?" · "+difference:"")+(selected&&!admitted(selected)?" · Selection withheld":"");
    }
    dom("source-note").textContent=sheet?
      (central?"Central Park sheet · 1941 photography, 1943 roads.":"Brooklyn sheet · 1940 photography, 1942 roads.")+
      (slug==="union_square"||slug==="astoria_33_31"?" Street offsets reach tens of metres. Unsuitable for parcels, curbs or rail.":" Generalized map. Check street patterns only."):
      (image.rmse?"Road-axis mismatch "+image.rmse+" m RMSE. ":"")+
      (image.excluded?"White scan gaps · "+image.excluded.toLocaleString("en-US")+" pixels excluded from interpretation.":"");
    if(expanded&&!sheet){
      dom("source-note").textContent=(image.original_window_rmse?"Original area road mismatch "+image.original_window_rmse+" m RMSE. ":"")+
        (damaged().length?"Visible scan gaps. Choose Coverage to inspect.":"");
    }
    if(isPilot&&!expanded)dom("source-note").textContent+=
      (year===1924 ? (slug==="charlotte_st"?" Exclude the vertical scan seam near the east edge.":" Exclude the horizontal seam near the south edge.") : "")+
      (compare?" Shapes on dark margins lack image coverage.":"");
    dom("match-year").textContent=sheet?"Photo year":"Aerial year";
    dom("notice").textContent=compare?
      rows.length+(rows.length===1?" candidate · ":" candidates · ")+(isPilot?(held.checked?"Pink marks disputed geometry.":"Disputed shapes hidden."):date.value==="2026-12-26"?"Survey shapes and point symbols.":"Year-based hypothesis only. Present shapes and heights can differ from past ones.")+" Gaps do not establish vacancy.":
      "Registration unverified. "+(sheet?"1947 is the edition date.":"Flight dates may vary across the mosaic.");
    if(mixed)dom("notice").textContent=year+" image with "+date.value.slice(0,4)+" records. "+dom("notice").textContent;
    if(compare&&!audit&&slug==="union_square"&&date.value<"1956-01-01")
      dom("notice").textContent+=" Savings Bank omitted. Its modern outline includes a 1955 extension.";
    if(compare&&!audit&&slug==="astoria_33_31"&&year===1924)
      dom("notice").textContent+=date.value.startsWith("1924")?" Buildings dated 1924 are excluded.":" Later records can cover open ground in this image.";
    if(audit)dom("notice").textContent=isolated?"Current footprint only. Address disputed.":"Mixed dates for coverage checks only. Includes disputed records. Orange marks the selection.";
    if(isolated&&!audit&&compare)dom("notice").textContent="2026 outline over a separate source year. Address disputed.";
    if(extra&&survey){
      dom("view-label").textContent=source+" · Modern record"+(survey.selected().paths.length?"":" · No geometry");
      dom("notice").textContent="Orange shows one modern record where available. No historic placement is implied. Lines stop at the source image boundary.";
    }
    if(canvas.dataset.state==="error"&&!canvas.dataset.displayedYear){
      dom("view-label").textContent="Reference unavailable";
      dom("source-note").textContent="";
      dom("notice").textContent="Reference unavailable. Retry before comparing the imagery.";
    }
    canvas.dataset.selection=compare&&selected?(rows.includes(selected)?"visible":"withheld"):"";
    canvas.dataset.selectedId=compare&&selected?selected.id:"";
    if(selected&&!extra)describe(selected);
    if(pair?.shown){
      const missing=data.records.filter(r=>r.mesh&&admitted(r)&&!landmark.has(r.id)).length;
      pair.paint(year,date.value,rows,selected,textures.get(year)?.image as HTMLImageElement|undefined,...frameCenter,missing,
        rows.find(r=>r.bin==="3347227")?.studies?.filter(v=>String(v.year)<=date.value.slice(0,4)).at(-1)?.year);
    }
    draw();
  }
  function describe(r:Observation){
    const ids=[r.bin&&"BIN "+r.bin,r.bbl&&r.bbl!=="None"&&"BBL "+r.bbl].filter(Boolean).join(" · ");
    const when=garageYears.has(r.id)?"":r.built===1800?"No verified start · 1800 field excluded":
      r.kind==="building"&&(!r.built||r.built===2026)?(r.built?"Inventory year 2026":"Build year missing")+" · Dec 26, 2026 snapshot only":
      r.bin==="2010282"?"Inventory year 1985 · modeled from 1986 · occupancy unknown":
      r.bin==="3347227"?"Dedication 21 Oct 1892 · later groups dated by year":
      transitions[r.id]?"Inventory dates disputed · see evidence below":r.bin==="1017788"?"1907 building · 1955 extension":
      r.bin==="2117970"?"End date disputed":r.bin==="2088011"?"Start year disputed":r.bin==="2127567"?"Construction year unknown · 1940 fallback excluded":r.start?"Model interval "+r.start+" – "+r.stop:r.kind==="monument"?"Modern inventory point only":r.kind==="historic"?"Former outline · "+(r.built||"unknown")+" – "+(r.end||"unknown"):"Recorded years "+(r.built||"unknown")+" – "+(r.end||"open");
    const variant=layer.value==="mass"&&studyFor(r);
    const note=washington(r)&&pair?.shown?"Parks 1676 · Snapshot only. The estimated 28° grid axis and simplified pedestal do not establish facing or historic placement.":
      transitions[r.id]?.note??(layer.value==="mass"&&r.mesh&&admitted(r)&&!landmark.has(r.id)?"Mesh missing. Shape withheld.":
      variant&&r.bin==="3347227"?"Arch study · "+variant.year+". Parks 1463, 1632, 52 and 1090. Symmetric pedestals assumed. The date of installation remains unknown.":
      variant&&r.bin==="3029665"?"LP-01963 · Portal only. 15 panel frames, width estimated. The wings may include later work. Public inspection preceded service and dedication.":
      r.bin==="1017788"?"LPC PMW-08-1780 allowed door work in 2007. DOB 104582033 records entrance repairs signed off in 2008. LP-1945 records a four-story rear extension. The combined survey footprint is withheld through 1955. Later outlines remain hypotheses.":
      r.bin==="3029665"?"Public inspection on February 1, 1941 preceded service on February 3 and dedication on March 29.":
      r.bin==="3347227"?"The single model includes bronze groups dated 1898, 1900 and 1901. It cannot represent the 1892 dedication.":
      r.bin==="2117970"?"Roof visible in 1996. Outdoor courts intersect this footprint in 2024. The transition date is unresolved.":
      r.bin==="2088011"?"1988 inventory conflicts with the May 2003 new building permit. Chronology withheld.":
      r.bin==="2117978"?"Shares lot 2029770322. AddressPoint 2019034 identifies the other building.":
      r.bin==="4008898"||r.bin==="4009053"?corners[r.bin]+". "+
        (r.bin==="4008898"?"DOB 420963577 proposed a new exterior door in 2014.":"DOB 421302156 proposed 17 French doors and two entry doors in 2016.")+
        " No sign-off in this file. Door locations unresolved.":
      r.bin&&corners[r.bin]?"AddressPoint leads · "+corners[r.bin]+". Door unconfirmed.":withheld.has(r.id)?"Disputed placement or date":r.kind==="historic"?"Former footprint":"");
    const coverage=r.prior==="outside"?"Outside earlier frame":r.prior==="edge"?"Crossed earlier edge":"";
    const scan=damaged().includes(r.id)?"Intersects damaged imagery. Do not use for control.":"";
    const mesh=layer.value==="mass"&&landmark.get(r.id);
    let extent="";
    if(mesh){
      if(!mesh.boundingBox)mesh.computeBoundingBox();
      const bounds=mesh.boundingBox!;
      extent=(bounds.max.z-bounds.min.z).toFixed(1)+" m · rendered vertical span";
    }
    const reason=layer.value==="audit"?"":limit(r,date.value,isolated||held.checked);
    dom("record").textContent=[label(r),ids,reason?"Withheld · "+reason:"",identityNote(r),coverage,scan,isolated?"Current outline only":when,r.height?r.height+(isPilot?" m · tile metadata height":" m · recorded height"):"Height unknown",extent,reviewSource(r)+" · "+r.id,note,
      r.bin==="3347227"&&canvas.dataset.pier==="estimated"?"Front pier count study · Dimensions estimated, source date unresolved.":""].filter(Boolean).join("\n");
  }
  const aliases:Record<string,string> = {
    "4008898":"31-05 33 St 31-07 33 St 33-02 31 Ave",
    "4009053":"30-95 33 St 33-01 31 Ave",
    "4008438":"31-04 33 St 32-18 31 Ave",
    "4430931":"30-94 33 St", "4430932":"30-98 33 St 32-17 31 Ave",
    "1078690":"19 E 16 St","1078701":"21 E 16 St 31 Union Sq W"
  };
  const normalize=(value:string)=>value.toLowerCase().replace(/\bsquare\b/g,"sq").replace(/\bwest\b/g,"w").replace(/\bstreet\b/g,"st").replace(/\bavenue\b/g,"ave").replace(/\s+/g," ").trim();
  function list(){
    const q=normalize(find.value);
    choices.replaceChildren(new Option("Choose an observation",""));
    for(const r of data.records)if(normalize([label(r),r.name,r.id,r.bbl,r.bin,reviewSource(r),aliases[r.bin??""]].join(" ")).includes(q))
      choices.add(new Option((r.bin==="1078701"?"31 Union Sq W":label(r))+" · "+(r.bin||reviewSource(r)),r.id));
    choices.options[0].text=(choices.options.length-1)+" matches · Select";
  }
  function choose(r:Observation,focus:boolean){
    selected=r;
    if(!Array.from(choices.options).some(o=>o.value===r.id)){find.value="";list()}
    choices.value=r.id;
    if(focus){
      const bounds=new THREE.Box2();
      for(const [x,y] of r.point?[r.point]:r.parts!.flat(2))bounds.expandByPoint(new THREE.Vector2(x,y));
      const p=bounds.getCenter(new THREE.Vector2());
      if(pair?.shown)frameCenter=[p.x,p.y];
      controls.target.set(p.x,p.y,0);
      camera.zoom=isolated?1.3:3;
      camera.updateProjectionMatrix();
      view(previousMode);
    }
    rebuild();
  }
  function selectHit(r:Observation|null){
    if(r){choose(r,false);return}
    selected=undefined;
    choices.value="";
    dom("record").textContent="";
    rebuild();
  }
  function pairHome(){
    if(!pair?.shown)return;
    const {center,offset,z}=pair.site;
    frameCenter=[...center];
    controls.target.set(...center,z);
    view("orbit");
    camera.position.copy(controls.target).add(new THREE.Vector3(...offset));
    controls.update();
    frozen=true;
    fit();
    rebuild();
  }
  function openPair(){
    if(!pair)return;
    layer.value="mass";
    phase.checked=slug==="eastern_pkwy";
    held.checked=false;
    date.value="2026-12-26";
    year=2024;
    pair.toggle(true);
    selected=pair.primary;
    find.value="";list();choices.value=selected.id;
    pairHome();
    if(narrow.matches)dom("stage").scrollIntoView({block:"start"});
    else document.querySelector(".review aside")!.scrollTop=0;
  }
  if(pair){
    if(slug==="union_square"&&data.illustrations)mountPrints(dom("paired-panel"),data.illustrations);
    dom("open-pair").onclick=openPair;
    dom("close-pair").onclick=()=>{releasePair();rebuild();dom("open-pair").focus()};
    dom("pair-home").onclick=pairHome;
  }
  let down=[0,0];
  canvas.addEventListener("pointerdown",ev=>{down=[ev.clientX,ev.clientY]});
  canvas.addEventListener("pointerup",ev=>{
    if(pending||lost||(!targets.size&&!pair?.shown)||Math.hypot(ev.clientX-down[0],ev.clientY-down[1])>4)return;
    const rect=canvas.getBoundingClientRect(),ray=new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2(2*(ev.clientX-rect.left)/rect.width-1,1-2*(ev.clientY-rect.top)/rect.height),camera);
    const hit=bodies.children.length?ray.intersectObject(bodies.children[0],false)[0]:null;
    selectHit(hit?.faceIndex!=null?targets.get(hit.faceIndex)??null:null);
  });
  function next(rows:Observation[]){
    if(!rows.length)return;
    const index=selected ? rows.indexOf(selected) : -1;
    choose(rows[(index+1)%rows.length],true);
  }
  dom("cycle").onclick=()=>next(added);
  dom("damaged").onclick=()=>next(data.records.filter(r=>damaged().includes(r.id)));
  phase.onchange=()=>{releasePair();rebuild()};
  document.querySelector(".milestones")!.addEventListener("click",event=>{
    const b=event.target;
    if(!(b instanceof HTMLButtonElement))return;
    pier=undefined;releasePair();phase.checked=true;
    date.value=b.value+"-12-31";
    focusRecord(b.value==="1941"?"3029665":"3347227");
  });
  document.getElementById("cases")?.addEventListener("click",event=>{
    const b=event.target;
    if(!(b instanceof HTMLButtonElement))return;
    year=Number(b.value);
    layer.value="outline";
    held.checked=phase.checked=false;
    date.value=(year===1947?1941:year)+"-07-01";
    view("plan");
    focusRecord(b.dataset.case!);
  });
  function focusRecord(bin:string){
    const r=data.records.find(row=>row.bin===bin);
    if(!r)return;
    if(narrow.matches&&!phase.checked)reveal="record";
    choose(r,true);
    if(phase.checked){
      controls.target.z=bin==="3347227"?10:7;
      view("orbit");
    }
    camera.zoom=bin==="4009053"?1.8:bin==="3347227"?14:bin==="3029665"||bin==="2009865"?4:7;
    camera.updateProjectionMatrix();
    draw();
  }
  if(clockCase){
    const compareDate=(recordYear:number)=>{
      const focus=selected!==clockCase||layer.value!=="outline";
      releasePair();
      layer.value="outline";
      held.checked=phase.checked=false;
      date.value=recordYear+"-07-01";
      if(focus)view("plan");
      choose(clockCase,focus);
      if(narrow.matches)dom("stage").scrollIntoView({block:"start"});
    };
    dom("then").onclick=()=>compareDate(year);
    dom("now").onclick=()=>compareDate(2026);
  }
  held.onchange=()=>{releasePair();rebuild()};
  find.oninput=()=>{list();if(selected){selected=undefined;dom("record").textContent="";rebuild()}};
  choices.onchange=()=>{const r=data.records.find(r=>r.id===choices.value);if(r){if(narrow.matches)reveal="record";choose(r,true)}else{selected=undefined;dom("record").textContent="";rebuild()}};
  layer.onchange=()=>{
    releasePair();
    if(layer.value==="inventory"&&survey){
      selected=undefined;
      held.checked=phase.checked=false;
      choices.value="";
      dom("record").textContent="";
      // Start with contemporary imagery. Switching dates is an explicit comparison.
      year=2024;
      enteringInventory=true;
      dom("example").click();
      enteringInventory=false;
      return;
    }
    const reset=layer.value==="audit" || (!dom("audit").hidden && !selected);
    view(layer.value==="mass"?"orbit":"plan",reset);
    rebuild();
  };
  split.oninput=draw;
  date.onchange=rebuild;
  dom("match-year").onclick=()=>{date.value=(year===1947?(slug==="charlotte_st"||slug==="astoria_33_31"?1941:1940):year)+"-07-01";rebuild()};
  dom("latest").onclick=()=>{date.value="2026-12-26";rebuild()};
  dom("dates").onclick=ev=>{const y=Number((ev.target as HTMLElement).dataset.year);if(years.includes(y)){year=y;if(year===2024&&layer.value==="swipe")layer.value="photo";rebuild()}};
  dom("plan").onclick=()=>view("plan");
  dom("orbit").onclick=()=>{layer.value="mass";view("orbit");rebuild()};
  dom("reset").onclick=()=>view(previousMode,true);
  for(const [id,factor] of [["closer",1.5],["farther",1/1.5]] as const)
    dom(id).onclick=()=>{freePlan();frozen=false;camera.zoom=THREE.MathUtils.clamp(camera.zoom*factor,.6,30);camera.updateProjectionMatrix();draw()};
  // Three registers its restore callback in the constructor. Rebuild only
  // after it has recreated the renderer resources. A date change during the
  // outage updates the intent but cannot publish a new ready state.
  canvas.addEventListener("webglcontextlost",event=>{
    event.preventDefault();
    lost=true;
    canvas.dataset.pier="off";
    pair?.clear();
    canvas.dataset.selectedId="";
    delete canvas.dataset.camera;
    request?.abort();
    targets.clear();
    pending=true;
    bodies.visible=overlays.visible=false;
    Object.assign(canvas.dataset,{state:"lost",displayedYear:"",draws:"0",meshCount:"0",selection:""});
    delete canvas.dataset.pose;
    delete canvas.dataset.wipe;
    stage.setAttribute("aria-busy","true");
    dom("failure").hidden=dom("progress").hidden=true;
    dom("context-loss").hidden=false;
    dom("view-label").textContent="Graphics paused";
    dom("source-note").textContent="";
    dom("notice").textContent="Graphics paused. The latest selection will load when graphics return.";
  });
  canvas.addEventListener("webglcontextrestored",()=>{
    if(!lost||renderer.getContext().isContextLost())return;
    lost=false;
    dom("context-loss").hidden=true;
    fit();
    rebuild();
  });
  new ResizeObserver(fit).observe(canvas);
  document.querySelector("nav [aria-current]")?.scrollIntoView({block:"nearest",inline:"nearest"});
  const ground=data.ground&&!isolated?mountGround(data.ground,name,data.box,data.images,(y,xy,span,label)=>{
    releasePair();
    year=y;
    layer.value="mass";
    phase.checked=false;
    held.checked=false;
    selected=undefined;
    choices.value="";
    controls.target.set(...xy,0);
    camera.zoom=Math.min(28,(camera.right-camera.left)/span,(camera.top-camera.bottom)/(span*.625));
    camera.updateProjectionMatrix();
    view("orbit");
    // A steeper camera clears the foreground masses without moving any marks.
    camera.position.copy(controls.target).add(new THREE.Vector3(84,-188,890));
    controls.update();
    groundNote={year:y,label};
    rebuild();
    if(narrow.matches)dom("stage").scrollIntoView({block:"start"});
    else dom("open-ground").scrollIntoView({block:"nearest"});
  }):null;
  list();fit();view("plan",true);
  if(pair&&new URL(location.href).searchParams.get("pair")==="1")openPair();
  else rebuild();
  const street=data.street&&!isolated?mountStreet(name,data.records,data.street,data.images,data.box):null;
  const sections=data.sections&&!isolated?mountSections(name,data,data.sections):null;
  mountUnresolved(data,name,()=>selected?.id);
  const changes=data.dates&&!isolated?mountChanges(name,data.records,data.dates,(id,sample)=>{
    releasePair();
    const record=data.records.find(r=>r.id===id)!;
    layer.value="mass";
    phase.checked=held.checked=false;
    date.value=sample;
    year=2024;
    choose(record,true);
    controls.target.z=(record.height??10)*0.4;
    view("orbit");
    // Look over the street instead of through the foreground block.
    if(record.bin==="1084306")camera.position.copy(controls.target).add(new THREE.Vector3(395,690,1380));
    if(record.bin==="3349056")camera.position.copy(controls.target).add(new THREE.Vector3(-970,-355,800));
    camera.zoom=3.6;
    camera.updateProjectionMatrix();
    controls.update();
    draw();
    if(narrow.matches)dom("stage").scrollIntoView({block:"start"});
    else dom("open-changes").scrollIntoView({block:"nearest"});
  }):null;
  const cameraReview=data.street&&!isolated?mountCameraReview(data,!!embedded):null;
  const contextReview=data.street&&!isolated?mountContext(data,!!embedded):null;
  if(contextReview&&new URL(location.href).searchParams.get("sight")==="1")contextReview();
  else if(cameraReview&&new URL(location.href).searchParams.get("camera")==="1")cameraReview();
  else if(changes&&new URL(location.href).searchParams.get("changes")==="1")changes();
  else if(sections&&new URL(location.href).searchParams.get("section")==="1")sections();
  else if(street&&new URL(location.href).searchParams.get("street")==="1")street();
  else if(ground&&new URL(location.href).searchParams.get("ground")==="1")ground();
}

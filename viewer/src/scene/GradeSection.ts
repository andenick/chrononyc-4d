import earlier from "../../../research/r1/eighteenth/section/earlier.json";
const prior:Record<string,{eye:number|null;n:number;grade:(number|null)[]}>=earlier;
import profiles from "../../../research/r1/eighteenth/section/profile.json";

type Window={s:number;n:number;valid:boolean;before:boolean;mid?:number;lo?:number;hi?:number};
type Profile={base:number;eye:{mid:number;n:number};relative:number;length:number;face:number;sections:Window[]};
export const sections:Record<string,Profile>=profiles;

export function mountSection(root:HTMLElement,redraw:()=>void){
  root.innerHTML=`<div class="q-row"><b>2017 survey · 2024 model</b>
    <button id="g-flat">Level model</button><button id="g-fit">2017 eye</button>
    <button id="g-ground" aria-pressed="false">Strip test</button>
    <button id="g-shared" aria-pressed="false">Shared grid</button></div>
    <div class="g-grid"><div>
      <svg id="g-plot" role="img" aria-label="Relative ground heights by distance to the camera" viewBox="0 0 390 132"></svg>
      <input id="g-at" type="range" aria-label="Sample distance">
      </div><div><strong id="g-status"></strong>
      <p id="g-sample" aria-live="polite"></p>
      <small>NOAA 4920 &amp; 9306 · NAVD88 metres</small>
      <div>Mint dots show 2017 ground. White rings show 2013–14. Each covers a 2 m square. Crosses mark gaps in 2017 or excluded samples. Orange marks your sample. Heights are exaggerated. <span id="g-legend">Terrain off.</span> Horizontal registration may shift by metres.</div>
    </div></div>`;
  const find=(id:string)=>root.querySelector("#g-"+id)! as HTMLElement;
  const at=find("at") as HTMLInputElement;
  const flat=find("flat"),fit=find("fit");
  let corrected=false,terrain=false,grid=false,last="";
  find("ground").onclick=()=>{terrain=!terrain;grid=false;corrected=true;redraw()};
  find("shared").onclick=()=>{grid=!grid;terrain=false;corrected=true;redraw()};
  flat.onclick=()=>{corrected=terrain=grid=false;redraw()};
  fit.onclick=()=>{corrected=true;redraw()};
  at.oninput=redraw;
  function draw(key:string){
    const r=sections[key],old=prior[key];
    if(last!==key){
      last=key;
      at.min="0";at.max=String(r.sections.length-1);
      at.value=String(key==="bkFront"?21:Math.floor(r.sections.length/2));
    }
    // Align the two ends of the track with the first and last sample centers.
    const start=(45+324/r.length)/3.9;
    const span=324*(r.sections.length-1)*2/r.length/3.9;
    at.style.marginLeft=`calc(${start}% - 8px)`;
    at.style.width=`calc(${span}% + 16px)`;
    const selected=r.sections[Number(at.value)],then=old.grade[Number(at.value)];
    flat.setAttribute("aria-pressed",String(!corrected));
    fit.setAttribute("aria-pressed",String(corrected));
    find("ground").setAttribute("aria-pressed",String(terrain));
    find("shared").setAttribute("aria-pressed",String(grid));
    find("legend").textContent=grid?"The shared grid uses additional survey exclusions. The profile uses all returns.":terrain?"Teal squares show 2017 ground only along a 6 m strip. Seams and unsupported areas are shown below.":"Terrain off.";
    const z=corrected?r.relative:1.65;
    find("status").textContent=`Eye ${z.toFixed(2)} m relative to model zero (${r.base.toFixed(2)} m). `+
      (z<0?"Below base. The underside can show through. ":"")+
      `2017 ground at camera ${r.eye.mid.toFixed(2)} m (n=${r.eye.n}). 2013–14: ${old.eye==null?"insufficient support":old.eye.toFixed(2)+" m"} (n=${old.n}).`+
      (key==="bkFront"?" Plaza step at 43 m disputed.":"");
    const reading=!selected.before?"Excluded at footprint":!selected.valid?"Insufficient support":
      `${selected.mid!.toFixed(3)} m · p10–90 ${selected.lo!.toFixed(3)}–${selected.hi!.toFixed(3)}`;
    at.setAttribute("aria-valuetext",selected.s+" m from camera");
    find("sample").textContent=`${selected.s} m ahead · 2017: ${reading} · n=${selected.n}`+
      (selected.before?" · 2013–14: "+(then==null?"insufficient support":then.toFixed(3)+" m"):"");
    const x=(s:number)=>45+324*s/r.length;
    const points=r.sections.filter(w=>w.valid&&w.before).map(w=>w.mid!-r.base);
    const bottom=Math.floor(Math.min(-1,r.eye.mid-r.base,...points,...old.grade.map(h=>h===null?0:h-r.base)));
    const y=(h:number)=>97-(h-bottom)*76/(3-bottom);
    find("plot").innerHTML=`<g font-size="13" fill="#d2e0e7">
      ${[2,0,bottom].map(h=>`<path d="M45 ${y(h)}H369" stroke="${h?"#355361":"#aabecc"}"/>
      <text x="37" y="${y(h)+4}" text-anchor="end">${h}</text>`).join("")}
      <text x="45" y="123">0 m</text><text x="369" y="123" text-anchor="end">${r.length.toFixed(1)} m to aim</text>
      <path stroke="#ffb555" stroke-width="2" d="M${x(selected.s)} 8V105"/>
      <circle cx="45" cy="${y(z)}" r="4" fill="#fff"/>
      <text x="55" y="${y(z)+3}" stroke="#0e2029" stroke-width="3" paint-order="stroke">eye</text>
      ${old.grade.map((h,i)=>h===null?"":`<circle cx="${x(r.sections[i].s)}" cy="${y(h-r.base)}" r="5.4" fill="none" stroke="white" stroke-width="1.2"/>`).join("")}
      ${r.sections.map(w=>w.before&&w.valid?
      `<circle cx="${x(w.s)}" cy="${y(w.mid!-r.base)}" r="3.6" fill="#85edd7"/>`:
      `<path transform="translate(${x(w.s)},101)" d="M-3 -3L3 3M-3 3L3 -3" stroke="#ffb555" stroke-width="2"/>`).join("")}
    </g>`;
    return selected.s/r.length;
  }
  return {draw,terrain:()=>terrain||grid,grid:()=>grid,reset:()=>{terrain=grid=false},height:(r:Profile)=>corrected?r.relative:1.65};
}

/// <reference types="vite/client" />
import "./style.css";
import {subjects,available,type Subject} from "./scene/SubjectView";
import { sourceDivider } from "./ui/SourceDivider";
import { identityNote, label } from "./scene/IdentityNotes";
import { garageYears } from "./scene/Garages";
import type { HistoricalSnapshot, PilotManifest, PilotsManifest, TileExtras } from "./types";
import { TilesViewport } from "./scene/TilesViewport";
import { validFootprints } from "./scene/FootprintData";
import { MinimapPanel } from "./scene/MinimapPanel";
import { daysInYear, doyToMonthDay, eventHour } from "./scene/SolarClock";
import { renderMomentPresets, updateWeatherBadge } from "./ui/ChronoClockControls";
import { renderDetailReadiness } from "./ui/DetailReadinessHud";

function syncSlider(el: HTMLInputElement, valueText?: string): void {
  el.style.setProperty("--attr-min", el.min || "0");
  el.style.setProperty("--attr-max", el.max || "100");
  el.style.setProperty("--control-value", el.value);
  if (valueText) el.setAttribute("aria-valuetext", valueText);
}

function escapeHtml(raw: string): string {
  return raw
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function bootstrap(): Promise<void> {
  if (import.meta.env.MODE === "review") {
    const query = new URL(location.href).searchParams;
    let area = query.get("review");
    if (!area) {
      try {
        if (query.get("reader")==="1" || !document.querySelector<HTMLCanvasElement>("#viewport-canvas")?.getContext("webgl2",{antialias:true,powerPreference:"high-performance"})) area="charlotte_st";
      } catch { area="charlotte_st" }
    }
    if (area) {
      const { startReview } = await import("./scene/HistoricalReview");
      await startReview(area);
      return;
    }
    const link = document.createElement("a");
    link.href = "?review=union_square";
    link.className = "btn active";
    link.textContent = "All four areas · Compare";
    document.querySelector(".labs-links")!.replaceChildren(link);
  }
  const res = await fetch("./data/pilots_manifest.json");
  if (!res.ok) throw new Error(`Failed to fetch pilots_manifest.json: HTTP ${res.status}`);
  const manifestDoc = (await res.json()) as PilotsManifest;
  const pilotsBySlug = new Map<string, PilotManifest>(manifestDoc.pilots.map((p) => [p.pilot_slug, p]));

  const canvas = document.getElementById("viewport-canvas") as HTMLCanvasElement;
  const hudYear = document.getElementById("hud-year")!;
  const hudPilotLabel = document.getElementById("hud-pilot-label")!;
  const hudStats = document.getElementById("hud-tiles-stats")!;
  const hudWeather = document.getElementById("hud-weather")!;
  const weatherDetails = document.getElementById("weather-details")!;
  const contextBanner = document.getElementById("context-banner")!;
  const yearReadout = document.getElementById("year-readout")!;
  const doyReadout = document.getElementById("doy-readout")!;
  const hourReadout = document.getElementById("hour-readout")!;
  const eraSlider = document.getElementById("era-slider") as HTMLInputElement;
  const doySlider = document.getElementById("doy-slider") as HTMLInputElement;
  const hourSlider = document.getElementById("hour-slider") as HTMLInputElement;
  const eraPresetsEl = document.getElementById("era-presets")!;
  const momentPresetsEl = document.getElementById("moment-presets")!;
  const readinessBody = document.getElementById("readiness-body")!;
  const orthoOpacitySlider = document.getElementById("ortho-opacity") as HTMLInputElement;
  const orthoOpacityVal = document.getElementById("ortho-opacity-val")!;
  const colorizeSlider = document.getElementById("colorize-slider") as HTMLInputElement;
  const colorizeVal = document.getElementById("colorize-val")!;
  const swipeSlider = document.getElementById("swipe-slider") as HTMLInputElement;
  const swipeVal = document.getElementById("swipe-val")!;
  const loupeToggle = document.getElementById("toggle-loupe") as HTMLInputElement;
  const streetscapeSlider = document.getElementById("streetscape-slider") as HTMLInputElement;
  const streetscapeVal = document.getElementById("streetscape-val")!;
  const railToggle = document.getElementById("toggle-rails") as HTMLInputElement;
  const railNote = document.getElementById("rail-note")!;
  railToggle.setAttribute("aria-describedby", "rail-note");
  const policyToggle = document.getElementById("toggle-policy") as HTMLInputElement;
  const provSlider = document.getElementById("prov-slider") as HTMLInputElement;
  const provVal = document.getElementById("prov-val")!;
  const cprovSlider = document.getElementById("cprov-slider") as HTMLInputElement;
  const cprovVal = document.getElementById("cprov-val")!;
  const projSlider = document.getElementById("proj-slider") as HTMLInputElement;
  const projVal = document.getElementById("proj-val")!;
  const cxSlider = document.getElementById("cx-shift") as HTMLInputElement;
  const cxVal = document.getElementById("cx-val")!;
  const frustumToggle = document.getElementById("toggle-frustum") as HTMLInputElement;
  const frustumCaption = document.getElementById("frustum-caption")!;
  const pbrTierBtn = document.getElementById("btn-pbr-tier") as HTMLButtonElement;
  const pbrTierStatus = document.getElementById("pbr-tier-status")!;
  const inspectorBody = document.getElementById("inspector-body")!;
  const inspectorBadge = document.getElementById("inspector-badge")!;
  const splatStatus = document.getElementById("splat-status")!;
  const spzFile = document.getElementById("spz-file") as HTMLInputElement;

  const picked=document.getElementById("subject-selection")!;
  const pickedText=document.getElementById("subject-selected")!;
  const clearInspector = (): void => {
    picked.hidden=true;
    pickedText.textContent="";
    inspectorBadge.textContent = "Click mesh";
    inspectorBody.textContent =
      "Click any 3D building tile or 2D minimap footprint to inspect its EDTF span, grammar, PBR material, dual T/C provenance tiers, and license firewall decision.";
  };

  // Opt in only in private packages that include the verified, offline roof study.
  const roofStudy = import.meta.env.MODE === "review" && import.meta.env.VITE_ROOF_STUDY === "1";
  const roofLink = () => {
    const a = document.createElement("a");
    a.href = "./roof.html";
    a.className = "btn";
    a.textContent = "Compare the roof at 1500 Boston Road →";
    return a;
  };
  if (roofStudy) document.getElementById("mesh-panel")!.append(roofLink());

  const renderInspector = (ex: TileExtras): void => {
    picked.hidden=false;
    pickedText.textContent="Selected · "+ex.building_uid;
    const cTier = ex.color_epistemic_tier ?? 3;
    inspectorBadge.textContent = `T${ex.epistemic_tier} · C${cTier} · v2.0`;
    const tiers = ex.surface_epistemic_tiers ?? {};
    const styleLabels = ["0: NONE (Protected)", "1: Pre-War Classic", "2: Brownstone Bay", "3: Postwar Ribbon", "4: Glass Curtain Wall", "5: Suburban Ranch", "6: Civic Vertical", "7: Cast-Iron Storefront"];
    const fStyle = ex.fenestration_style ?? 0;
    const winLabel = ex.allow_shader_windows === false ? "LOCKED OFF (0)" : (styleLabels[fStyle] ?? String(fStyle));
    const matStack = [ex.base_material_id, ex.primary_material_id ?? ex.material_id, ex.accent_material_id, ex.roof_material_id]
      .filter((x, i, a) => Boolean(x) && a.indexOf(x) === i)
      .map((m) => String(m).replace(/^mat_/, ""))
      .join(", ");
    const row={id:ex.building_uid,bin:ex.bin??undefined,kind:"pilot",name:ex.display_name??ex.address??ex.building_uid};
    const note=identityNote(row);
    const rows: [string, string][] = [
      ["Name / UID", label(row)],
      ["building_uid", ex.building_uid],
      ["Category", garageYears.has(row.id)?"Garage · OTI 5110":row.bin==="2088309"?"Unresolved":ex.structure_category ?? ex.typology ?? "-"],
      ["Fenestration", winLabel],
      ["allow_shader_windows", String(ex.allow_shader_windows === true)],
      ["Architect / Style", `${ex.architect_name ?? "—"} / ${ex.architectural_style ?? "—"}`],
      ["LPC / District", `${ex.lpc_landmark_id ?? "—"} / ${ex.historic_district ?? "—"}`],
      ["Materials", matStack || "-"],
      ["EDTF Span", `${ex.edtf_raw} (${ex.condition_state})`],
      ["Block / BBL / BIN", `${ex.block ?? "-"} / ${ex.bbl || "monument"} / ${ex.bin || "—"}`],
      ["Height / Floors", `${ex.height_m ?? "-"} m / ${ex.stories ?? "-"}`],
      ["Surface Tiers", `F:${tiers.street_facade ?? "-"} S:${tiers.side_rear ?? "-"} R:${tiers.roof ?? "-"} · C:${cTier}`],
      ["License Tier", ex.license_tier],
    ];
    if (note) rows.unshift(["Identity check",note]);
    if (ex.bin==="3347227") rows.unshift(["Composite", "Includes groups dated through 1901. Earlier schematic phases are in the comparison."]);
    if (ex.bin === "2010282") {
      rows.unshift(["Identity check", "Current 1565 footprint. Earlier proxy positions differ by over 100 m. No predecessor match confirmed."]);
    }
    if (import.meta.env.MODE === "review" && ex.condition_state==="rebuilt" && !ex.is_curated_historical && ex.building_uid.startsWith("bldg_bx_")) {
      rows.unshift(["R1 model", "Current footprint. Approximate "+(ex.bldgclass==="A2"?"gable":"flat cap")+". Materials and openings are unverified."]);
    }
    if (roofStudy && ex.bin === "2010278") {
      rows.unshift(["Roof check", "A solid cap spans a low strip in two later surveys. The historical roof remains unresolved."]);
    }
    const sourcesHtml = (ex.evidence_sources ?? []).length
      ? `<div style="margin-top:0.35rem;font-size:0.68rem;color:#94a3b8;"><b>Sources:</b> ${escapeHtml((ex.evidence_sources ?? []).join(" · "))}</div>`
      : "";
    inspectorBody.innerHTML = `
      <div class="inspector-kv">
        ${rows
          .map(
            ([k, v]) =>
              `<div class="inspector-k">${escapeHtml(k)}</div><div class="mono" style="word-break:break-word;">${escapeHtml(v)}</div>`,
          )
          .join("")}
      </div>
      <div style="margin-top:0.5rem;font-size:0.72rem;color:#cbd5e1;">${escapeHtml(ex.narrative ?? "")}</div>
      ${sourcesHtml}
      <div style="margin-top:0.35rem;display:flex;gap:0.35rem;flex-wrap:wrap;">
        <span class="badge-green">policy_v2: ${ex.policy_compliant !== false ? "COMPLIANT" : "CHECK"}</span>
        <span class="badge-green">export: ${String(ex.export_allowed_public_tiles)}</span>
      </div>
    `;
    if (roofStudy && ex.bin === "2010278") inspectorBody.prepend(roofLink());
  };

  let activePilot = pilotsBySlug.get("charlotte_st") ?? manifestDoc.pilots[0];
  let activeYear = 1977;
  let activeDoy = 278;
  let activeHour = 11.5;
  let activeOrthoYear = 1951;

  const notice = document.getElementById("mesh-issue")!;
  const retry = document.getElementById("retry-mesh")!;
  const meshCounts = document.getElementById("mesh-counts")!;
  const message = document.getElementById("mesh-message")!;
  const viewport = new TilesViewport(canvas, {
    onDelivery: (text, issue, retryable) => {
      retry.setAttribute("aria-disabled", String(!retryable));
      retry.textContent = retryable ? "Retry" : "Queued";
      meshCounts.textContent = text;
      if (message.textContent === issue) return;
      if (!issue && document.activeElement === retry) {
        document.querySelector<HTMLButtonElement>(".pilot-switcher .active")?.focus({preventScroll:true});
      }
      notice.hidden = !issue;
      message.textContent = issue;
    },
    onSelectBuilding: ex => {
      renderInspector(ex);
      syncMapSelection(ex.building_uid);
    },
    onClearInspector: () => {
      clearInspector();
      syncMapSelection(null);
    },
    onStatsUpdate: (loaded, visible, drawCalls, triangles) => {
      hudStats.textContent = `Tiles: ${loaded} loaded / ${visible} date eligible · Calls: ${drawCalls}`;
      renderDetailReadiness(readinessBody, activePilot.detail_readiness, drawCalls, triangles);
    },
    onWeatherUpdate: (wState) => {
      updateWeatherBadge(hudWeather, wState, weatherDetails);
      const {census,examples,lamps}=viewport.streetObjects;
      counts.textContent=census+" census trees · "+examples+" illustrative trees · "+lamps+" illustrative lamps";

    },
    onSplatStatus: (msg) => {
      splatStatus.textContent = msg;
    },
  });
  retry.onclick = () => {
    if (retry.getAttribute("aria-disabled") === "false") viewport.retryModels();
  };
  document.getElementById("refresh-mesh")!.onclick = () => viewport.retryModels(true);

  const censusLayer=document.getElementById("toggle-census") as HTMLInputElement;
  const illustrations=document.getElementById("toggle-illustrations") as HTMLInputElement;
  const counts=document.getElementById("street-counts")!;
  const mapNode=document.getElementById("minimap")!;
  const mapStatus=document.getElementById("map-status")!;
  const mapRetry=document.getElementById("map-retry")!;
  const mapPicked=document.getElementById("map-picked")!;
  mapStatus.tabIndex=-1;
  const mapState=(state:"loading"|"ready"|"error")=>{
    mapNode.dataset.state=state;
    mapNode.inert=state!=="ready";
    mapStatus.textContent={loading:"Loading",ready:"Ready",error:"Unavailable"}[state];
    document.getElementById("map-problem")!.hidden=state!=="error";
  };
  const minimap = new MinimapPanel(mapNode, uid=>viewport.selectByUid(uid), ()=>mapState("ready"));
  const syncMapSelection=(uid:string|null)=>{
    minimap.select(uid);
    document.getElementById("map-selection")!.textContent=uid?"Selected · "+uid:"";
    mapPicked.hidden=!uid;
  };
  document.getElementById("map-clear")!.onclick=()=>{
    viewport.clearSelection();
    mapStatus.focus();
  };

  // Keep both warnings in the document and off the center of small screens.
  const mobile = matchMedia("(max-width:600px)");
  const sidebar = document.querySelector(".sidebar")!;
  const coverage = document.getElementById("coverage-note")!.parentElement!;
  const hud = coverage.parentElement!, wrap = contextBanner.parentElement!;
  const arrangeNotes = () => {
    if (mobile.matches) sidebar.prepend(coverage, contextBanner, hudWeather);
    else {
      hud.append(coverage);
      hud.firstElementChild!.append(hudWeather);
      wrap.append(contextBanner);
    }
  };
  mobile.addEventListener("change", arrangeNotes);
  arrangeNotes();

  const updateContextBanner = (): void => {
    const showBronxContext = activePilot.pilot_slug === "charlotte_st" && activeYear >= 1970 && activeYear <= 1988;
    contextBanner.hidden = !showBronxContext;
  };

  let pilotLoading = true;
  let pilotSequence = 0;
  const shadowStudy = document.getElementById("shadow-study") as HTMLInputElement;
  const shadowStatus = document.getElementById("shadow-status")!;
  const shadowNote = document.getElementById("shadow-note")!;
  const inspect = document.getElementById("inspect-aerial") as HTMLInputElement;
  const imageControls = [
    ...document.querySelectorAll<HTMLButtonElement>("#ortho-buttons button"),
    orthoOpacitySlider, swipeSlider, streetscapeSlider, loupeToggle,
  ];
  const railStatus = document.getElementById("rail-status")!;
  const aerialStatus=document.getElementById("aerial-status")!;
  const groundButton=document.querySelector<HTMLButtonElement>("#check-ground")!;
  const aboveButton=document.querySelector<HTMLButtonElement>("#above-ground")!;
  const groundReading=document.getElementById("ground-reading")!;
  const clearReading=()=>{
    if(!groundReading.textContent)return;
    groundReading.textContent="";
    delete groundReading.dataset.visible;
    delete groundReading.dataset.total;
    delete groundReading.dataset.low;
  };
  viewport.onViewChange(clearReading);
  const subjectTools=document.getElementById("subject-tools")!;
  const subjectList=document.getElementById("subject-list")!;
  const revealSubjectControl=()=>{
    const active=document.activeElement;
    if(active instanceof HTMLButtonElement && subjectTools.contains(active)){
      const rect=active.getBoundingClientRect(), panel=sidebar.getBoundingClientRect();
      if(rect.top<panel.top+5 || rect.bottom>panel.bottom-5)
        active.scrollIntoView({block:"center",inline:"nearest"});
    }
  };
  const subjectLayout=new ResizeObserver(revealSubjectControl);
  subjectLayout.observe(sidebar);
  subjectLayout.observe(subjectTools);
  const subjectText=document.getElementById("subject-status")!;
  const reverse=document.querySelector<HTMLButtonElement>("#subject-reverse")!;
  const back=document.querySelector<HTMLButtonElement>("#subject-back")!;
  let lastSubject:Subject|undefined;
  let otherSide=false;
  const syncSubjects=()=>{
    let unavailable=false;
    for(const button of subjectList.querySelectorAll("button")){
      const item=subjects.find(s=>s.uid===button.dataset.frame)!;
      const held=!available(item,activeYear);
      unavailable ||= held;
      button.disabled=pilotLoading||held;
    }
    reverse.disabled=pilotLoading||!lastSubject||!available(lastSubject,activeYear);
    back.disabled=pilotLoading||!lastSubject;
    aboveButton.textContent=viewport.aboveActive?"Return to view":"View from above";
    if(lastSubject && !available(lastSubject,activeYear)){
      subjectText.textContent="That model is withheld for this year. The camera position is unchanged.";
    } else {
      const prefix=lastSubject?"Last request · "+lastSubject.label+(otherSide?" · alternate angle. ":". "):"";
      subjectText.textContent=prefix+(unavailable?"Some models are withheld for this year. ":"")+
        "Only the camera moves. A model can be hidden or still loading. These angles are estimates.";
    }
  };
  const frame=(s:Subject,other:boolean)=>{
    if(!viewport.frameSubject(s,other)){
      subjectText.textContent="Cannot frame this view. Check the year or make the map taller.";
      return;
    }
    lastSubject=s;
    otherSide=other;
    clearReading();
    syncSubjects();
  };
  reverse.onclick=()=>{if(lastSubject)frame(lastSubject,!otherSide)};
  const focusSubject=()=>{
    const origin=subjectList.querySelector<HTMLButtonElement>(`[data-frame="${lastSubject?.uid}"]:enabled`);
    (origin??subjectList.querySelector<HTMLButtonElement>("button:enabled")??
      document.getElementById("era-slider"))?.focus();
  };
  document.getElementById("subject-clear")!.onclick=()=>{
    viewport.clearSelection();
    focusSubject();
  };
  back.onclick=()=>{
    viewport.leaveSubject();
    focusSubject();
    lastSubject=undefined;
    clearReading();
    syncSubjects();
  };
  const subjectOptions=(area:string)=>{
    lastSubject=undefined;
    subjectList.replaceChildren();
    if(import.meta.env.MODE!=="review")return;
    for(const s of subjects.filter(s=>s.area===area)){
      const button=document.createElement("button");
      button.className="btn";
      button.type="button";
      button.textContent=s.label;
      button.dataset.frame=s.uid;
      button.onclick=()=>frame(s,false);
      subjectList.append(button);
    }
    subjectTools.hidden=!subjectList.childElementCount;
    syncSubjects();
  };
  aboveButton.onclick=()=>{
    viewport.toggleAbove();
    aboveButton.textContent=viewport.aboveActive?"Return to view":"View from above";
    clearReading();
  };
  groundButton.onclick=()=>{
    clearReading();
    try {
      const result=viewport.sampleGround();
      if(result){
        const {visible,total}=result;
        const low=visible*2<total;
        groundReading.dataset.visible=String(visible);
        groundReading.dataset.total=String(total);
        groundReading.dataset.low=String(low);
        groundReading.textContent="Last check · "+(100*visible/total).toFixed(1)+"% of ground visible."+
          (low?" Most is hidden. Try a higher view or inspect the aerial only.":"")+
          " Screen estimate for the loaded scene. This cannot confirm a date.";
        return;
      }
    } catch {
      // The offscreen target may be unavailable on constrained devices.
    }
    groundReading.textContent="Cannot measure this view. Try centering the terrain.";
  };
  let imageRequest=0;
  let loadingImage=false;
  const divider=sourceDivider((value,models)=>viewport.setSourceFraction(value,models));
  const describeImage=()=>{
    const {primary,compare,primaryPng,comparePng}=viewport.aerial;
    const hidden=shadowStudy.checked || !activeOrthoYear || Number(orthoOpacitySlider.value)<=1;
    const pending=pilotLoading || loadingImage;
    const swipe=Number(swipeSlider.value),loupe=loupeToggle.checked;
    const only=swipe===0 && !loupe;
    const split=!only && (loupe || swipe<100) && primary!==compare;
    const year=only?compare:primary;
    const state=pilotLoading?"loading":hidden?"hidden":pending?"loading":year?"ready":"error";
    const offset=year-activeYear;
    const fallback=only?comparePng:primaryPng;
    const comparing=divider.sync(state,loupe || swipe!==100,inspect.checked,pilotLoading || shadowStudy.checked);
    const overlay=divider.modelsOnAerial;
    for (const control of [orthoOpacitySlider, streetscapeSlider]) {
      control.disabled = overlay || inspect.checked || shadowStudy.checked;
    }
    const primaryText=inspect.checked || comparing ?
      (fallback?" · unaligned PNG":year<1996?" · grayscale, affine aligned":" · native color")+" · flight time unknown" :
      year<1996 ?
      fallback?" · unaligned PNG":Number(colorizeSlider.value)>0?" · illustrative color":" · grayscale":
      fallback?" · PNG":"";
    const relative=offset===0?"":(" · "+Math.abs(offset)+" yr "+(offset<0?"earlier":"later"));
    const secondary=split?" · "+compare+(loupe?" lens":" split")+(comparePng?" PNG":""):only?" · comparison only":"";
    inspect.disabled=pilotLoading || shadowStudy.checked || (!inspect.checked && state!=="ready");
    groundButton.disabled=state!=="ready" || inspect.checked || comparing;
    aboveButton.disabled=pilotLoading;
    aboveButton.textContent=viewport.aboveActive?"Return to view":"View from above";
    if(groundButton.disabled)clearReading();
    aerialStatus.dataset.state=state;
    aerialStatus.dataset.image=String(state==="ready"?year:0);
    aerialStatus.dataset.offset=String(state==="ready" && (offset!==0 || split));
    aerialStatus.textContent=state==="loading"?"Loading aerial…":
      state==="hidden"?(shadowStudy.checked?"Aerial hidden · shadow study":"Aerial hidden"):
      state==="error"?"Aerial unavailable · select an image to retry":
      (overlay?"Aerial left · Models right · ":comparing?"Aerial left · Scene right · ":inspect.checked?"Aerial only · ":"")+"NYC OTI "+year+relative+primaryText+secondary;
  };
  divider.bind(()=>syncRails());
  const syncRails = (reset = false) => {
    describeImage();
    const bx = activePilot.pilot_slug === "charlotte_st";
    // A hypothetical Brooklyn tree trunk intersects the rail illustration in plan.
    const conflict = !bx && illustrations.checked;
    const allowed = !pilotLoading && aerialStatus.dataset.state!=="error" && !shadowStudy.checked && !conflict && activeYear >= 1900 && activeYear <= 1950 &&
      activeOrthoYear === 1924 && Number(orthoOpacitySlider.value) > 1 && Number(streetscapeSlider.value) > 0;
    railToggle.disabled = !allowed || inspect.checked || divider.modelsOnAerial;
    if (reset || !allowed) railToggle.checked = false;
    viewport.setEstimatedRails(railToggle.checked);
    const corridor = bx ? "Boston Road" : "Eastern Parkway";
    const caveat = bx ? "1916 and 1924–25 sources describe service. Alignment and end date unknown."
      : "Surface route hypothetical. Partial subway service began in 1920.";
    railNote.textContent = `${corridor} · ${caveat}` +
      (shadowStudy.checked ? " Exit the shadow study to use the rail illustration."
        : conflict ? " Turn off illustrative trees and lamps first. A tree overlaps the proposed rails."
        : allowed ? " Changes to year, image or area clear this layer."
      : " Select 1900–1950, the 1924 image above 1% opacity and street detail above 0%.");
    railStatus.hidden = inspect.checked || divider.modelsOnAerial || !railToggle.checked;
    const covered = Number(swipeSlider.value) === 0 && !loupeToggle.checked;
    railStatus.textContent = railToggle.checked
      ? `Class C · ${activeYear} · ${corridor} · hypothetical rails` +
        (covered ? " hidden by comparison" : " on 1924 image only") : "";
  };

  const changeImage=async()=>{
    const seq=++imageRequest;
    loadingImage=true;
    describeImage();
    await viewport.setOrtho(activeOrthoYear, Number(orthoOpacitySlider.value)/100,2024);
    if(seq!==imageRequest)return;
    loadingImage=false;
    syncRails();
  };
  const describeShadow = () => {
    const on = shadowStudy.checked;
    shadowStatus.hidden = !on;
    shadowStatus.textContent = on ? "Simulation · level ground · " + viewport.sunReading : "";
    shadowNote.textContent = on
      ? "Aerial hidden. Move the solar clock to compare shadows on a level plane. Only loaded casters in the light bounds contribute. The ground stays light at night."
      : "Shadows in aerials are fixed. The scene clock does not identify the flight time.";
  };
  const setInspection = (enabled: boolean) => {
    inspect.checked = enabled;
    document.querySelector(".workspace")!.classList.toggle("aerial-only",enabled);
    viewport.setAerialInspection(enabled);
    for (const control of [orthoOpacitySlider, streetscapeSlider, colorizeSlider, cprovSlider]) {
      control.disabled = enabled;
    }
    syncRails();
  };
  inspect.addEventListener("change", () => setInspection(inspect.checked));
  const setStudy = (enabled: boolean) => {
    if (inspect.checked) setInspection(false);
    shadowStudy.checked = enabled;
    viewport.setShadowStudy(enabled);
    for (const item of imageControls) item.disabled = enabled;
    syncRails(true);
    describeShadow();
  };
  shadowStudy.addEventListener("change", () => setStudy(shadowStudy.checked));

  const setActiveOrthoButton = (yr: number) => {
    document.querySelectorAll<HTMLButtonElement>("#ortho-buttons button").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.ortho) === yr);
      b.setAttribute("aria-pressed",String(Number(b.dataset.ortho)===yr));
    });
  };

  const applyClock = (yr: number, doy: number, hour: number, orthoOverride?: number) => {
    hour=Math.round(hour*60)/60;
    doySlider.max=String(daysInYear(yr));
    doy=Math.min(doy,Number(doySlider.max));
    const changed = yr !== activeYear || (orthoOverride !== undefined && orthoOverride !== activeOrthoYear);
    activeYear = yr;
    activeDoy = doy;
    activeHour = hour;
    syncSubjects();
    eraSlider.value = String(yr);
    doySlider.value = String(doy);
    hourSlider.value = String(hour);
    const { month, day, iso } = doyToMonthDay(yr, doy);
    const minutes = Math.round(hour * 60);
    const hh = Math.floor(minutes / 60), mm = minutes % 60;
    syncSlider(eraSlider, `Year ${yr}`);
    syncSlider(doySlider, `Month ${month} day ${day}`);
    syncSlider(hourSlider, `${hh}:${String(mm).padStart(2, "0")}`);
    hudYear.textContent = String(yr);
    document.getElementById("coverage-note")!.textContent =
      activePilot.pilot_slug === "charlotte_st"
        ? "Partial scene · 414 dossiers outside the tile selection. Gaps do not establish vacancy. Six uncertain tiles, including the 1565 proxies, are withheld."
        : "Partial scene · 101 dossiers outside the tile selection. Colonnade, fountain, reservoir and BIN 3029669 withheld. Gaps do not establish vacancy.";
    yearReadout.textContent = String(yr);
    doyReadout.textContent = `${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    hourReadout.textContent = `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;

    viewport.setDateTime(yr, doy, hour);
    document.getElementById("sun-reading")!.textContent=viewport.sunReading;
    minimap.setDate(iso);
    updateContextBanner();

    if (!pilotLoading && typeof orthoOverride === "number") {
      activeOrthoYear = orthoOverride;
      setActiveOrthoButton(orthoOverride);
      void changeImage();
    }
    syncRails(changed);
    describeShadow();
  };

  const loadMap = async (pilot:PilotManifest, request:number) => {
    mapState("loading");
    try {
      const response=await fetch(pilot.geojson_url);
      if (!response.ok || response.status===204) throw new Error("No footprints");
      const data:unknown=await response.json();
      if (!validFootprints(data,pilot)) throw new Error("Invalid footprints");
      if (request===pilotSequence) {
        minimap.select(viewport.getSelectedUid());
        minimap.setPilot(pilot,data,doyToMonthDay(activeYear,activeDoy).iso);
      }
    } catch {
      if (request===pilotSequence) {
        minimap.reset();
        mapState("error");
      }
    }
  };
  mapRetry.onclick=()=>{
    if (pilotLoading || mapNode.dataset.state!=="error") return;
    mapStatus.focus();
    void loadMap(activePilot,pilotSequence);
  };

  const loadArea = async (slug: string, initClock?: { year: number; doy: number; hour: number; ortho: number }) => {
    const pilot = pilotsBySlug.get(slug);
    if (!pilot) return;
    const request = ++pilotSequence;
    activePilot = pilot;
    pilotLoading = true;
    mapState("loading");
    minimap.reset();
    syncMapSelection(null);
    subjectOptions(slug);
    ++imageRequest;
    loadingImage=false;
    shadowStudy.disabled = true;
    setStudy(false);
    for(const item of imageControls)item.disabled=true;
    clearInspector();

    document.querySelectorAll<HTMLButtonElement>(".pilot-switcher button").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.pilot === slug);
    });

    hudPilotLabel.textContent = `${pilot.label} · ${pilot.mesh_count} LoD2.5/3 tiles`;
    frustumCaption.textContent = "Synthetic reference · " + pilot.sample_frustum.label;

    const defaultYr = initClock?.year ?? (slug === "charlotte_st" ? 1977 : 1941);
    const defaultDoy = initClock?.doy ?? (slug === "charlotte_st" ? 278 : 32);
    const defaultHour = initClock?.hour ?? eventHour(slug === "charlotte_st" ?
      "1977-10-05T11:30:00-04:00" : "1941-02-01T12:00:00-05:00",pilot.center_wgs84[0]);
    const defaultOrtho = initClock?.ortho ?? 1951;
    activeYear = defaultYr;
    activeDoy = defaultDoy;
    activeHour = defaultHour;
    activeOrthoYear = defaultOrtho;
    setActiveOrthoButton(defaultOrtho);

    eraPresetsEl.innerHTML = "";
    for (const preset of pilot.era_presets) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn";
      btn.textContent = preset.label;
      btn.addEventListener("click", () => applyClock(preset.year, defaultDoy, defaultHour, preset.ortho));
      eraPresetsEl.appendChild(btn);
    }

    const cxPct = Math.round(pilot.sample_frustum.principal_point_shift_xy[0] * 100);
    cxSlider.value = String(cxPct);
    cxVal.textContent = `${cxPct >= 0 ? "+" : ""}${cxPct}%`;
    syncSlider(cxSlider, `${cxPct} percent shift`);

    await viewport.loadPilot(pilot, defaultYr, defaultOrtho, defaultDoy, defaultHour);
    if (request !== pilotSequence) return;
    pilotLoading = false;
    shadowStudy.disabled = false;
    for(const item of imageControls)item.disabled=false;
    applyClock(defaultYr, defaultDoy, defaultHour, defaultOrtho);

    void loadMap(pilot,request);
  };

  let switching=Promise.resolve();
  const activatePilot=(...args:Parameters<typeof loadArea>)=>{
    switching=switching.then(()=>loadArea(...args));
    return switching;
  };

  // Load shared KTX2 PBR sets & NOAA weather rollup first
  const snapshots = await viewport.initSharedResources();
  renderMomentPresets(momentPresetsEl, snapshots, (snap: HistoricalSnapshot) => {
    const targetSlug = snap.pilot_slug === "dual_pilot" ? activePilot.pilot_slug : snap.pilot_slug;
    const target=pilotsBySlug.get(targetSlug);
    if(!target)return;
    // The archived solar_hour duplicates wall time. Honor the explicit offset.
    const moment=eventHour(snap.iso_datetime,target.center_wgs84[0]);
    const ortho = snap.year < 1945 ? 1924 : snap.year < 1990 ? 1951 : 1996;
    if (targetSlug !== activePilot.pilot_slug) {
      void activatePilot(targetSlug, { year: snap.year, doy: snap.doy, hour: moment, ortho });
    } else {
      applyClock(snap.year, snap.doy, moment, ortho);
    }
  });

  // Wire controls
  document.querySelectorAll<HTMLButtonElement>(".pilot-switcher button").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.pilot) void activatePilot(btn.dataset.pilot);
    });
  });

  eraSlider.addEventListener("input", () => applyClock(Number(eraSlider.value), activeDoy, activeHour));
  doySlider.addEventListener("input", () => applyClock(activeYear, Number(doySlider.value), activeHour));
  hourSlider.addEventListener("input", () => applyClock(activeYear, activeDoy, Number(hourSlider.value)));

  document.querySelectorAll<HTMLButtonElement>("#ortho-buttons button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const yr = Number(btn.dataset.ortho ?? 0);
      if (!yr && inspect.checked) setInspection(false);
      const changed = activeOrthoYear !== yr;
      activeOrthoYear = yr;
      syncRails(changed);
      setActiveOrthoButton(yr);
      void changeImage();
    });
  });

  orthoOpacitySlider.addEventListener("input", () => {
    const v = Number(orthoOpacitySlider.value);
    syncRails();
    orthoOpacityVal.textContent = `${v}%`;
    syncSlider(orthoOpacitySlider, `${v} percent`);
    void changeImage();
  });

  colorizeSlider.addEventListener("input", () => {
    const v = Number(colorizeSlider.value);
    colorizeVal.textContent = `${v}%`;
    syncSlider(colorizeSlider, `${v} percent realistic color`);
    viewport.setColorizeMix(v / 100);
    describeImage();
  });

  const syncSwipeControl = () => {
    const v = Number(swipeSlider.value);
    swipeVal.textContent = v >= 100 && !loupeToggle.checked ? "Off" : `${v}%`;
    syncSlider(swipeSlider, `${v} percent swipe`);
    viewport.setSwipe(v / 100, loupeToggle.checked);
    syncRails();
  };
  swipeSlider.addEventListener("input", syncSwipeControl);
  loupeToggle.addEventListener("change", syncSwipeControl);

  streetscapeSlider.addEventListener("input", () => {
    const v = Number(streetscapeSlider.value);
    streetscapeVal.textContent = `${v}%`;
    syncSlider(streetscapeSlider, `${v} percent streetscape detail`);
    viewport.setStreetscapeMix(v / 100);
    syncRails();
  });

  censusLayer.addEventListener("change",()=>viewport.setCensus(censusLayer.checked));
  illustrations.addEventListener("change", () => {
    syncRails();
    viewport.setIllustrations(illustrations.checked);
  });
  railToggle.addEventListener("change", () => syncRails());
  policyToggle.addEventListener("change", () => viewport.setPolicyOverlay(policyToggle.checked));

  provSlider.addEventListener("input", () => {
    const v = Number(provSlider.value);
    provVal.textContent = `${v}%`;
    syncSlider(provSlider, `${v} percent geometry lens`);
    viewport.setProvenanceLens(v / 100);
  });

  cprovSlider.addEventListener("input", () => {
    const v = Number(cprovSlider.value);
    cprovVal.textContent = `${v}%`;
    syncSlider(cprovSlider, `${v} percent color lens`);
    viewport.setColorProvLens(v / 100);
  });

  projSlider.addEventListener("input", () => {
    const v = Number(projSlider.value);
    projVal.textContent = `${v}%`;
    syncSlider(projSlider, `${v} percent projection`);
    viewport.setPhotoBlend(v / 100);
  });

  cxSlider.addEventListener("input", () => {
    const v = Number(cxSlider.value);
    cxVal.textContent = `${v >= 0 ? "+" : ""}${v}%`;
    syncSlider(cxSlider, `${v} percent shift`);
    viewport.setPrincipalPointShift(v / 100);
  });

  frustumToggle.addEventListener("change", () => viewport.setShowFrustum(frustumToggle.checked));

  const applyPbrTier = async (target: "1k" | "2k") => {
    pbrTierBtn.disabled = true;
    pbrTierStatus.textContent = target === "2k" ? "Checking 2K pack…" : "Switching to 1K…";
    try {
      const result = await viewport.setPbrTier(target);
      pbrTierBtn.setAttribute("aria-pressed", String(result.activeTier === "2k"));
      pbrTierBtn.textContent = result.activeTier === "2k" ? "Use 1K Default PBR" : "Desktop 2K PBR (Lazy)";
      pbrTierStatus.textContent = result.message;
    } finally {
      pbrTierBtn.disabled = false;
    }
  };
  pbrTierBtn.addEventListener("click", () => {
    const is2k = pbrTierBtn.getAttribute("aria-pressed") === "true";
    void applyPbrTier(is2k ? "1k" : "2k");
  });

  spzFile.addEventListener("change", () => {
    const f = spzFile.files?.[0];
    if (f) void viewport.loadSplatUrl(URL.createObjectURL(f), f.name);
  });

  for (const s of [eraSlider, doySlider, hourSlider, orthoOpacitySlider, colorizeSlider, swipeSlider, streetscapeSlider, provSlider, cprovSlider, projSlider, cxSlider]) {
    syncSlider(s);
  }

  await activatePilot(new URLSearchParams(location.search).get("pilot") === "eastern_pkwy" ? "eastern_pkwy" : "charlotte_st");

  const params = new URLSearchParams(window.location.search);
  const splatParam = params.get("splat");
  if (splatParam) {
    const enuRaw = params.get("splat_enu");
    let enuOffset: [number, number, number] | undefined;
    if (enuRaw) {
      const parts = enuRaw.split(",").map((v) => Number(v.trim()));
      if (parts.length === 3 && parts.every((n) => Number.isFinite(n))) {
        enuOffset = [parts[0], parts[1], parts[2]];
      }
    }
    void viewport.loadSplatUrl(splatParam, splatParam.split("/").pop() ?? "remote.spz", enuOffset);
  }
  if (params.get("pbr") === "2k") {
    void applyPbrTier("2k");
  }
}

bootstrap().catch((err) => {
  console.error(err);
  const el = document.getElementById("hud-pilot-label");
  if (el) el.textContent = `Startup error: ${err instanceof Error ? err.message : String(err)}`;
});

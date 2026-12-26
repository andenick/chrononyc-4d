import "./style.css";
import type { HistoricalSnapshot, PilotManifest, PilotsManifest, TileExtras } from "./types";
import { TilesViewport } from "./scene/TilesViewport";
import { MinimapPanel } from "./scene/MinimapPanel";
import { doyToMonthDay } from "./scene/SeasonalWeatherEngine";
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
  const res = await fetch("./data/pilots_manifest.json");
  if (!res.ok) throw new Error(`Failed to fetch pilots_manifest.json: HTTP ${res.status}`);
  const manifestDoc = (await res.json()) as PilotsManifest;
  const pilotsBySlug = new Map<string, PilotManifest>(manifestDoc.pilots.map((p) => [p.pilot_slug, p]));

  const canvas = document.getElementById("viewport-canvas") as HTMLCanvasElement;
  const hudYear = document.getElementById("hud-year")!;
  const hudPilotLabel = document.getElementById("hud-pilot-label")!;
  const hudStats = document.getElementById("hud-tiles-stats")!;
  const hudWeather = document.getElementById("hud-weather")!;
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

  const clearInspector = (): void => {
    inspectorBadge.textContent = "Click mesh";
    inspectorBody.textContent =
      "Click any 3D building tile or 2D minimap footprint to inspect its EDTF span, grammar, PBR material, dual T/C provenance tiers, and license firewall decision.";
  };

  const renderInspector = (ex: TileExtras): void => {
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
    const rows: [string, string][] = [
      ["Name / UID", `${ex.display_name ?? ex.address ?? ex.building_uid}`],
      ["building_uid", ex.building_uid],
      ["Category", ex.structure_category ?? ex.typology ?? "-"],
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
  };

  let activePilot = pilotsBySlug.get("charlotte_st") ?? manifestDoc.pilots[0];
  let activeYear = 1977;
  let activeDoy = 278;
  let activeHour = 11.5;
  let activeOrthoYear = 1951;

  const viewport = new TilesViewport(canvas, {
    onSelectBuilding: renderInspector,
    onClearInspector: clearInspector,
    onStatsUpdate: (loaded, visible, drawCalls, triangles) => {
      hudStats.textContent = `Tiles: ${loaded} loaded / ${visible} visible · Calls: ${drawCalls}`;
      renderDetailReadiness(readinessBody, activePilot.detail_readiness, drawCalls, triangles);
    },
    onWeatherUpdate: (wState) => {
      updateWeatherBadge(hudWeather, wState);
    },
    onSplatStatus: (msg) => {
      splatStatus.textContent = msg;
    },
  });

  const minimap = new MinimapPanel(document.getElementById("minimap")!, (uid) => {
    viewport.selectByUid(uid);
  });

  const updateContextBanner = (): void => {
    const showBronxContext = activePilot.pilot_slug === "charlotte_st" && activeYear >= 1970 && activeYear <= 1988;
    contextBanner.hidden = !showBronxContext;
  };

  const setActiveOrthoButton = (yr: number) => {
    document.querySelectorAll<HTMLButtonElement>("#ortho-buttons button").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.ortho) === yr);
    });
  };

  const applyClock = (yr: number, doy: number, hour: number, orthoOverride?: number) => {
    activeYear = yr;
    activeDoy = doy;
    activeHour = hour;
    eraSlider.value = String(yr);
    doySlider.value = String(doy);
    hourSlider.value = String(hour);
    const { month, day, iso } = doyToMonthDay(yr, doy);
    const hh = Math.floor(hour);
    const mm = Math.round((hour - hh) * 60);
    syncSlider(eraSlider, `Year ${yr}`);
    syncSlider(doySlider, `Month ${month} day ${day}`);
    syncSlider(hourSlider, `${hh}:${String(mm).padStart(2, "0")}`);
    hudYear.textContent = String(yr);
    yearReadout.textContent = String(yr);
    doyReadout.textContent = `${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    hourReadout.textContent = `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;

    viewport.setDateTime(yr, doy, hour);
    minimap.setDate(iso);
    updateContextBanner();

    if (typeof orthoOverride === "number") {
      activeOrthoYear = orthoOverride;
      setActiveOrthoButton(orthoOverride);
      void viewport.setOrtho(activeOrthoYear, Number(orthoOpacitySlider.value) / 100, 2024);
    }
  };

  const activatePilot = async (slug: string, initClock?: { year: number; doy: number; hour: number; ortho: number }) => {
    const pilot = pilotsBySlug.get(slug);
    if (!pilot) return;
    activePilot = pilot;

    document.querySelectorAll<HTMLButtonElement>(".pilot-switcher button").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.pilot === slug);
    });

    hudPilotLabel.textContent = `${pilot.label} · ${pilot.mesh_count} LoD2.5/3 tiles`;
    frustumCaption.textContent = pilot.sample_frustum.label;

    const defaultYr = initClock?.year ?? (slug === "charlotte_st" ? 1977 : 1941);
    const defaultDoy = initClock?.doy ?? (slug === "charlotte_st" ? 278 : 32);
    const defaultHour = initClock?.hour ?? (slug === "charlotte_st" ? 11.5 : 12.0);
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
    applyClock(defaultYr, defaultDoy, defaultHour, defaultOrtho);

    const gjRes = await fetch(pilot.geojson_url);
    if (gjRes.ok) {
      const gj = await gjRes.json();
      if (activePilot === pilot) minimap.setPilot(pilot, gj, doyToMonthDay(activeYear, activeDoy).iso);
    }
  };

  // Load shared KTX2 PBR sets & NOAA weather rollup first
  const snapshots = await viewport.initSharedResources();
  renderMomentPresets(momentPresetsEl, snapshots, (snap: HistoricalSnapshot) => {
    const targetSlug = snap.pilot_slug === "dual_pilot" ? activePilot.pilot_slug : snap.pilot_slug;
    const ortho = snap.year < 1945 ? 1924 : snap.year < 1990 ? 1951 : 1996;
    if (targetSlug !== activePilot.pilot_slug) {
      void activatePilot(targetSlug, { year: snap.year, doy: snap.doy, hour: snap.solar_hour, ortho });
    } else {
      applyClock(snap.year, snap.doy, snap.solar_hour, ortho);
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
      activeOrthoYear = yr;
      setActiveOrthoButton(yr);
      void viewport.setOrtho(yr, Number(orthoOpacitySlider.value) / 100, 2024);
    });
  });

  orthoOpacitySlider.addEventListener("input", () => {
    const v = Number(orthoOpacitySlider.value);
    orthoOpacityVal.textContent = `${v}%`;
    syncSlider(orthoOpacitySlider, `${v} percent`);
    void viewport.setOrtho(activeOrthoYear, v / 100, 2024);
  });

  colorizeSlider.addEventListener("input", () => {
    const v = Number(colorizeSlider.value);
    colorizeVal.textContent = `${v}%`;
    syncSlider(colorizeSlider, `${v} percent realistic color`);
    viewport.setColorizeMix(v / 100);
  });

  const syncSwipeControl = () => {
    const v = Number(swipeSlider.value);
    swipeVal.textContent = v >= 100 && !loupeToggle.checked ? "Off" : `${v}%`;
    syncSlider(swipeSlider, `${v} percent swipe`);
    viewport.setSwipe(v / 100, loupeToggle.checked);
  };
  swipeSlider.addEventListener("input", syncSwipeControl);
  loupeToggle.addEventListener("change", syncSwipeControl);

  streetscapeSlider.addEventListener("input", () => {
    const v = Number(streetscapeSlider.value);
    streetscapeVal.textContent = `${v}%`;
    syncSlider(streetscapeSlider, `${v} percent streetscape detail`);
    viewport.setStreetscapeMix(v / 100);
  });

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

  await activatePilot("charlotte_st");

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

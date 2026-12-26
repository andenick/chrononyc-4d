import "./style.css";
import type { PilotManifest, PilotsManifest, TileExtras } from "./types";
import { TilesViewport } from "./scene/TilesViewport";
import { MinimapPanel } from "./scene/MinimapPanel";

function syncSlider(el: HTMLInputElement, valueText?: string): void {
  el.style.setProperty("--attr-min", el.min || "0");
  el.style.setProperty("--attr-max", el.max || "100");
  el.style.setProperty("--control-value", el.value);
  if (valueText) {
    el.setAttribute("aria-valuetext", valueText);
  }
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
  if (!res.ok) {
    throw new Error(`Failed to fetch pilots_manifest.json: HTTP ${res.status}`);
  }
  const manifestDoc = (await res.json()) as PilotsManifest;
  const pilotsBySlug = new Map<string, PilotManifest>(
    manifestDoc.pilots.map((p) => [p.pilot_slug, p]),
  );

  const canvas = document.getElementById("viewport-canvas") as HTMLCanvasElement;
  const hudYear = document.getElementById("hud-year")!;
  const hudPilotLabel = document.getElementById("hud-pilot-label")!;
  const hudStats = document.getElementById("hud-tiles-stats")!;
  const yearReadout = document.getElementById("year-readout")!;
  const eraSlider = document.getElementById("era-slider") as HTMLInputElement;
  const eraPresetsEl = document.getElementById("era-presets")!;
  const orthoOpacitySlider = document.getElementById("ortho-opacity") as HTMLInputElement;
  const orthoOpacityVal = document.getElementById("ortho-opacity-val")!;
  const provSlider = document.getElementById("prov-slider") as HTMLInputElement;
  const provVal = document.getElementById("prov-val")!;
  const projSlider = document.getElementById("proj-slider") as HTMLInputElement;
  const projVal = document.getElementById("proj-val")!;
  const cxSlider = document.getElementById("cx-shift") as HTMLInputElement;
  const cxVal = document.getElementById("cx-val")!;
  const frustumToggle = document.getElementById("toggle-frustum") as HTMLInputElement;
  const frustumCaption = document.getElementById("frustum-caption")!;
  const inspectorBody = document.getElementById("inspector-body")!;
  const inspectorBadge = document.getElementById("inspector-badge")!;
  const splatStatus = document.getElementById("splat-status")!;
  const spzFile = document.getElementById("spz-file") as HTMLInputElement;

  const renderInspector = (ex: TileExtras): void => {
    inspectorBadge.textContent = `TIER ${ex.epistemic_tier}`;
    const tiers = ex.surface_epistemic_tiers ?? {};
    const rows: [string, string][] = [
      ["building_uid", ex.building_uid],
      ["condition_state", ex.condition_state],
      ["EDTF Span", ex.edtf_raw],
      ["PG daterange", ex.pg_daterange_half_open],
      ["Block / BBL", `${ex.block ?? "-"} / ${ex.bbl ?? "historical"}`],
      ["BIN", ex.bin || "historical"],
      ["Address", ex.address || "—"],
      ["Height / Floors", `${ex.height_m ?? "-"} m / ${ex.stories ?? "-"}`],
      ["Surface Tiers", `F:${tiers.street_facade ?? "-"} S:${tiers.side_rear ?? "-"} R:${tiers.roof ?? "-"}`],
      ["License Tier", ex.license_tier],
    ];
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
      <div style="margin-top:0.35rem;"><span class="badge-green">export_allowed_public_tiles: ${String(ex.export_allowed_public_tiles)}</span></div>
    `;
  };

  const viewport = new TilesViewport(canvas, {
    onSelectBuilding: renderInspector,
    onStatsUpdate: (loaded, visible) => {
      hudStats.textContent = `Tiles: ${loaded} loaded / ${visible} visible`;
    },
    onSplatStatus: (msg) => {
      splatStatus.textContent = msg;
    },
  });

  const minimap = new MinimapPanel(document.getElementById("minimap")!, (uid) => {
    viewport.selectByUid(uid);
  });

  let activePilot = pilotsBySlug.get("charlotte_st") ?? manifestDoc.pilots[0];
  let activeYear = 1977;
  let activeOrthoYear = 1951;

  const setActiveOrthoButton = (yr: number) => {
    document.querySelectorAll<HTMLButtonElement>("#ortho-buttons button").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.ortho) === yr);
    });
  };

  const setYear = (yr: number, orthoOverride?: number) => {
    activeYear = yr;
    eraSlider.value = String(yr);
    syncSlider(eraSlider, `Year ${yr}`);
    hudYear.textContent = String(yr);
    yearReadout.textContent = String(yr);
    viewport.setYear(yr);
    minimap.setYear(yr);
    if (typeof orthoOverride === "number") {
      activeOrthoYear = orthoOverride;
      setActiveOrthoButton(orthoOverride);
      viewport.setOrtho(activeOrthoYear, Number(orthoOpacitySlider.value) / 100);
    }
  };

  const activatePilot = async (slug: string) => {
    const pilot = pilotsBySlug.get(slug);
    if (!pilot) return;
    activePilot = pilot;

    document.querySelectorAll<HTMLButtonElement>(".pilot-switcher button").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.pilot === slug);
    });

    hudPilotLabel.textContent = `${pilot.label} · ${pilot.mesh_count} .glb tiles`;
    frustumCaption.textContent = pilot.sample_frustum.label;

    const defaultYr = slug === "charlotte_st" ? 1977 : 1941;
    const defaultOrtho = 1951;
    activeYear = defaultYr;
    activeOrthoYear = defaultOrtho;
    setActiveOrthoButton(defaultOrtho);

    eraPresetsEl.innerHTML = "";
    for (const preset of pilot.era_presets) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn";
      btn.textContent = preset.label;
      btn.addEventListener("click", () => setYear(preset.year, preset.ortho));
      eraPresetsEl.appendChild(btn);
    }

    const cxPct = Math.round(pilot.sample_frustum.principal_point_shift_xy[0] * 100);
    cxSlider.value = String(cxPct);
    cxVal.textContent = `${cxPct >= 0 ? "+" : ""}${cxPct}%`;
    syncSlider(cxSlider, `${cxPct} percent shift`);

    await viewport.loadPilot(pilot, defaultYr, defaultOrtho);
    setYear(defaultYr, defaultOrtho);

    const gjRes = await fetch(pilot.geojson_url);
    if (gjRes.ok) {
      const gj = (await gjRes.json()) as GeoJSON.FeatureCollection;
      minimap.setPilot(pilot, gj, defaultYr);
    }
  };

  document.querySelectorAll<HTMLButtonElement>(".pilot-switcher button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const slug = btn.dataset.pilot;
      if (slug && slug !== activePilot.pilot_slug) {
        void activatePilot(slug);
      }
    });
  });

  eraSlider.addEventListener("input", () => setYear(Number(eraSlider.value)));

  document.querySelectorAll<HTMLButtonElement>("#ortho-buttons button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const yr = Number(btn.dataset.ortho);
      activeOrthoYear = yr;
      setActiveOrthoButton(yr);
      viewport.setOrtho(yr, Number(orthoOpacitySlider.value) / 100);
    });
  });

  orthoOpacitySlider.addEventListener("input", () => {
    const pct = Number(orthoOpacitySlider.value);
    orthoOpacityVal.textContent = `${pct}%`;
    syncSlider(orthoOpacitySlider, `${pct} percent`);
    viewport.setOrtho(activeOrthoYear, pct / 100);
  });

  provSlider.addEventListener("input", () => {
    const pct = Number(provSlider.value);
    provVal.textContent = `${pct}%`;
    syncSlider(provSlider, `${pct} percent`);
    viewport.setProvenanceLens(pct / 100);
  });

  projSlider.addEventListener("input", () => {
    const pct = Number(projSlider.value);
    projVal.textContent = `${pct}%`;
    syncSlider(projSlider, `${pct} percent`);
    viewport.setPhotoBlend(pct / 100);
  });

  cxSlider.addEventListener("input", () => {
    const pct = Number(cxSlider.value);
    cxVal.textContent = `${pct >= 0 ? "+" : ""}${pct}%`;
    syncSlider(cxSlider, `${pct} percent shift`);
    viewport.setPrincipalPointShift(pct / 100);
  });

  frustumToggle.addEventListener("change", () => {
    viewport.setShowFrustum(frustumToggle.checked);
  });

  spzFile.addEventListener("change", () => {
    const file = spzFile.files?.[0];
    if (!file) return;
    const blobUrl = URL.createObjectURL(file);
    void viewport.loadSplatUrl(blobUrl, file.name);
  });

  // Initial range slider CSS progress sync
  syncSlider(eraSlider, `Year ${activeYear}`);
  syncSlider(orthoOpacitySlider, "92 percent");
  syncSlider(provSlider, "35 percent");
  syncSlider(projSlider, "65 percent");
  syncSlider(cxSlider, "4 percent shift");

  await activatePilot("charlotte_st");

  // Optional URL query hook: ?splat=<url>
  const params = new URLSearchParams(window.location.search);
  const splatParam = params.get("splat");
  if (splatParam) {
    void viewport.loadSplatUrl(splatParam, "URL splat");
  }
}

void bootstrap();

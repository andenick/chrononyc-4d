import { pickFootprint } from "./FootprintData";
import { pilotHolds } from "./PilotHolds";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { PilotManifest } from "../types";

export interface MinimapSelectionHandler {
  (buildingUid: string): void;
}

const DARK_STYLE: maplibregl.StyleSpecification = {
  version: 8,
  sources: {},
  layers: [
    {
      id: "background",
      type: "background",
      paint: { "background-color": "#0b1120" },
    },
  ],
};

export class MinimapPanel {
  private map: maplibregl.Map;
  private ready = false;
  private selected: string | null = null;
  private currentFilter?: maplibregl.ExpressionSpecification;
  private generation = 0;
  private pendingPilot: { manifest: PilotManifest; geojson: GeoJSON.FeatureCollection; iso: string } | null = null;
  private onSelect: MinimapSelectionHandler;

  constructor(private container: HTMLElement, onSelect: MinimapSelectionHandler,
              private onReady: () => void) {
    this.onSelect = onSelect;
    maplibregl.setWorkerUrl("./assets/maplibre-gl-worker.mjs");
    this.map = new maplibregl.Map({
      container,
      style: DARK_STYLE,
      center: [-73.8935, 40.8357],
      zoom: 15.6,
      attributionControl: false,
      interactive: true,
    });

    this.map.on("click", e => {
      if (this.container.dataset.state !== "ready") return;
      const options = {layers:["footprints-fill"]};
      const {x,y}=e.point;
      const uid=pickFootprint(this.map.queryRenderedFeatures(e.point,options),()=>
        this.map.queryRenderedFeatures([[x-2,y-2],[x+2,y+2]],options));
      if (uid) this.onSelect(uid);
    });
    this.map.on("mouseenter", "footprints-fill", () => {
      this.map.getCanvas().style.cursor = "pointer";
    });
    this.map.on("mouseleave", "footprints-fill", () => {
      this.map.getCanvas().style.cursor = "";
    });

    this.map.on("load", () => {
      this.ready = true;
      if (this.pendingPilot) {
        const p = this.pendingPilot;
        this.pendingPilot = null;
        this.applyPilot(p.manifest, p.geojson, p.iso);
      }
    });
  }

  public reset(): void {
    this.generation++;
    this.pendingPilot = null;
    this.currentFilter = undefined;
    this.selected = null;
    if (!this.ready) return;
    for (const name of ["picked-edge","picked-halo","footprints-line","footprints-fill"]) {
      if (this.map.getLayer(name)) this.map.removeLayer(name);
    }
    if (this.map.getSource("footprints")) this.map.removeSource("footprints");
  }

  public select(uid: string | null): void {
    this.selected = uid;
    if (!this.ready || !this.currentFilter) return;
    const chosen: maplibregl.FilterSpecification = [
      "all", this.currentFilter, ["==", ["get","building_uid"], uid ?? ""]
    ];
    this.map.setFilter("picked-halo", chosen);
    this.map.setFilter("picked-edge", chosen);
  }

  public setPilot(manifest: PilotManifest, geojson: GeoJSON.FeatureCollection, iso: string): void {
    if (!this.ready) {
      this.pendingPilot = { manifest, geojson, iso };
      return;
    }
    this.applyPilot(manifest, geojson, iso);
  }

  private applyPilot(manifest: PilotManifest, geojson: GeoJSON.FeatureCollection, iso: string): void {
    const generation = ++this.generation;

    this.map.addSource("footprints", {
      type: "geojson",
      data: geojson,
    });

    this.map.addLayer({
      id: "footprints-fill",
      type: "fill",
      source: "footprints",
      paint: {
        "fill-color": [
          "match",
          ["get", "condition_state"],
          "ruin", "#f43f5e",
          "rebuilt", "#10b981",
          "intact", "#38bdf8",
          "#64748b",
        ],
        "fill-opacity": ["case", ["get", "has_hero_geometry"], 1, 0.65],
      },
    });

    this.map.addLayer({
      id: "footprints-line",
      type: "line",
      source: "footprints",
      paint: {
        "line-color": [
          "case",
          ["boolean", ["get", "is_showcase_block"], false],
          "#f59e0b",
          "#94a3b8",
        ],
        "line-width": 1.0,
      },
    });

    for (const [id,color,width] of [["picked-halo","#090f1c",6],["picked-edge","#ffffff",3]] as const) {
      this.map.addLayer({
        id, type:"line", source:"footprints",
        filter:["==",["get","building_uid"],""],
        layout:{"line-join":"round"},
        paint:{"line-color":color,"line-width":width}
      });
    }
    this.map.jumpTo({
      // Center the Brooklyn map between the fountain and southern reservoir edge.
      center: manifest.pilot_slug === "eastern_pkwy" ? [-73.9689, 40.6728] : manifest.center_wgs84,
      zoom: manifest.pilot_slug === "charlotte_st" ? 15.66 : 15.05,
    });
    this.setDate(iso);
    this.map.once("idle", () => { if (generation === this.generation) this.onReady(); });
  }

  public setDate(iso: string): void {
    if (this.pendingPilot) this.pendingPilot.iso = iso;
    if (!this.ready || !this.map.getLayer("footprints-fill")) return;
    const filter: maplibregl.ExpressionSpecification = [
      "all", ["!", ["in", ["get", "building_uid"], ["literal", pilotHolds(Number(iso.slice(0,4)))]]],
      ["<=", ["get", "valid_from_iso"], iso], [">=", ["get", "valid_to_iso"], iso],
    ];
    this.map.setFilter("footprints-fill", filter);
    this.map.setFilter("footprints-line", filter);
    this.currentFilter = filter;
    this.select(this.selected);
  }

  public resize(): void {
    this.map.resize();
  }

  public dispose(): void {
    this.map.remove();
  }
}

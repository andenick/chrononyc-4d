import * as THREE from "three";
import type { PilotManifest } from "../types";

interface SpeciesProfile {
  budburst: number;
  fullLeaf: number;
  autumnPeakDoy: number;
  autumnColor: THREE.Color;
  summerColor: THREE.Color;
}

const SPECIES_PROFILES: Record<string, SpeciesProfile> = {
  "American Elm": {
    budburst: 118, fullLeaf: 340, autumnPeakDoy: 295,
    autumnColor: new THREE.Color("#D49B2A"), summerColor: new THREE.Color("#3b6d34"),
  },
  "London Planetree": {
    budburst: 145, fullLeaf: 395, autumnPeakDoy: 304,
    autumnColor: new THREE.Color("#B88433"), summerColor: new THREE.Color("#457439"),
  },
  "Red Maple": {
    budburst: 75, fullLeaf: 290, autumnPeakDoy: 288,
    autumnColor: new THREE.Color("#B91C1C"), summerColor: new THREE.Color("#3f7332"),
  },
  "Pin Oak": {
    budburst: 165, fullLeaf: 430, autumnPeakDoy: 308,
    autumnColor: new THREE.Color("#9A3412"), summerColor: new THREE.Color("#2f5e2c"),
  },
  "Maidenhair Tree (Ginkgo)": {
    budburst: 160, fullLeaf: 420, autumnPeakDoy: 314,
    autumnColor: new THREE.Color("#EAB308"), summerColor: new THREE.Color("#4b8336"),
  },
  "Thornless Honey Locust": {
    budburst: 180, fullLeaf: 450, autumnPeakDoy: 292,
    autumnColor: new THREE.Color("#CA8A04"), summerColor: new THREE.Color("#4f873a"),
  },
};

interface TreeAnchor {
  x: number;
  z: number;
  dbhCm: number;
  start: string;
  illustrated: boolean;
  profile: string;
}

/**
 * Botanical Urban Phenology Trees (Sprint 9 / ADR-020 / H15).
 * Driven by spring GDD_10C leaf-out AND photoperiod/chilling autumn senescence
 * (2 InstancedMesh draw calls total: trunks + canopies).
 */
export class UrbanPhenologyTrees {
  private group = new THREE.Group();
  private trees: TreeAnchor[] = [];
  private trunks: THREE.InstancedMesh | null = null;
  private canopies: THREE.InstancedMesh | null = null;
  private dummy = new THREE.Object3D();
  private tmpColor = new THREE.Color();
  private snowColor = new THREE.Color("#dbeafe");

  constructor(parent: THREE.Scene) {
    parent.add(this.group);
  }

  private clear(): void {
    if (this.trunks) {
      this.group.remove(this.trunks);
      this.trunks.geometry.dispose();
      (this.trunks.material as THREE.Material).dispose();
      this.trunks = null;
    }
    if (this.canopies) {
      this.group.remove(this.canopies);
      this.canopies.geometry.dispose();
      (this.canopies.material as THREE.Material).dispose();
      this.canopies = null;
    }
    this.trees = [];
  }

  async load(manifest: PilotManifest): Promise<void> {
    this.clear();
    if (!manifest.trees_url) return;
    const res = await fetch(manifest.trees_url);
    if (!res.ok) return;
    const fc = await res.json();
    const [lon0, lat0] = manifest.center_wgs84;
    const cosLat = Math.cos((lat0 * Math.PI) / 180);

    for (const f of fc.features ?? []) {
      const coords = f.geometry?.coordinates;
      if (!coords || coords.length < 2) continue;
      const x = (coords[0] - lon0) * 111320 * cosLat;
      const north = (coords[1] - lat0) * 110540;
      const p = f.properties ?? {};
      const illustrated=p.source!=="nyc_parks_uvpi_gqnh";
      const start=illustrated ? String(p.model_start ?? p.planted_era)+"-01-01" : p.observed_on;
      // Old exports have no status or observation day. Neither the generic
      // 1955 tag nor a species guess provides evidence of a living tree.
      if(illustrated){
        if(!["crotona_park_anchor","charlotte_gardens_infill_anchor","olmsted_1874_allee_anchor","parks_historic_anchor"].includes(p.source))continue;
      }else if(p.status!=="Alive" || !/^201[56]-/.test(start))continue;
      if(!/^\d{4}-\d{2}-\d{2}$/.test(start) || !Number.isFinite(Date.parse(start)) ||
         new Date(start).toISOString().slice(0,10)!==start || !Number.isFinite(x+ north))continue;
      this.trees.push({
        x, z: -north, start, illustrated,
        dbhCm: Number(p.dbh_cm) || 35,
        profile: String(p.render_profile ?? (illustrated ? p.species_common : "")),
      });
    }
    if (!this.trees.length) return;

    const tg = new THREE.CylinderGeometry(0.18, 0.34, 4.6, 6);
    tg.translate(0, 2.3, 0);
    const tm = new THREE.MeshStandardMaterial({ color: 0x4b3b2f, roughness: 0.94, metalness: 0.0 });
    this.trunks = new THREE.InstancedMesh(tg, tm, this.trees.length);
    this.trunks.castShadow = true;

    const cg = new THREE.DodecahedronGeometry(3.1, 1);
    cg.translate(0, 6.4, 0);
    // Keep vertexColors false so instanceColor multiplies cleanly
    const cm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.88, metalness: 0.0 });
    this.canopies = new THREE.InstancedMesh(cg, cm, this.trees.length);
    this.canopies.castShadow = true;

    this.trunks.count=this.canopies.count=0;
    this.group.add(this.trunks, this.canopies);
  }

  censusCount=0;
  illustrationCount=0;
  showIllustrations=false;
  showCensus=false;

  update(iso: string, doy: number, gdd10Cum: number, tminC: number, snowCover: number): void {
    this.censusCount=this.illustrationCount=0;
    if (!this.trunks || !this.canopies) return;
    let count = 0;

    // Photoperiod-weighted chilling autumn senescence (do NOT rely on spring GDD alone!)
    const dayLengthHrs = 12.0 + 3.0 * Math.sin(((doy - 81) / 365) * 2 * Math.PI);
    const shortDayFactor = Math.max(0, Math.min(1, (12.6 - dayLengthHrs) / 3.0));
    const chillingBoost = tminC < 10 ? Math.min(1, (10 - tminC) / 10) : 0.25;

    for (let i = 0; i < this.trees.length; i++) {
      const tr = this.trees[i];
      if (iso<tr.start || !(tr.illustrated ? this.showIllustrations : this.showCensus)) continue;
      if(tr.illustrated)this.illustrationCount++;else this.censusCount++;
      const prof = SPECIES_PROFILES[tr.profile] ?? SPECIES_PROFILES["London Planetree"];
      const scale = Math.max(0.55, Math.min(1.45, tr.dbhCm / 42));

      this.dummy.position.set(tr.x, 0, tr.z);
      this.dummy.rotation.set(0, (i * 1.7) % (Math.PI * 2), 0);
      this.dummy.scale.set(scale, scale, scale);
      this.dummy.updateMatrix();
      this.trunks.setMatrixAt(count, this.dummy.matrix);

      // Spring GDD leaf-out (0..1)
      let leafScale = 0.0;
      if (doy < 210) {
        leafScale = Math.max(0, Math.min(1, (gdd10Cum - prof.budburst * 0.55) / (prof.fullLeaf - prof.budburst * 0.55)));
      } else {
        // Post-solstice autumn drop after photoperiod threshold
        const postPeak = doy - prof.autumnPeakDoy;
        if (postPeak <= 0) {
          leafScale = 1.0;
        } else {
          leafScale = Math.max(0.0, 1.0 - postPeak / 28.0);
        }
      }

      // Winter bare skeleton hides canopy mesh completely
      const canopyScale = leafScale * scale;
      this.dummy.scale.set(canopyScale, canopyScale * 0.9, canopyScale);
      this.dummy.updateMatrix();
      this.canopies.setMatrixAt(count, this.dummy.matrix);

      // Blend summer green -> species autumn hue (via photoperiod + chilling) -> snow dusting
      const autumnProgress =
        doy > 230
          ? Math.max(0, Math.min(1, ((doy - (prof.autumnPeakDoy - 32)) / 32) * (0.65 + 0.35 * shortDayFactor + 0.25 * chillingBoost)))
          : 0.0;
      this.tmpColor.copy(prof.summerColor).lerp(prof.autumnColor, autumnProgress);
      if (snowCover > 0.1) {
        this.tmpColor.lerp(this.snowColor, snowCover * 0.45);
      }
      this.canopies.setColorAt(count, this.tmpColor);
      count++;
    }

    this.trunks.count = count;
    this.canopies.count = count;
    // The instance subset can grow from zero or change after toggling.
    this.trunks.boundingSphere = this.canopies.boundingSphere = null;
    this.trunks.instanceMatrix.needsUpdate = true;
    this.canopies.instanceMatrix.needsUpdate = true;
    if (this.canopies.instanceColor) {
      this.canopies.instanceColor.needsUpdate = true;
    }
  }

  dispose(): void {
    this.clear();
  }
}

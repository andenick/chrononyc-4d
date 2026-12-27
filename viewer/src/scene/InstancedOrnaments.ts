import { pilotHold } from "./PilotHolds";
import * as THREE from "three";

import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

interface OrnamentAnchor {
  building_uid: string;
  scale_x?: number;
  x: number;
  y: number;
  z: number;
  yaw: number;
  scale_y: number;
  edtf_start: number;
  edtf_end: number;
}

interface OrnamentsDoc {
  fire_escapes: OrnamentAnchor[];
  window_trim: OrnamentAnchor[];
  water_towers: OrnamentAnchor[];
  stoops: OrnamentAnchor[];
  chimneys: OrnamentAnchor[];
  striped_awnings: OrnamentAnchor[];
}

/**
 * GPU-Instanced NYC Architectural Ornaments (Sprint 8 / ADR-016).
 * Keeps fire escapes, cedar water towers, brownstone stoops, chimneys, and
 * May-Sep striped retail awnings and masonry trim inside <= 6 WebGL draw calls total.
 */
export class InstancedOrnaments {
  private attached = new Set<string>();
  private clock = { year: 1977, month: 10, isBlackout: false };
  private dirty = false;

  setAttached(uid: string, visible: boolean): void {
    if (visible) this.attached.add(uid);
    else this.attached.delete(uid);
    this.dirty = true;
  }

  flush(): void {
    if (this.dirty) this.update(this.clock.year, this.clock.month, this.clock.isBlackout);
  }

  private group = new THREE.Group();
  private data: OrnamentsDoc | null = null;
  private meshes = new Map<keyof OrnamentsDoc, THREE.InstancedMesh>();
  private dummy = new THREE.Object3D();

  constructor(parent: THREE.Scene) {
    parent.add(this.group);
  }

  private clear(): void {
    this.attached.clear();
    this.data = null;
    this.meshes.forEach((m) => {
      this.group.remove(m);
      m.dispose();
      m.geometry.dispose();
      (m.material as THREE.Material).dispose();
    });
    this.meshes.clear();
  }

  async load(url?: string): Promise<void> {
    this.clear();
    if (!url) return;
    const res = await fetch(url);
    if (!res.ok) return;
    this.data = (await res.json()) as OrnamentsDoc;

    // 1. Wrought-iron fire escapes
    if (this.data.fire_escapes.length) {
      // One merged landing, guardrail and connecting ladder per floor.
      const parts: THREE.BoxGeometry[] = [];
      const bar = (x: number, y: number, z: number, w: number, h: number, d: number) =>
        parts.push(new THREE.BoxGeometry(w, h, d).translate(x, y, z));
      bar(0, 0, 0, 2.85, .09, 1.1);
      bar(0, .96, .5, 2.85, .06, .06);
      for (let i = -7; i <= 7; i++) bar(i*.2, .48, .5, .035, .96, .035);
      for (const side of [-1, 1]) {
        bar(side*1.4, .96, 0, .06, .06, 1.05);
        bar(-.75 + side*.24, -1.65, .57, .055, 3.3, .055);
      }
      for (let i = 1; i <= 10; i++) bar(-.75, -.30*i, .57, .48, .04, .04);
      const g = mergeGeometries(parts);
      parts.forEach(part => part.dispose());
      const m = new THREE.MeshStandardMaterial({ color: 0x26292e, roughness: 0.55, metalness: 0.65 });
      const im = new THREE.InstancedMesh(g, m, this.data.fire_escapes.length);
      im.castShadow = true;
      this.meshes.set("fire_escapes", im);
      this.group.add(im);
    }

    if (this.data.window_trim.length) {
      const stone = new THREE.MeshStandardMaterial({ color: 0xb8aa91, roughness: .88 });
      const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, .16, .27), stone, this.data.window_trim.length);
      im.receiveShadow = true;
      this.meshes.set("window_trim", im);
      this.group.add(im);
    }

    // 2. Cedar rooftop water towers on steel trestle base
    if (this.data.water_towers.length) {
      const g = new THREE.CylinderGeometry(1.75, 1.75, 3.8, 10);
      g.translate(0, 3.4, 0);
      const m = new THREE.MeshStandardMaterial({ color: 0x6b4f3a, roughness: 0.85, metalness: 0.05 });
      const im = new THREE.InstancedMesh(g, m, this.data.water_towers.length);
      im.castShadow = true;
      this.meshes.set("water_towers", im);
      this.group.add(im);
    }

    // 3. Prospect Heights brownstone stoops
    if (this.data.stoops.length) {
      const g = new THREE.BoxGeometry(2.1, 2.2, 3.2);
      g.translate(0, 1.1, 1.6);
      const m = new THREE.MeshStandardMaterial({ color: 0x6e4e42, roughness: 0.88, metalness: 0.0 });
      const im = new THREE.InstancedMesh(g, m, this.data.stoops.length);
      this.meshes.set("stoops", im);
      this.group.add(im);
    }

    // 4. Brick rooftop chimneys
    if (this.data.chimneys.length) {
      const g = new THREE.BoxGeometry(0.95, 2.2, 0.95);
      g.translate(0, 1.1, 0);
      const m = new THREE.MeshStandardMaterial({ color: 0x7c3e32, roughness: 0.88, metalness: 0.0 });
      const im = new THREE.InstancedMesh(g, m, this.data.chimneys.length);
      this.meshes.set("chimneys", im);
      this.group.add(im);
    }

    // 5. Seasonal May-Sep striped canvas retail awnings
    if (this.data.striped_awnings.length) {
      const g = new THREE.BoxGeometry(4.2, 0.18, 1.9);
      g.rotateX(0.32);
      const m = new THREE.MeshStandardMaterial({ color: 0x1e6b52, roughness: 0.78, metalness: 0.0 });
      const im = new THREE.InstancedMesh(g, m, this.data.striped_awnings.length);
      this.meshes.set("striped_awnings", im);
      this.group.add(im);
    }
  }

  update(year: number, month: number, isBlackout: boolean): void {
    if (!this.data) return;
    this.clock = { year, month, isBlackout };
    this.dirty = false;
    const isWarmAwningSeason = month >= 5 && month <= 9 && !isBlackout;

    (Object.keys(this.data) as Array<keyof OrnamentsDoc>).forEach((key) => {
      const im = this.meshes.get(key);
      if (!im) return;
      const items = this.data![key];
      let visibleCount = 0;
      for (let i = 0; i < items.length; i++) {
        const it = items[i];
        const active = year >= it.edtf_start && year <= it.edtf_end && (key !== "striped_awnings" || isWarmAwningSeason);
        if (!active || pilotHold(it.building_uid, year) || !this.attached.has(it.building_uid)) continue;
        this.dummy.position.set(it.x, it.y, it.z);
        this.dummy.rotation.set(0, it.yaw, 0);
        this.dummy.scale.set(it.scale_x ?? 1, key === "fire_escapes" ? it.scale_y : 1, 1);
        this.dummy.updateMatrix();
        im.setMatrixAt(visibleCount++, this.dummy.matrix);
      }
      im.count = visibleCount;
      im.visible = visibleCount > 0;
      im.boundingSphere = null;
      im.instanceMatrix.needsUpdate = true;
    });
  }

  getChimneyAnchors(year: number): Array<{ x: number; y: number; z: number }> {
    if (!this.data) return [];
    return this.data.chimneys
      .filter((c) => !pilotHold(c.building_uid, year) && year >= c.edtf_start && year <= c.edtf_end)
      .slice(0, 32)
      .map((c) => ({ x: c.x, y: c.y + 2.3, z: c.z }));
  }

  dispose(): void {
    this.clear();
  }
}

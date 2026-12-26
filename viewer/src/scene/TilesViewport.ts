import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { TilesRenderer } from "3d-tiles-renderer";
import type { PilotManifest, TileExtras } from "../types";
import {
  buildOffAxisWebGLProjectionMatrix,
  createArchivalPlateTexture,
  createProjectiveBuildingMaterial,
} from "./ProjectiveShader";

interface LoadedTileRecord {
  extras: TileExtras;
  rootObject: THREE.Object3D;
  materials: THREE.ShaderMaterial[];
  meshes: THREE.Mesh[];
}

export interface ViewportCallbacks {
  onSelectBuilding: (extras: TileExtras) => void;
  onStatsUpdate: (loaded: number, visible: number) => void;
  onSplatStatus: (msg: string) => void;
}

const CONDITION_COLORS: Record<string, string> = {
  intact: "#94a3b8",
  ruin: "#b45349",
  rebuilt: "#6ee7b7",
  damaged: "#fbbf24",
  vacant_lot: "#475569",
};

export class TilesViewport {
  private canvas: HTMLCanvasElement;
  private renderer: THREE.WebGLRenderer;
  private scene: THREE.Scene;
  private camera: THREE.PerspectiveCamera;
  private controls: OrbitControls;
  private callbacks: ViewportCallbacks;

  private tilesRenderer: TilesRenderer | null = null;
  private tileRecords = new Map<string, LoadedTileRecord>();
  private meshToExtras = new Map<THREE.Mesh, TileExtras>();
  private selectedUid: string | null = null;

  private orthoPlane: THREE.Mesh | null = null;
  private orthoTextureCache = new Map<string, THREE.Texture>();
  private texLoader = new THREE.TextureLoader();

  private frustumHelper: THREE.LineSegments | null = null;
  private histCam = new THREE.PerspectiveCamera(48, 1.5, 1.0, 420.0);
  private depthRT: THREE.WebGLRenderTarget;
  private depthOverrideMat = new THREE.MeshDepthMaterial();
  private sharedUniforms: {
    uHistView: THREE.IUniform<THREE.Matrix4>;
    uHistProj: THREE.IUniform<THREE.Matrix4>;
    uHistForward: THREE.IUniform<THREE.Vector3>;
    uHistPhotoTex: THREE.IUniform<THREE.Texture>;
    uHistDepthTex: THREE.IUniform<THREE.Texture>;
    uPhotoBlend: THREE.IUniform<number>;
    uProvenanceLens: THREE.IUniform<number>;
  };

  private activeManifest: PilotManifest | null = null;
  private activeYear = 1977;
  private orthoYear = 1951;
  private orthoOpacity = 0.92;
  private cxShiftFrac = 0.04;
  private showFrustum = true;
  private depthDirty = true;

  private splatObject: THREE.Object3D | null = null;
  private raycaster = new THREE.Raycaster();
  private pointerDownPos = new THREE.Vector2();
  private rafId = 0;
  private resizeObserver: ResizeObserver;
  private disposed = false;

  constructor(canvas: HTMLCanvasElement, callbacks: ViewportCallbacks) {
    this.canvas = canvas;
    this.callbacks = callbacks;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color("#070b14");
    this.scene.fog = new THREE.FogExp2("#070b14", 0.0012);

    this.camera = new THREE.PerspectiveCamera(46, 16 / 9, 0.5, 4000);
    this.camera.position.set(-140, 125, 165);

    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.maxPolarAngle = Math.PI * 0.49;
    this.controls.target.set(0, 8, 0);
    this.controls.update();

    // Subtle ground reference grid beneath ortho plane
    const grid = new THREE.GridHelper(900, 45, 0x1e293b, 0x0f172a);
    grid.position.y = -0.3;
    this.scene.add(grid);

    const amb = new THREE.AmbientLight(0xdbeafe, 0.65);
    const dir = new THREE.DirectionalLight(0xfffbeb, 0.9);
    dir.position.set(-120, 220, 140);
    this.scene.add(amb, dir);

    // Off-screen depth render target for Pass 1 (shadow-map depth occlusion)
    const depthTex = new THREE.DepthTexture(512, 512, THREE.UnsignedIntType);
    depthTex.format = THREE.DepthFormat;
    depthTex.minFilter = THREE.NearestFilter;
    depthTex.magFilter = THREE.NearestFilter;
    this.depthRT = new THREE.WebGLRenderTarget(512, 512, {
      depthBuffer: true,
      stencilBuffer: false,
      depthTexture: depthTex,
    });

    const fallbackPlate = createArchivalPlateTexture(
      "CHRONONYC 4D CALIBRATION PLATE",
      "Two-pass depth-occluded projective shader (Green-tier)",
      "#38bdf8",
    );

    this.sharedUniforms = {
      uHistView: { value: new THREE.Matrix4() },
      uHistProj: { value: new THREE.Matrix4() },
      uHistForward: { value: new THREE.Vector3(0, 0, -1) },
      uHistPhotoTex: { value: fallbackPlate },
      uHistDepthTex: { value: this.depthRT.depthTexture! },
      uPhotoBlend: { value: 0.65 },
      uProvenanceLens: { value: 0.35 },
    };

    this.resizeObserver = new ResizeObserver(() => this.handleResize());
    this.resizeObserver.observe(canvas.parentElement ?? canvas);
    this.handleResize();

    canvas.addEventListener("pointerdown", this.onPointerDown);
    canvas.addEventListener("pointerup", this.onPointerUp);
    canvas.addEventListener("webglcontextlost", (e) => {
      e.preventDefault();
      cancelAnimationFrame(this.rafId);
    });

    this.animate();
  }

  private handleResize(): void {
    const parent = this.canvas.parentElement;
    if (!parent) return;
    const w = Math.max(parent.clientWidth, 1);
    const h = Math.max(parent.clientHeight, 1);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    if (this.tilesRenderer) {
      this.tilesRenderer.setResolutionFromRenderer(this.camera, this.renderer);
    }
  }

  public async loadPilot(manifest: PilotManifest, year: number, orthoYear: number): Promise<void> {
    this.activeManifest = manifest;
    this.activeYear = year;
    this.orthoYear = orthoYear;
    this.selectedUid = null;

    // Tear down prior TilesRenderer
    if (this.tilesRenderer) {
      this.scene.remove(this.tilesRenderer.group);
      this.tilesRenderer.dispose();
      this.tilesRenderer = null;
    }
    this.tileRecords.clear();
    this.meshToExtras.clear();

    if (this.orthoPlane) {
      this.scene.remove(this.orthoPlane);
      this.orthoPlane.geometry.dispose();
      (this.orthoPlane.material as THREE.Material).dispose();
      this.orthoPlane = null;
    }

    // Update synthetic archival plate for the active historical frustum
    const f = manifest.sample_frustum;
    const oldTex = this.sharedUniforms.uHistPhotoTex.value;
    if (oldTex instanceof THREE.CanvasTexture) {
      oldTex.dispose();
    }
    this.sharedUniforms.uHistPhotoTex.value = createArchivalPlateTexture(
      manifest.pilot_slug === "charlotte_st" ? "NARA NAID 176392 PROXY (1977-10-05)" : "GRAND ARMY PLAZA PROXY (1941-02-01)",
      manifest.pilot_slug === "charlotte_st" ? "Charlotte St Block 2966 — Federal PD Calibration Grid" : "Eastern Pkwy / Central Library — Open Gov Calibration Grid",
      manifest.pilot_slug === "charlotte_st" ? "#f43f5e" : "#10b981",
    );

    this.cxShiftFrac = f.principal_point_shift_xy[0];
    this.updateHistoricalCamera();

    // Position OrbitControls nicely for each pilot slice
    if (manifest.pilot_slug === "charlotte_st") {
      this.camera.position.set(-145, 118, 170);
      this.controls.target.set(0, 8, 0);
    } else {
      this.camera.position.set(-220, 175, -180);
      this.controls.target.set(10, 10, 60);
    }
    this.controls.update();

    // Build real OGC 3D Tiles 1.1 streaming renderer via 3DTilesRendererJS 0.5.5
    const tiles = new TilesRenderer(manifest.tileset_url);
    tiles.errorTarget = 2;
    tiles.setCamera(this.camera);
    tiles.setResolutionFromRenderer(this.camera, this.renderer);

    // Cancel root.transform (EPSG:4978 ECEF) -> local Three.js Y-up (X=East, Y=Up, Z=-North)
    let aligned = false;
    tiles.addEventListener("load-tileset", () => {
      const rootNode = tiles.root as {
        transform?: number[];
        cached?: { transform?: THREE.Matrix4 };
      } | null;
      if (!aligned && rootNode) {
        let mRoot: THREE.Matrix4 | null = null;
        if (rootNode.transform && rootNode.transform.length === 16) {
          mRoot = new THREE.Matrix4().fromArray(rootNode.transform);
        } else if (rootNode.cached?.transform instanceof THREE.Matrix4) {
          mRoot = rootNode.cached.transform.clone();
        }
        if (mRoot) {
          aligned = true;
          const mInv = mRoot.clone().invert();
          const mZupToYup = new THREE.Matrix4().makeRotationX(-Math.PI / 2);
          tiles.group.matrixAutoUpdate = false;
          tiles.group.matrix.copy(mZupToYup).multiply(mInv);
          tiles.group.updateMatrixWorld(true);
        }
      }
      this.depthDirty = true;
    });

    tiles.addEventListener("load-model", (evt: unknown) => {
      const e = evt as { scene: THREE.Object3D; tile: { extras?: TileExtras } };
      const extras = e.tile?.extras;
      if (!extras || !extras.building_uid) return;

      const baseHex = CONDITION_COLORS[extras.condition_state] ?? "#94a3b8";
      const mats: THREE.ShaderMaterial[] = [];
      const meshes: THREE.Mesh[] = [];

      e.scene.traverse((obj) => {
        if (obj instanceof THREE.Mesh) {
          const hasColor = Boolean(obj.geometry.getAttribute("color"));
          const mat = createProjectiveBuildingMaterial(baseHex, this.sharedUniforms, hasColor);
          obj.material = mat;
          mats.push(mat);
          meshes.push(obj);
          this.meshToExtras.set(obj, extras);
        }
      });

      this.tileRecords.set(extras.building_uid, {
        extras,
        rootObject: e.scene,
        materials: mats,
        meshes,
      });

      this.applyTemporalFilter();
      this.depthDirty = true;
    });

    this.tilesRenderer = tiles;
    this.scene.add(tiles.group);

    this.setOrtho(orthoYear, this.orthoOpacity);
  }

  public setYear(year: number): void {
    this.activeYear = year;
    this.applyTemporalFilter();
    this.depthDirty = true;
  }

  private applyTemporalFilter(): void {
    const queryDate = `${String(this.activeYear).padStart(4, "0")}-07-01`;
    let visibleCount = 0;
    for (const rec of this.tileRecords.values()) {
      const from = rec.extras.valid_from_iso || "1800-01-01";
      const to = rec.extras.valid_to_iso || "2026-12-31";
      const show = queryDate >= from && queryDate <= to;
      for (const m of rec.meshes) {
        m.visible = show;
      }
      if (show) visibleCount += 1;
    }
    this.callbacks.onStatsUpdate(this.tileRecords.size, visibleCount);
  }

  public setOrtho(year: number, opacity: number): void {
    this.orthoYear = year;
    this.orthoOpacity = opacity;
    if (!this.activeManifest) return;

    if (this.orthoPlane) {
      this.orthoPlane.visible = year > 0 && opacity > 0.001;
    }
    if (year <= 0) return;

    const entry = this.activeManifest.orthos.find((o) => o.year === year) ?? this.activeManifest.orthos[0];
    if (!entry) return;

    const applyTex = (tex: THREE.Texture) => {
      tex.colorSpace = THREE.SRGBColorSpace;
      const r = entry.enu_rect;
      const w = r.east_m - r.west_m;
      const d = r.north_m - r.south_m;
      const cx = 0.5 * (r.east_m + r.west_m);
      const cz = -0.5 * (r.north_m + r.south_m);

      if (this.orthoPlane) {
        this.scene.remove(this.orthoPlane);
        this.orthoPlane.geometry.dispose();
        (this.orthoPlane.material as THREE.Material).dispose();
      }
      const geo = new THREE.PlaneGeometry(w, d);
      geo.rotateX(-Math.PI / 2);
      const mat = new THREE.MeshBasicMaterial({
        map: tex,
        transparent: true,
        opacity: this.orthoOpacity,
        depthWrite: false,
      });
      this.orthoPlane = new THREE.Mesh(geo, mat);
      this.orthoPlane.position.set(cx, -0.05, cz);
      this.orthoPlane.renderOrder = -1;
      this.scene.add(this.orthoPlane);
    };

    const cached = this.orthoTextureCache.get(entry.url);
    if (cached) {
      applyTex(cached);
    } else {
      this.texLoader.load(entry.url, (loaded) => {
        this.orthoTextureCache.set(entry.url, loaded);
        if (this.orthoYear === entry.year) {
          applyTex(loaded);
        }
      });
    }
  }

  public setProvenanceLens(value01: number): void {
    this.sharedUniforms.uProvenanceLens.value = value01;
  }

  public setPhotoBlend(value01: number): void {
    this.sharedUniforms.uPhotoBlend.value = value01;
    this.depthDirty = true;
  }

  public setPrincipalPointShift(shiftFrac: number): void {
    this.cxShiftFrac = shiftFrac;
    this.updateHistoricalCamera();
    this.depthDirty = true;
  }

  public setShowFrustum(visible: boolean): void {
    this.showFrustum = visible;
    if (this.frustumHelper) this.frustumHelper.visible = visible;
  }

  public selectByUid(uid: string): void {
    this.selectedUid = uid;
    for (const [key, rec] of this.tileRecords.entries()) {
      const sel = key === uid ? 1.0 : 0.0;
      for (const m of rec.materials) {
        m.uniforms.uSelected.value = sel;
      }
      if (key === uid) {
        this.callbacks.onSelectBuilding(rec.extras);
      }
    }
  }

  private updateHistoricalCamera(): void {
    if (!this.activeManifest) return;
    const f = this.activeManifest.sample_frustum;
    this.histCam.position.set(...f.pos_enu_xyz);
    this.histCam.lookAt(...f.target_enu_xyz);
    this.histCam.updateMatrixWorld(true);

    const W = 768;
    const H = 512;
    const fovRad = THREE.MathUtils.degToRad(f.fov_deg);
    const fPx = (0.5 * W) / Math.tan(fovRad * 0.5);
    const cx = W * (0.5 + this.cxShiftFrac);
    const cy = H * (0.5 + f.principal_point_shift_xy[1]);

    const P = buildOffAxisWebGLProjectionMatrix(W, H, fPx, cx, cy, 1.0, 420.0);
    this.histCam.projectionMatrix.copy(P);
    this.histCam.projectionMatrixInverse.copy(P).invert();

    this.sharedUniforms.uHistProj.value.copy(P);
    this.sharedUniforms.uHistView.value.copy(this.histCam.matrixWorldInverse);
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(this.histCam.quaternion).normalize();
    this.sharedUniforms.uHistForward.value.copy(fwd);

    if (this.frustumHelper) {
      this.scene.remove(this.frustumHelper);
      this.frustumHelper.geometry.dispose();
      (this.frustumHelper.material as THREE.Material).dispose();
    }
    this.frustumHelper = this.buildFrustumWireframe(this.histCam, 45.0);
    this.frustumHelper.visible = this.showFrustum;
    this.scene.add(this.frustumHelper);
  }

  private buildFrustumWireframe(cam: THREE.PerspectiveCamera, rangeM: number): THREE.LineSegments {
    const corners = [
      new THREE.Vector3(-1, -1, 1),
      new THREE.Vector3(1, -1, 1),
      new THREE.Vector3(1, 1, 1),
      new THREE.Vector3(-1, 1, 1),
    ];
    const farPts = corners.map((c) => {
      c.applyMatrix4(cam.projectionMatrixInverse);
      c.multiplyScalar(rangeM / Math.max(Math.abs(c.z), 0.1));
      c.applyMatrix4(cam.matrixWorld);
      return c;
    });
    const o = cam.position.clone();
    const pts: number[] = [];
    const addEdge = (a: THREE.Vector3, b: THREE.Vector3) => pts.push(a.x, a.y, a.z, b.x, b.y, b.z);
    for (let i = 0; i < 4; i++) {
      addEdge(o, farPts[i]);
      addEdge(farPts[i], farPts[(i + 1) % 4]);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    return new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0x38bdf8 }));
  }

  public async loadSplatUrl(url: string, label: string): Promise<void> {
    this.callbacks.onSplatStatus(`Loading ${label}…`);
    try {
      // Lazy-load Spark.js 2.x only when user supplies a .spz/.ply hero splat
      const sparkMod = await import("@sparkjsdev/spark");
      if (this.splatObject) {
        this.scene.remove(this.splatObject);
        this.splatObject = null;
      }
      const splat = new sparkMod.SplatMesh({ url });
      this.splatObject = splat;
      this.scene.add(splat);
      this.callbacks.onSplatStatus(`Loaded: ${label}`);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      this.callbacks.onSplatStatus(`Splat error: ${msg}`);
    }
  }

  private onPointerDown = (e: PointerEvent): void => {
    this.pointerDownPos.set(e.clientX, e.clientY);
  };

  private onPointerUp = (e: PointerEvent): void => {
    const moveDist = Math.hypot(e.clientX - this.pointerDownPos.x, e.clientY - this.pointerDownPos.y);
    if (moveDist > 5) return; // Ignore orbit drags
    const rect = this.canvas.getBoundingClientRect();
    const ndc = new THREE.Vector2(
      ((e.clientX - rect.left) / rect.width) * 2 - 1,
      -((e.clientY - rect.top) / rect.height) * 2 + 1,
    );
    this.raycaster.setFromCamera(ndc, this.camera);
    const pickable: THREE.Mesh[] = [];
    for (const rec of this.tileRecords.values()) {
      for (const m of rec.meshes) {
        if (m.visible) pickable.push(m);
      }
    }
    const hits = this.raycaster.intersectObjects(pickable, false);
    if (hits.length > 0 && hits[0].object instanceof THREE.Mesh) {
      const extras = this.meshToExtras.get(hits[0].object);
      if (extras) {
        this.selectByUid(extras.building_uid);
      }
    }
  };

  private renderPass1Depth(): void {
    if (!this.tilesRenderer) return;
    const prevOverride = this.scene.overrideMaterial;
    const prevBg = this.scene.background;
    const prevFrustumVis = this.frustumHelper?.visible ?? false;
    const prevOrthoVis = this.orthoPlane?.visible ?? false;

    if (this.frustumHelper) this.frustumHelper.visible = false;
    if (this.orthoPlane) this.orthoPlane.visible = false;
    this.scene.background = null;
    this.scene.overrideMaterial = this.depthOverrideMat;

    this.renderer.setRenderTarget(this.depthRT);
    this.renderer.clear(true, true, false);
    this.renderer.render(this.scene, this.histCam);
    this.renderer.setRenderTarget(null);

    this.scene.overrideMaterial = prevOverride;
    this.scene.background = prevBg;
    if (this.frustumHelper) this.frustumHelper.visible = prevFrustumVis;
    if (this.orthoPlane) this.orthoPlane.visible = prevOrthoVis;
    this.depthDirty = false;
  }

  private animate = (): void => {
    if (this.disposed) return;
    this.rafId = requestAnimationFrame(this.animate);
    this.controls.update();
    if (this.tilesRenderer) {
      this.camera.updateMatrixWorld();
      this.tilesRenderer.update();
    }
    if (this.depthDirty && this.sharedUniforms.uPhotoBlend.value > 0.001) {
      this.renderPass1Depth();
    }
    this.renderer.render(this.scene, this.camera);
  };

  public getSelectedUid(): string | null {
    return this.selectedUid;
  }

  public dispose(): void {
    this.disposed = true;
    cancelAnimationFrame(this.rafId);
    this.resizeObserver.disconnect();
    this.canvas.removeEventListener("pointerdown", this.onPointerDown);
    this.canvas.removeEventListener("pointerup", this.onPointerUp);
    this.depthRT.dispose();
    this.renderer.dispose();
  }
}

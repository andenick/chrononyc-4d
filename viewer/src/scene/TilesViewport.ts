import { PilotDelivery } from "./PilotDelivery";
import { pilotHold, withheld } from "./PilotHolds";
import * as THREE from "three";
import {available, fitSubject, type Subject} from "./SubjectView";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { KTX2Loader } from "three/examples/jsm/loaders/KTX2Loader.js";
import { TilesRenderer } from "3d-tiles-renderer";
import type { HistoricalSnapshot, PilotManifest, TileExtras, WeatherState } from "../types";
import { buildOffAxisWebGLProjectionMatrix, createArchivalPlateTexture } from "./ProjectiveShader";
import {
  ChronoSharedUniforms,
  PbrMaterialSpec,
  createChronoPbrMaterial,
  normalizeBuildingGeometryAttributes,
} from "./PbrHistoricalMaterial";
import { MapLayerEngine } from "./MapLayerEngine";
import { InstancedOrnaments } from "./InstancedOrnaments";
import { UrbanPhenologyTrees } from "./UrbanPhenologyTrees";
import { SeasonalWeatherEngine, computeSolarPosition, doyToMonthDay } from "./SeasonalWeatherEngine";

interface LoadedTileRecord {
  extras: TileExtras;
  rootObject: THREE.Object3D;
  materials: THREE.MeshStandardMaterial[];
  meshes: THREE.Mesh[];
  overview?: THREE.Mesh;
}

interface MaterialsManifestEntry {
  material_id: string;
  base_color_hex: string;
  roughness: number;
  metallic: number;
  albedo_url: string;
  normal_url: string;
  orm_url: string;
}

interface MaterialsManifestDoc {
  interior_atlas_url: string;
  materials: MaterialsManifestEntry[];
}

export interface ViewportCallbacks {
  onSelectBuilding: (extras: TileExtras) => void;
  onClearInspector: () => void;
  onDelivery: (counts: string, issue: string, retryable: boolean) => void;
  onStatsUpdate: (loaded: number, visible: number, drawCalls: number, triangles: number) => void;
  onWeatherUpdate: (state: WeatherState) => void;
  onSplatStatus: (msg: string) => void;
}

export class TilesViewport {
  private canvas: HTMLCanvasElement;
  private renderer: THREE.WebGLRenderer;
  private scene: THREE.Scene;
  private camera: THREE.PerspectiveCamera;
  private controls: OrbitControls;
  private callbacks: ViewportCallbacks;
  private ktx2Loader: KTX2Loader;
  private pmremGenerator: THREE.PMREMGenerator;
  private sunLight: THREE.DirectionalLight;
  private ambLight: THREE.HemisphereLight;
  private fog: THREE.FogExp2;

  private mapEngine: MapLayerEngine;
  private ornaments: InstancedOrnaments;
  private trees: UrbanPhenologyTrees;
  private weatherEngine: SeasonalWeatherEngine;

  private pbrSpecs = new Map<string, PbrMaterialSpec>();
  private pbrSpecs1k = new Map<string, PbrMaterialSpec>();
  private pbrSpecs2k = new Map<string, PbrMaterialSpec>();
  private interiorAtlas1k: THREE.Texture | null = null;
  private interiorAtlas2k: THREE.Texture | null = null;
  private activePbrTier: "1k" | "2k" = "1k";
  private fallbackPbrSpec: PbrMaterialSpec;
  private materialsLoaded = false;

  private delivery?: PilotDelivery;
  private loadSequence = 0;

  public retryModels(evict = false): void {
    this.canvas.dataset.idle = "no";
    this.delivery?.retry(evict);
  }

  private tilesRenderer: TilesRenderer | null = null;
  private tileRecords = new Map<string, LoadedTileRecord>();
  private meshToExtras = new Map<THREE.Mesh, TileExtras>();
  private selectedUid: string | null = null;

  private frustumHelper: THREE.LineSegments | null = null;
  private histCam = new THREE.PerspectiveCamera(48, 1.5, 1.0, 420.0);
  private depthRT: THREE.WebGLRenderTarget;
  private depthOverrideMat = new THREE.MeshDepthMaterial();
  private sharedUniforms: ChronoSharedUniforms;

  private activeManifest: PilotManifest | null = null;
  private activeYear = 1977;
  private activeDoy = 278; // Oct 5
  private activeSolarHour = 11.5;
  private primaryOrtho = 1951;
  private compareOrtho = 2024;
  private orthoOpacity = 0.96;
  private cxShiftFrac = 0.04;
  private showFrustum = false;
  private depthDirty = true;

  private splatObject: THREE.Object3D | null = null;
  private raycaster = new THREE.Raycaster();
  private pointerDownPos = new THREE.Vector2();
  private rafId = 0;
  private lastCalls = -1;
  private lastTriangles = -1;
  private lastSize = -1;
  private resizeObserver: ResizeObserver;
  private disposed = false;

  constructor(canvas: HTMLCanvasElement, callbacks: ViewportCallbacks) {
    this.canvas = canvas;
    this.callbacks = callbacks;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.08;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.shadowMap.autoUpdate = false;
    this.renderer.shadowMap.needsUpdate = true;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color("#0f172a");
    this.fog = new THREE.FogExp2("#0f172a", 0.0009);
    this.scene.fog = this.fog;

    this.camera = new THREE.PerspectiveCamera(46, 16 / 9, 0.5, 4000);
    this.camera.position.set(-145, 118, 170);

    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.maxPolarAngle = Math.PI * 0.49;
    this.controls.target.set(0, 8, 0);
    this.controls.update();

    // Procedural PMREM environment sky (zero external HDR fetch, zero licensing risk)
    this.pmremGenerator = new THREE.PMREMGenerator(this.renderer);
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color("#6b8fb5");
    const envGround = new THREE.Mesh(
      new THREE.PlaneGeometry(40, 40).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: "#3d3a36" }),
    );
    envGround.position.y = -3;
    const envSun = new THREE.Mesh(
      new THREE.SphereGeometry(2, 8, 8),
      new THREE.MeshBasicMaterial({ color: "#fff3d1" }),
    );
    envSun.position.set(-10, 14, 10);
    envScene.add(envGround, envSun);
    this.scene.environment = this.pmremGenerator.fromScene(envScene, 0.04).texture;

    // Ground grid subtle reference beneath terrain
    const grid = new THREE.GridHelper(900, 45, 0x1e293b, 0x0f172a);
    grid.position.y = -2.2;
    this.scene.add(grid);

    this.ambLight = new THREE.HemisphereLight(0xdbeafe, 0x334155, 0.65);
    this.sunLight = new THREE.DirectionalLight(0xfffbeb, 1.85);
    this.sunLight.position.set(-140, 220, 130);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(1024, 1024);
    this.sunLight.shadow.camera.near = 20;
    this.sunLight.shadow.camera.far = 900;
    const s = 320;
    this.sunLight.shadow.camera.left = -s;
    this.sunLight.shadow.camera.right = s;
    this.sunLight.shadow.camera.top = s;
    this.sunLight.shadow.camera.bottom = -s;
    this.sunLight.shadow.bias = -0.0005;
    this.scene.add(this.ambLight, this.sunLight);

    // KTX2 transcoder pointing to local public/basis/
    this.ktx2Loader = new KTX2Loader();
    this.ktx2Loader.setTranscoderPath("./basis/");
    this.ktx2Loader.detectSupport(this.renderer);

    // Fallback safe PBR DataTextures (1x1)
    const fbAlb = new THREE.DataTexture(new Uint8Array([190, 180, 168, 255]), 1, 1, THREE.RGBAFormat);
    fbAlb.colorSpace = THREE.SRGBColorSpace;
    fbAlb.needsUpdate = true;
    const fbNrm = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1, THREE.RGBAFormat);
    fbNrm.needsUpdate = true;
    const fbOrm = new THREE.DataTexture(new Uint8Array([255, 215, 0, 255]), 1, 1, THREE.RGBAFormat);
    fbOrm.needsUpdate = true;
    this.fallbackPbrSpec = {
      albedo: fbAlb,
      normal: fbNrm,
      orm: fbOrm,
      tintHex: "#ffffff",
      roughness: 0.85,
      metalness: 0.0,
    };

    // Off-screen depth render target for Pass 1 (shadow-map historical depth occlusion)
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
      "Two-pass depth-occluded PBR projective shader (Green-tier)",
      "#38bdf8",
    );

    const fbAtlas = new THREE.DataTexture(new Uint8Array([210, 185, 145, 255]), 1, 1, THREE.RGBAFormat);
    fbAtlas.colorSpace = THREE.SRGBColorSpace;
    fbAtlas.needsUpdate = true;

    this.sharedUniforms = {
      uHistView: { value: new THREE.Matrix4() },
      uHistProj: { value: new THREE.Matrix4() },
      uHistForward: { value: new THREE.Vector3(0, 0, -1) },
      uHistPhotoTex: { value: fallbackPlate },
      uHistDepthTex: { value: this.depthRT.depthTexture! },
      uInteriorAtlasTex: { value: fbAtlas },
      uPhotoBlend: { value: 0.25 },
      uProvenanceLens: { value: 0.0 },
      uColorProvLens: { value: 0.0 },
      uColorizeMix: { value: 1.0 },
      uSnowCover: { value: 0.0 },
      uRainWetness: { value: 0.0 },
      uNightWindowIntensity: { value: 0.0 },
      uVacancyRate: { value: 0.08 },
      uEraYear: { value: 1977.0 },
      uSelectedUidHash: { value: 0.0 },
      uPartyWallActive: { value: 1.0 },
    };

    this.mapEngine = new MapLayerEngine(this.scene, this.ktx2Loader);
    this.ornaments = new InstancedOrnaments(this.scene);
    this.trees = new UrbanPhenologyTrees(this.scene);
    this.weatherEngine = new SeasonalWeatherEngine(this.scene);

    // A manual orbit cancels automatic fitting until the next subject request.
    this.controls.addEventListener("start",this.beginOrbit);
    this.controls.addEventListener("end",this.endOrbit);
    this.resizeObserver = new ResizeObserver(() => this.handleResize());
    this.resizeObserver.observe(canvas.parentElement ?? canvas);
    // Dated warnings can change available height without resizing the canvas.
    for(const panel of document.querySelectorAll(".viewport-wrap .hud-top,.viewport-wrap .hud-legend,#context-banner")){
      this.resizeObserver.observe(panel);
    }
    this.handleResize();

    canvas.addEventListener("pointerdown", this.onPointerDown);
    canvas.addEventListener("pointerup", this.onPointerUp);
    canvas.addEventListener("webglcontextlost", (e) => {
      e.preventDefault();
      cancelAnimationFrame(this.rafId);
    });

    this.animate();
  }

  public async initSharedResources(): Promise<HistoricalSnapshot[]> {
    const [, snapshots] = await Promise.all([
      this.loadPbrMaterials(),
      this.weatherEngine.loadWeatherRollup("./data/usw00094728_daily_1869_2026.json.gz"),
    ]);
    return snapshots;
  }

  private async loadPbrMaterials(): Promise<void> {
    if (this.materialsLoaded) return;
    try {
      const res = await fetch("./materials_ktx2_1k/materials_manifest.json");
      if (!res.ok) return;
      const doc = (await res.json()) as MaterialsManifestDoc;

      // Load shared 4x4 interior room atlas
      try {
        const atlas = await this.ktx2Loader.loadAsync(doc.interior_atlas_url);
        atlas.colorSpace = THREE.SRGBColorSpace;
        atlas.wrapS = THREE.ClampToEdgeWrapping;
        atlas.wrapT = THREE.ClampToEdgeWrapping;
        atlas.needsUpdate = true;
        this.interiorAtlas1k = atlas;
        this.sharedUniforms.uInteriorAtlasTex.value = atlas;
      } catch {
        // fallback stays active
      }

      // Load 1K PBR material sets (packed R=AO, G=Roughness, B=Metalness)
      await Promise.all(
        doc.materials.map(async (m) => {
          try {
            const [albedo, normal, orm] = await Promise.all([
              this.ktx2Loader.loadAsync(m.albedo_url),
              this.ktx2Loader.loadAsync(m.normal_url),
              this.ktx2Loader.loadAsync(m.orm_url),
            ]);
            albedo.colorSpace = THREE.SRGBColorSpace;
            normal.colorSpace = THREE.NoColorSpace;
            orm.colorSpace = THREE.NoColorSpace;
            for (const tex of [albedo, normal, orm]) {
              tex.wrapS = THREE.RepeatWrapping;
              tex.wrapT = THREE.RepeatWrapping;
              tex.anisotropy = 4;
              tex.needsUpdate = true;
            }
            const spec: PbrMaterialSpec = {
              albedo,
              normal,
              orm,
              tintHex: "#ffffff",
              roughness: m.roughness,
              metalness: m.metallic,
            };
            this.pbrSpecs1k.set(m.material_id, spec);
            this.pbrSpecs.set(m.material_id, spec);
          } catch {
            const fb: PbrMaterialSpec = {
              ...this.fallbackPbrSpec,
              tintHex: m.base_color_hex,
              roughness: m.roughness,
              metalness: m.metallic,
            };
            this.pbrSpecs1k.set(m.material_id, fb);
            this.pbrSpecs.set(m.material_id, fb);
          }
        }),
      );
      this.materialsLoaded = true;
    } catch {
      this.materialsLoaded = true;
    }
  }

  private applyPbrSpecsToLiveMaterials(): void {
    for (const rec of this.tileRecords.values()) {
      for (const mat of rec.materials) {
        const spec = this.pbrSpecs.get(mat.name) ?? this.pbrSpecs1k.get(mat.name);
        if (!spec) continue;
        mat.map = spec.albedo;
        mat.normalMap = spec.normal;
        mat.aoMap = spec.orm;
        mat.roughnessMap = spec.orm;
        mat.metalnessMap = spec.orm;
        mat.needsUpdate = true;
      }
    }
  }

  private disposeTextureMap(map: Map<string, PbrMaterialSpec>): void {
    const fallbackTex = new Set<THREE.Texture>([
      this.fallbackPbrSpec.albedo,
      this.fallbackPbrSpec.normal,
      this.fallbackPbrSpec.orm,
    ]);
    for (const spec of map.values()) {
      for (const tex of [spec.albedo, spec.normal, spec.orm]) {
        if (!fallbackTex.has(tex)) tex.dispose();
      }
    }
    map.clear();
  }

  /**
   * Lazily upgrade to optional 2048x2048 desktop PBR KTX2 sets without changing
   * CHRONO_PBR_CACHE_KEY, sampler count (8/16), or default 1K startup fetches.
   */
  public async setPbrTier(
    tier: "1k" | "2k",
    baseUrl = "./materials_ktx2_2k",
  ): Promise<{ activeTier: "1k" | "2k"; message: string }> {
    await this.loadPbrMaterials();
    if (tier === "1k") {
      this.pbrSpecs = new Map(this.pbrSpecs1k);
      if (this.interiorAtlas1k) this.sharedUniforms.uInteriorAtlasTex.value = this.interiorAtlas1k;
      this.activePbrTier = "1k";
      this.applyPbrSpecsToLiveMaterials();
      this.disposeTextureMap(this.pbrSpecs2k);
      if (this.interiorAtlas2k) {
        this.interiorAtlas2k.dispose();
        this.interiorAtlas2k = null;
      }
      return { activeTier: "1k", message: "1K default active" };
    }

    if (this.renderer.capabilities.maxTextureSize < 4096) {
      return { activeTier: this.activePbrTier, message: "GPU maxTextureSize < 4096 (1K active)" };
    }

    try {
      const res = await fetch(`${baseUrl}/materials_manifest.json`);
      if (!res.ok) {
        return { activeTier: this.activePbrTier, message: "2K desktop pack not staged locally (1K active)" };
      }
      const doc = (await res.json()) as MaterialsManifestDoc;
      if (this.pbrSpecs2k.size > 0) this.disposeTextureMap(this.pbrSpecs2k);
      if (this.interiorAtlas2k) {
        this.interiorAtlas2k.dispose();
        this.interiorAtlas2k = null;
      }

      if (doc.interior_atlas_url) {
        try {
          const atlas2k = await this.ktx2Loader.loadAsync(doc.interior_atlas_url);
          atlas2k.colorSpace = THREE.SRGBColorSpace;
          atlas2k.wrapS = THREE.ClampToEdgeWrapping;
          atlas2k.wrapT = THREE.ClampToEdgeWrapping;
          atlas2k.needsUpdate = true;
          this.interiorAtlas2k = atlas2k;
          this.sharedUniforms.uInteriorAtlasTex.value = atlas2k;
        } catch {
          // keep 1K interior atlas active if 2K atlas unavailable
        }
      }

      let upgraded = 0;
      const merged = new Map<string, PbrMaterialSpec>(this.pbrSpecs1k);
      await Promise.all(
        doc.materials.map(async (m) => {
          try {
            const [albedo, normal, orm] = await Promise.all([
              this.ktx2Loader.loadAsync(m.albedo_url),
              this.ktx2Loader.loadAsync(m.normal_url),
              this.ktx2Loader.loadAsync(m.orm_url),
            ]);
            albedo.colorSpace = THREE.SRGBColorSpace;
            normal.colorSpace = THREE.NoColorSpace;
            orm.colorSpace = THREE.NoColorSpace;
            for (const tex of [albedo, normal, orm]) {
              tex.wrapS = THREE.RepeatWrapping;
              tex.wrapT = THREE.RepeatWrapping;
              tex.anisotropy = 4;
              tex.needsUpdate = true;
            }
            const spec: PbrMaterialSpec = {
              albedo,
              normal,
              orm,
              tintHex: "#ffffff",
              roughness: m.roughness,
              metalness: m.metallic,
            };
            this.pbrSpecs2k.set(m.material_id, spec);
            merged.set(m.material_id, spec);
            upgraded++;
          } catch {
            // gracefully keep 1K fallback for individual material
          }
        }),
      );
      if (upgraded === 0) {
        if (this.interiorAtlas2k) {
          this.interiorAtlas2k.dispose();
          this.interiorAtlas2k = null;
        }
        if (this.interiorAtlas1k) this.sharedUniforms.uInteriorAtlasTex.value = this.interiorAtlas1k;
        return { activeTier: "1k", message: "2K textures failed to decode (1K active)" };
      }
      this.pbrSpecs = merged;
      this.activePbrTier = "2k";
      this.applyPbrSpecsToLiveMaterials();
      return { activeTier: "2k", message: `2K active (${upgraded} set${upgraded === 1 ? "" : "s"})` };
    } catch {
      return { activeTier: this.activePbrTier, message: "2K desktop pack unavailable (1K active)" };
    }
  }

  private handleResize(): void {
    this.clearEstimate?.();
    const parent = this.canvas.parentElement;
    if (!parent) return;
    const w = Math.max(parent.clientWidth, 1);
    const h = Math.max(parent.clientHeight, 1);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.refitSubject();
    if (this.tilesRenderer) {
      this.tilesRenderer.setResolutionFromRenderer(this.camera, this.renderer);
    }
  }

  public async loadPilot(
    manifest: PilotManifest,
    year: number,
    orthoYear: number,
    doy?: number,
    solarHour?: number,
  ): Promise<void> {
    const sequence = ++this.loadSequence;
    this.delivery = undefined;
    this.priorView=undefined;
    this.beforeSubject=undefined;
    this.releaseFraming();
    this.callbacks.onDelivery("Loading building index…", "", false);
    for (const key of ["inventory","coverage","idle","settled"]) delete this.canvas.dataset[key];
    this.mapEngine.hideAerial();
    this.activeManifest = manifest;
    this.activeYear = year;
    if (typeof doy === "number") this.activeDoy = doy;
    if (typeof solarHour === "number") this.activeSolarHour = solarHour;
    this.primaryOrtho = orthoYear;
    this.selectedUid = null;
    this.disposeSplat();
    // RT-07 Fix: Always clear #inspector-body when switching pilots
    this.callbacks.onClearInspector();

    await this.loadPbrMaterials();
    if (sequence !== this.loadSequence || this.disposed) return;
    if (this.tilesRenderer) {
      this.scene.remove(this.tilesRenderer.group);
      this.tilesRenderer.dispose();
      this.tilesRenderer = null;
    }
    this.tileRecords.forEach((rec) => {
      rec.materials.forEach((m) => m.dispose());
    });
    this.tileRecords.clear();
    this.meshToExtras.clear();

    const f = manifest.sample_frustum;
    const oldTex = this.sharedUniforms.uHistPhotoTex.value;
    if (oldTex instanceof THREE.CanvasTexture) oldTex.dispose();
    this.sharedUniforms.uHistPhotoTex.value = createArchivalPlateTexture(
      manifest.pilot_slug === "charlotte_st"
        ? "NARA NAID 176392 PROXY (1977-10-05)"
        : "GRAND ARMY PLAZA PROXY (1941-02-01)",
      manifest.pilot_slug === "charlotte_st"
        ? "Charlotte St Block 2966 — Federal PD Calibration Grid"
        : "Eastern Pkwy / Central Library — Open Gov Calibration Grid",
      manifest.pilot_slug === "charlotte_st" ? "#f43f5e" : "#10b981",
    );

    this.cxShiftFrac = f.principal_point_shift_xy[0];
    this.updateHistoricalCamera();

    if (manifest.pilot_slug === "charlotte_st") {
      this.camera.position.set(-148, 114, 165);
      this.controls.target.set(0, 8, 0);
    } else {
      // Frame Bailey Fountain, Soldiers' & Sailors' Arch, McKim Columns, Central Library & 1-35 Eastern Pkwy
      this.camera.position.set(-245, 96, -32);
      this.controls.target.set(-24, 18, 66);
    }
    this.controls.update();

    // Load ground/terrain, ornaments, trees & streetlights concurrently
    await Promise.all([
      this.mapEngine.loadPilot(manifest),
      this.ornaments.load(manifest.ornaments_url),
      this.trees.load(manifest),
      this.weatherEngine.loadPilotProps(manifest),
    ]);

    if (sequence !== this.loadSequence || this.disposed) return;
    const tiles = new TilesRenderer(manifest.tileset_url);
    const delivery = this.delivery = new PilotDelivery(tiles, manifest.tileset_url);
    tiles.errorTarget = 2;
    tiles.setCamera(this.camera);
    tiles.setResolutionFromRenderer(this.camera, this.renderer);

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
      if (sequence !== this.loadSequence || !extras || !extras.building_uid) return;

      const defaultMatId = extras.primary_material_id ?? extras.material_id ?? "mat_bronx_buff_ironspot_tapestry_brick";
      const isRuin = extras.condition_state === "ruin" || extras.structure_category === "ruin_shell_fire_damaged";
      const allowWindows = extras.allow_shader_windows === true && !isRuin;
      const floorHeightM = extras.floor_to_floor_m ?? 3.3;
      const bayWidthM = extras.bay_spacing_m ?? 2.6;
      const seed = (extras.building_uid.length * 13.7 + (extras.height_m || 10)) % 97;
      const mats: THREE.MeshStandardMaterial[] = [];
      const meshes: THREE.Mesh[] = [];

      let meshIdx = 0;
      e.scene.traverse((obj) => {
        if (obj instanceof THREE.Mesh) {
          normalizeBuildingGeometryAttributes(obj.geometry);
          obj.geometry.computeBoundingBox();
          obj.geometry.computeBoundingSphere();
          const origMatName = Array.isArray(obj.material)
            ? obj.material[0]?.name
            : (obj.material as THREE.Material | undefined)?.name;
          const resolvedMatId = origMatName && this.pbrSpecs.has(origMatName) ? origMatName : defaultMatId;
          const spec = this.pbrSpecs.get(resolvedMatId) ?? this.fallbackPbrSpec;
          const mat = createChronoPbrMaterial(spec, this.sharedUniforms, {
            isRuin,
            isSelected: this.selectedUid === extras.building_uid,
            cellSeed: seed,
            allowWindows,
            floorHeightM,
            bayWidthM,
          });
          mat.name = resolvedMatId;
          obj.material = mat;
          obj.castShadow = meshIdx === 0 || Boolean(extras.has_hero_geometry);
          obj.receiveShadow = true;
          mats.push(mat);
          meshes.push(obj);
          this.meshToExtras.set(obj, extras);
          obj.onAfterRender = (_renderer, _scene, camera) => {
            if (camera === this.camera) delivery.drawn.add(extras.building_uid);
          };
          meshIdx++;
        }
      });

      this.tileRecords.set(extras.building_uid, {
        extras,
        rootObject: e.scene,
        materials: mats,
        meshes,
      });

      tiles.group.updateMatrixWorld(true);
      this.applyTemporalFilter();
      this.renderer.shadowMap.needsUpdate = true;
      this.depthDirty = true;
    });

    tiles.addEventListener("tile-visibility-change", ({ tile, visible }) => {
      this.clearEstimate?.();
      // A cached tile can leave or rejoin without a load/dispose event.
      // Rebuild both passes against the attached geometry at the next draw.
      this.renderer.shadowMap.needsUpdate = true;
      this.depthDirty = true;
      const uid = (tile.extras as TileExtras | undefined)?.building_uid;
      if (uid) this.ornaments.setAttached(uid, visible && !withheld.has(uid));
    });

    // RT-07 Lifecycle Cleanup: dispose cloned materials/geometries on evicted tiles
    tiles.addEventListener("dispose-model", (evt: unknown) => {
      const e = evt as { scene?: THREE.Object3D; tile?: { extras?: TileExtras } };
      if (e.scene) {
        e.scene.traverse((obj) => {
          if (obj instanceof THREE.Mesh) {
            this.meshToExtras.delete(obj);
            if (Array.isArray(obj.material)) obj.material.forEach((m) => m.dispose());
            else if (obj.material) (obj.material as THREE.Material).dispose();
            obj.geometry?.dispose();
          }
        });
      }
      const uid = e.tile?.extras?.building_uid;
      if (uid) this.tileRecords.delete(uid);
      this.renderer.shadowMap.needsUpdate = true;
      this.depthDirty = true;
    });

    this.tilesRenderer = tiles;
    this.scene.add(tiles.group);

    this.setDateTime(year, this.activeDoy, this.activeSolarHour);
  }

  public sunReading="";
  public setDateTime(year: number, doy: number, solarHour: number): void {
    this.clearEstimate?.();
    this.activeYear = year;
    if(this.framing?.pending)this.refitSubject();
    this.activeDoy = doy;
    this.activeSolarHour = solarHour;
    this.sharedUniforms.uEraYear.value = year;
    // Party-wall scars visible during post-fire demolition window 1973-1985
    this.sharedUniforms.uPartyWallActive.value = year >= 1973 && year <= 1988 ? 1.0 : 0.0;
    // Illustrative pilot-wide dimming for 1974-1983 South Bronx night windows
    const isBronxCrisis = this.activeManifest?.pilot_slug === "charlotte_st" && year >= 1974 && year <= 1983;
    this.sharedUniforms.uVacancyRate.value = isBronxCrisis ? 0.68 : 0.08;

    this.applyTemporalFilter();
    this.mapEngine.setYear(year);

    const [lon, lat] = this.activeManifest?.center_wgs84 ?? [-73.93, 40.75];
    const wState = this.weatherEngine.evaluate(
      year,
      doy,
      solarHour,
      lat,
      lon,
      this.activeManifest?.pilot_slug ?? "charlotte_st",
      this.ornaments.getChimneyAnchors(year),
    );
    const { month, iso } = doyToMonthDay(year, doy);
    this.ornaments.update(year, month, wState.isBlackout);
    this.trees.update(iso, doy, wState.gdd10Cum ?? 0, wState.tminC ?? 10, wState.snowCover);

    const solar = computeSolarPosition(lat, lon, doy, solarHour, year);
    this.sunLight.position.copy(solar.dir).multiplyScalar(280);
    const elev01 = Math.max(0, Math.min(1, solar.elevationDeg / 45));
    const isNight = wState.nightFactor;

    // Sky & fog color response across diurnal & blackout / blizzard states
    if (wState.isBlackout) {
      this.scene.background = new THREE.Color("#04060b");
      this.fog.color.set("#04060b");
      this.fog.density = 0.0014;
      this.ambLight.color.set("#dbeafe");
      this.ambLight.intensity = 0.14;
      this.sharedUniforms.uNightWindowIntensity.value = 0.0;
    } else if (isNight > 0.65) {
      this.scene.background = new THREE.Color("#070d1a");
      this.fog.color.set("#070d1a");
      this.fog.density = 0.0012 + wState.coalHaze * 0.0012;

      this.ambLight.intensity = 0.34;
      this.ambLight.color.set(wState.lampColorHex);
      this.sharedUniforms.uNightWindowIntensity.value = isNight;
    } else {
      const skyDay = new THREE.Color("#8fb2d6");
      const skyGolden = new THREE.Color("#d9a373");
      const skyStorm = new THREE.Color("#9aa8b8");
      const skyCol = skyGolden.clone().lerp(skyDay, elev01);
      if (wState.rainWetness > 0.25 || wState.snowCover > 0.2) skyCol.lerp(skyStorm, 0.55);
      this.scene.background = skyCol;
      this.fog.color.copy(skyCol);
      this.fog.density = 0.00055 + wState.coalHaze * 0.0011 + wState.rainWetness * 0.0005;
      this.sunLight.color.set(elev01 < 0.3 ? "#ffd6a0" : "#fffaf0");

      this.ambLight.color.set("#dbeafe");
      this.ambLight.intensity = 0.55 + elev01 * 0.25;
      this.sharedUniforms.uNightWindowIntensity.value = isNight;
    }

    const direct=solar.elevationDeg>0;
    this.sunLight.intensity=direct ? 0.9 + elev01 * 1.15 : 0;
    this.sunLight.castShadow=direct;
    this.sunReading="Azimuth "+solar.azimuthDeg.toFixed(1)+"° · elevation "+solar.elevationDeg.toFixed(1)+
      "° · "+(direct ? "above horizon" : "direct light off");
    this.sharedUniforms.uSnowCover.value = wState.snowCover;
    this.sharedUniforms.uRainWetness.value = wState.rainWetness;
    const autumnLeaf = doy >= 270 && doy <= 335 ? Math.sin(((doy - 270) / 65) * Math.PI) : 0.0;
    this.mapEngine.updateWeather(
      wState.snowCover,
      wState.rainWetness,
      autumnLeaf,
      solar.dir,
      direct ? this.sunLight.color : new THREE.Color(0),
      isNight,
    );

    this.callbacks.onWeatherUpdate(wState);
    this.renderer.shadowMap.needsUpdate = true;
    this.depthDirty = true;
  }

  private applyTemporalFilter(): void {
    const { iso } = doyToMonthDay(this.activeYear, this.activeDoy);
    if (this.selectedUid) {
      const children = this.tilesRenderer?.root?.children as { extras?: TileExtras }[] | undefined;
      const x = this.tileRecords.get(this.selectedUid)?.extras ??
        children?.find(c=>c.extras?.building_uid === this.selectedUid)?.extras;
      if (pilotHold(this.selectedUid, this.activeYear) || (x && (iso < x.valid_from_iso || iso > x.valid_to_iso))) {
        this.clearSelection();
      }
    }
    for (const rec of this.tileRecords.values()) {
      const from = rec.extras.valid_from_iso || "1800-01-01";
      const to = rec.extras.valid_to_iso || "2026-12-31";
      const show = !pilotHold(rec.extras.building_uid, this.activeYear) && iso >= from && iso <= to;
      rec.rootObject.visible = show;
    }
    this.renderer.shadowMap.needsUpdate = true;
    // Publish counts after drawing the newly filtered scene.
    this.lastCalls = -1;
  }

  private clearEstimate?:()=>void;

  onViewChange(clear:()=>void):void {
    if(this.clearEstimate)this.controls.removeEventListener("change",this.clearEstimate);
    this.clearEstimate=clear;
    this.controls.addEventListener("change",clear);
  }

  private priorView?: {eye:THREE.Vector3; target:THREE.Vector3};

  private framing?:{subject:Subject;reverse:boolean;pending:boolean};
  private releaseFraming=()=>{ this.framing=undefined; };
  // OrbitControls starts on pointer down. A plain selection click is not a pan.
  private beginOrbit=()=>this.controls.addEventListener("change",this.releaseFraming);
  private endOrbit=()=>this.controls.removeEventListener("change",this.releaseFraming);

  private refitSubject() {
    const state=this.framing;
    if(!state)return;
    state.pending=true;
    if(this.priorView || !available(state.subject,this.activeYear))return;
    const pose=fitSubject(state.subject,state.reverse,this.canvas,this.camera.fov);
    if(!pose)return;
    this.moveCamera(pose.eye,pose.target);
    state.pending=false;
  }

  private beforeSubject?:{
    eye: THREE.Vector3; target: THREE.Vector3;
    previous?: {eye:THREE.Vector3; target:THREE.Vector3};
  };

  private moveCamera(eye:THREE.Vector3,target:THREE.Vector3) {
    const damping=this.controls.enableDamping;
    this.controls.enableDamping=false;
    try {
      this.controls.update();
      this.camera.position.copy(eye);
      this.controls.target.copy(target);
      this.controls.update();
      this.renderer.shadowMap.needsUpdate=true;
    } finally {
      this.controls.enableDamping=damping;
    }
  }

  frameSubject(subject:Subject,reverse:boolean) {
    if(subject.area!==this.activeManifest?.pilot_slug || !available(subject,this.activeYear))return false;
    const pose=fitSubject(subject,reverse,this.canvas,this.camera.fov);
    if(!pose)return false;
    this.beforeSubject??={eye:this.camera.position.clone(),target:this.controls.target.clone(),previous:this.priorView};
    this.priorView=undefined;
    this.moveCamera(pose.eye,pose.target);
    this.framing={subject,reverse,pending:false};
    return true;
  }

  leaveSubject() {
    if(!this.beforeSubject)return;
    const {eye,target,previous}=this.beforeSubject;
    this.releaseFraming();
    this.beforeSubject=undefined;
    this.priorView=previous;
    this.moveCamera(eye,target);
  }

  get aboveActive():boolean { return !!this.priorView; }

  /** Lift around the same target. Keep the original view until explicitly restored. */
  toggleAbove():void {
    const controls=this.controls;
    const damping=controls.enableDamping;
    controls.enableDamping=false;
    try {
      controls.update(); // Consume any residual pan/orbit before setting the new position.
      if(this.priorView){
        this.camera.position.copy(this.priorView.eye);
        controls.target.copy(this.priorView.target);
        this.priorView=undefined;
      } else {
        this.priorView={eye:this.camera.position.clone(),target:controls.target.clone()};
        const orbit=new THREE.Spherical().setFromVector3(this.camera.position.clone().sub(controls.target));
        orbit.phi=THREE.MathUtils.degToRad(16);
        this.camera.position.setFromSpherical(orbit).add(controls.target);
      }
      controls.update();
    } finally {
      controls.enableDamping=damping;
    }
    if(this.framing?.pending)this.refitSubject();
  }

  /** Instantaneous screen-area estimate. Never used to infer imagery dates or approve geometry. */
  sampleGround():{visible:number; total:number}|null {
    const r=this.renderer, camera=this.camera;
    if(!this.aerial.primary || this.inspectingAerial || this.sourceFraction || r.getContext().isContextLost())return null;
    const width=Math.max(1,Math.round(384*Math.min(1,camera.aspect)));
    const height=Math.max(1,Math.round(384*Math.min(1,1/camera.aspect)));
    const rt=new THREE.WebGLRenderTarget(width,height);
    const pixels=new Uint8Array(width*height*4);
    const mask=camera.layers.mask, background=this.scene.background, previous=r.getRenderTarget();
    const shadow=r.shadowMap.needsUpdate;
    const sample=(layer:number)=>{
      camera.layers.set(layer);
      r.render(this.scene,camera);
      pixels.fill(0);
      r.readRenderTargetPixels(rt,0,0,width,height,pixels);
      return pixels;
    };
    try {
      r.setRenderTarget(rt);
      r.shadowMap.needsUpdate=false;
      this.scene.background=this.inspectionBackdrop;
      this.mapEngine.setGroundMask(true);
      const marked=(i:number)=>pixels[i]===255 && pixels[i+1]===0 && pixels[i+2]===255;
      sample(2);
      const reference=new Uint8Array(width*height);
      let total=0,visible=0;
      for(let i=0;i<reference.length;i++){
        if(marked(i*4)){reference[i]=1;total++;}
      }
      if(total<100)return null;
      sample(0);
      for(let i=0;i<reference.length;i++)if(reference[i] && marked(i*4))visible++;
      return {visible,total};
    } finally {
      this.mapEngine.setGroundMask(false);
      this.scene.background=background;
      camera.layers.mask=mask;
      r.setRenderTarget(previous);
      r.shadowMap.needsUpdate=shadow;
      rt.dispose();
    }
  }


  private inspectingAerial = false;
  private sourceFraction = 0;
  private modelsOnAerial = false;
  private readonly canvasSize = new THREE.Vector2();
  private readonly oldScissor = new THREE.Vector4();

  public setSourceFraction(fraction:number, models:boolean):void {
    this.sourceFraction=fraction;
    this.modelsOnAerial=fraction>0 && models;
    this.mapEngine.setAerialInspection(this.inspectingAerial || this.modelsOnAerial);
  }

  /** Repaint only the left strip. Never crop the camera or change which tiles are requested. */
  private renderSourceStrip():void {
    const r=this.renderer;
    const backdrop=this.scene.background;
    const mask=this.camera.layers.mask;
    const scissorTest=r.getScissorTest();
    const autoReset=r.info.autoReset;
    r.getScissor(this.oldScissor);
    const size=r.getSize(this.canvasSize);
    try {
      r.info.autoReset=false; // Count the second draw as part of the same frame.
      r.setScissor(0,0,size.x*this.sourceFraction,size.y);
      r.setScissorTest(true);
      this.camera.layers.set(2);
      this.mapEngine.setAerialInspection(true);
      this.scene.background=this.inspectionBackdrop;
      r.render(this.scene,this.camera);
    } finally {
      this.scene.background=backdrop;
      this.mapEngine.setAerialInspection(this.modelsOnAerial);
      this.camera.layers.mask=mask;
      r.setScissor(this.oldScissor);
      r.setScissorTest(scissorTest);
      r.info.autoReset=autoReset;
    }
  }

  private readonly inspectionBackdrop = new THREE.Color("#0d1c27");
  private readonly auditInventory = new URLSearchParams(location.search).get("audit") === "1";

  public setAerialInspection(enabled: boolean): void {
    this.inspectingAerial = enabled;
    this.camera.layers.set(enabled ? 2 : 0);
    this.mapEngine.setAerialInspection(enabled);
  }

  public get aerial(){return this.mapEngine.aerial}

  public async setOrtho(year: number, opacity: number, compareYear?: number): Promise<void> {
    this.clearEstimate?.();
    this.primaryOrtho = year > 0 ? year : this.primaryOrtho;
    if (typeof compareYear === "number") this.compareOrtho = compareYear;
    this.orthoOpacity = year <= 0 ? 0.0 : opacity;
    this.mapEngine.setOpacity(this.orthoOpacity);
    if(year<=0)this.mapEngine.hideAerial();
    else if(this.activeManifest){
      await this.mapEngine.setOrthoLayers(this.primaryOrtho, this.compareOrtho, this.activeManifest);
    }
  }

  public setColorizeMix(value01: number): void {
    this.sharedUniforms.uColorizeMix.value = value01;
    this.mapEngine.setColorizeMix(value01);
  }

  public setProvenanceLens(value01: number): void {
    this.sharedUniforms.uProvenanceLens.value = value01;
  }

  public setColorProvLens(value01: number): void {
    this.sharedUniforms.uColorProvLens.value = value01;
    this.mapEngine.setColorProvLens(value01);
  }

  public setSwipe(pos: number, loupe: boolean): void {
    this.mapEngine.setSwipe(pos, loupe);
  }

  public setStreetscapeMix(value01: number): void {
    this.mapEngine.setStreetscapeMix(value01);
  }

  public setCensus(visible:boolean):void {
    this.trees.showCensus=visible;
    this.setDateTime(this.activeYear,this.activeDoy,this.activeSolarHour);
    this.depthDirty=true;
  }

  public setIllustrations(visible:boolean):void {
    this.trees.showIllustrations=visible;
    this.weatherEngine.showIllustrations=visible;
    this.setDateTime(this.activeYear,this.activeDoy,this.activeSolarHour);
    this.depthDirty=true;
  }

  public get streetObjects(){
    return {census:this.trees.censusCount,examples:this.trees.illustrationCount,lamps:this.weatherEngine.lampCount};
  }

  public setShadowStudy(enabled: boolean): void {
    this.mapEngine.setShadowStudy(enabled);
    // The normal view retains the default shadow filter.
    this.sunLight.shadow.radius = enabled ? 0.15 : 1;
    this.renderer.shadowMap.needsUpdate = true;
    this.depthDirty = true;
  }

  public setEstimatedRails(visible: boolean): void {
    this.clearEstimate?.();
    this.mapEngine.setEstimatedRails(visible);
  }

  public setPolicyOverlay(visible: boolean): void {
    this.clearEstimate?.();
    this.mapEngine.setPolicyOverlayVisible(visible);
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

  public clearSelection(): void {
    this.selectedUid = null;
    for (const rec of this.tileRecords.values()) for (const mat of rec.materials) {
      if (mat.userData.uIsSelected) mat.userData.uIsSelected.value = 0;
    }
    this.callbacks.onClearInspector();
  }

  public selectByUid(uid: string): void {
    if (pilotHold(uid, this.activeYear)) return;
    // Minimap selections may be outside the current 3D frustum.
    const children = this.tilesRenderer?.root?.children as { extras?: TileExtras }[] | undefined;
    const extras = this.tileRecords.get(uid)?.extras ?? children?.find(c => c.extras?.building_uid === uid)?.extras;
    const { iso } = doyToMonthDay(this.activeYear,this.activeDoy);
    if (!extras || iso < extras.valid_from_iso || iso > extras.valid_to_iso) return;
    this.selectedUid = uid;
    for (const [key, rec] of this.tileRecords.entries()) {
      const sel = key === uid ? 1.0 : 0.0;
      for (const m of rec.materials) {
        if (m.userData.uIsSelected) m.userData.uIsSelected.value = sel;
      }
    }
    this.callbacks.onSelectBuilding(extras);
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

  private disposeSplat(): void {
    if (!this.splatObject) return;
    this.scene.remove(this.splatObject);
    const maybeDisposable = this.splatObject as { dispose?: () => void };
    if (typeof maybeDisposable.dispose === "function") {
      try {
        maybeDisposable.dispose();
      } catch {
        // ignore disposal errors from optional splat loader
      }
    }
    this.splatObject = null;
  }

  public async loadSplatUrl(
    url: string,
    label: string,
    enuOffset?: [number, number, number],
  ): Promise<void> {
    this.callbacks.onSplatStatus(`Loading ${label}…`);
    try {
      const sparkMod = await import("@sparkjsdev/spark");
      this.disposeSplat();
      const splat = new sparkMod.SplatMesh({ url });
      if (enuOffset) splat.position.set(enuOffset[0], enuOffset[1], enuOffset[2]);
      this.splatObject = splat;
      this.scene.add(splat);
      this.callbacks.onSplatStatus(`Loaded: ${label}`);
    } catch (err) {
      this.callbacks.onSplatStatus(`Splat error: ${err instanceof Error ? err.message : String(err)}`);
    }
  }

  private onPointerDown = (e: PointerEvent): void => {
    this.pointerDownPos.set(e.clientX, e.clientY);
  };

  private onPointerUp = (e: PointerEvent): void => {
    const moveDist = Math.hypot(e.clientX - this.pointerDownPos.x, e.clientY - this.pointerDownPos.y);
    if (this.inspectingAerial || moveDist > 5) return;
    const rect = this.canvas.getBoundingClientRect();
    if (this.sourceFraction && e.clientX-rect.left<=rect.width*this.sourceFraction) return;
    const group = this.tilesRenderer?.group;
    if (!group || !e.isPrimary || e.button !== 0) return;
    this.camera.updateMatrixWorld();
    group.updateMatrixWorld(true);
    // TilesGroup skips child updates when the ECEF root is unchanged. Refresh
    // attached scenes explicitly and exclude cached, detached and out-of-era meshes.
    for (const child of group.children) child.updateMatrixWorld(true);
    const pickable: THREE.Mesh[] = [];
    group.traverseVisible(obj => {
      if (obj instanceof THREE.Mesh && this.meshToExtras.has(obj)) pickable.push(obj);
    });
    // Prefer the nearest actual triangle. Only retry missed clicks at the edges
    // of thin piers, without covering the entire open arch with a hit box.
    for (const [dx, dy] of [[0, 0], [-3, 0], [3, 0], [0, -3], [0, 3]]) {
      const ndc = new THREE.Vector2(
        ((e.clientX + dx - rect.left) / rect.width) * 2 - 1,
        1 - ((e.clientY + dy - rect.top) / rect.height) * 2,
      );
      this.raycaster.setFromCamera(ndc, this.camera);
      const hit = this.raycaster.intersectObjects(pickable, false)[0];
      if (hit) {
        this.selectByUid(this.meshToExtras.get(hit.object as THREE.Mesh)!.building_uid);
        return;
      }
    }
  };

  private renderPass1Depth(): void {
    if (!this.tilesRenderer) return;
    const prevOverride = this.scene.overrideMaterial;
    const prevBg = this.scene.background;
    const prevFrustumVis = this.frustumHelper?.visible ?? false;

    if (this.frustumHelper) this.frustumHelper.visible = false;
    this.scene.background = null;
    this.scene.overrideMaterial = this.depthOverrideMat;

    this.renderer.setRenderTarget(this.depthRT);
    this.renderer.clear(true, true, false);
    this.renderer.render(this.scene, this.histCam);
    this.renderer.setRenderTarget(null);

    this.scene.overrideMaterial = prevOverride;
    this.scene.background = prevBg;
    if (this.frustumHelper) this.frustumHelper.visible = prevFrustumVis;
    this.depthDirty = false;
  }

  // Leave room under 250 for terrain, foliage, weather and instanced details.
  // GLB primitives for one building share local coordinates and face metadata.
  // In wide views only, shade distant ordinary buildings with their primary
  // material in one pass. Keep every triangle and the same selection target.
  private budgetBuildingPasses(group: THREE.Group): void {
    const attached = new Set(group.children);
    let passes = 0;
    const candidates: { record: LoadedTileRecord; distance: number }[] = [];
    for (const record of this.tileRecords.values()) {
      const { rootObject, meshes, extras } = record;
      if (!rootObject.visible || !attached.has(rootObject)) continue;
      passes += meshes.length;
      if (meshes.length < 2 || extras.has_hero_geometry || extras.condition_state === "ruin" ||
          !extras.allow_shader_windows || extras.building_uid === this.selectedUid) {
        if (record.overview?.visible) {
          record.overview.visible = false;
          for (const mesh of meshes) mesh.visible = true;
        }
        continue;
      }
      const first = meshes[0];
      const center = first.geometry.boundingSphere!.center.clone().applyMatrix4(first.matrixWorld);
      candidates.push({ record, distance: center.distanceToSquared(this.camera.position) });
    }
    if (passes > 218) candidates.sort((a, b) => b.distance - a.distance);
    for (const { record } of candidates) {
      const { meshes, extras, materials } = record;
      const simplify = passes > 218;
      if (simplify && !record.overview) {
        const first = meshes[0];
        if (!meshes.every(m => m.parent === first.parent && m.matrix.equals(first.matrix))) continue;
        const geometry = mergeGeometries(meshes.map(m => m.geometry));
        if (!geometry) continue;
        const primary = materials.find(m => m.name === extras.primary_material_id) ?? materials[0];
        const mesh = new THREE.Mesh(geometry, primary);
        mesh.applyMatrix4(first.matrix);
        mesh.castShadow = mesh.receiveShadow = true;
        first.parent!.add(mesh);
        mesh.updateMatrixWorld(true);
        this.meshToExtras.set(mesh, extras);
        mesh.onAfterRender = first.onAfterRender;
        record.overview = mesh;
      }
      if (simplify) passes -= meshes.length - 1;
      if (record.overview) {
        record.overview.visible = simplify;
        for (const mesh of meshes) mesh.visible = !simplify;
      }
    }
  }

  private animate = (): void => {
    if (this.disposed) return;
    this.rafId = requestAnimationFrame(this.animate);
    this.controls.update();
    if (this.tilesRenderer) {
      this.camera.updateMatrixWorld();
      this.tilesRenderer.update();
      this.budgetBuildingPasses(this.tilesRenderer.group);
      this.ornaments.flush();
    }
    if (this.depthDirty && this.sharedUniforms.uPhotoBlend.value > 0.001) {
      this.renderPass1Depth();
    }
    const backdrop = this.scene.background;
    if (this.inspectingAerial) this.scene.background = this.inspectionBackdrop;
    this.delivery?.drawn.clear();
    this.renderer.render(this.scene, this.camera);
    this.scene.background = backdrop;
    if (this.sourceFraction && !this.inspectingAerial) this.renderSourceStrip();
    if (this.delivery && this.tilesRenderer) {
      let eligibleCount = 0, attachedCount = 0;
      for (const rec of this.tileRecords.values()) {
        if (!rec.rootObject.visible) continue;
        eligibleCount++;
        if (rec.rootObject.parent === this.tilesRenderer.group) attachedCount++;
      }
      this.delivery.publish(this.tileRecords.size, eligibleCount, attachedCount, this.callbacks.onDelivery);
    }
    if (this.auditInventory && this.tilesRenderer && this.delivery) {
      const tiles = this.tilesRenderer;
      const loaded = [...this.tileRecords.keys()].sort();
      const eligible = loaded.filter(uid => this.tileRecords.get(uid)!.rootObject.visible);
      const attached = eligible.filter(uid => this.tileRecords.get(uid)!.rootObject.parent === tiles.group);
      // Candidate IDs are independent of the camera layer and do not imply visible pixels.
      this.canvas.dataset.selectedUid = this.selectedUid ?? "";
      this.canvas.dataset.inventory = JSON.stringify({ loaded, eligible, attached });
      const d = this.delivery;
      this.canvas.dataset.coverage = JSON.stringify({
        requested: [...d.requested].sort(), failed: [...d.failed.keys()].sort(),
        rootFailed: d.rootFailed, drawn: [...d.drawn].sort(),
      });
      const settled = tiles.loadProgress === 1 && !!tiles.root;
      this.canvas.dataset.settled = settled ? "yes" : "no";
      this.canvas.dataset.idle = settled && loaded.length && !d.rootFailed && !d.failed.size ? "yes" : "no";
    }
    // The strip, if present, is accumulated in the renderer's main-frame totals.
    // Update on changes so a brief inspection never shows the prior layer's calls.
    const {calls,triangles}=this.renderer.info.render;
    if (calls!==this.lastCalls || triangles!==this.lastTriangles || this.tileRecords.size!==this.lastSize) {
      this.lastCalls=calls;
      this.lastTriangles=triangles;
      this.lastSize=this.tileRecords.size;
      let vis = 0;
      for (const rec of this.tileRecords.values()) if (rec.rootObject.visible) vis++;
      this.callbacks.onStatsUpdate(this.lastSize,vis,calls,triangles);
    }
  };

  public getSelectedUid(): string | null {
    return this.selectedUid;
  }

  public dispose(): void {
    this.disposed = true;
    this.loadSequence++;
    this.tilesRenderer?.dispose();
    cancelAnimationFrame(this.rafId);
    this.endOrbit();
    this.controls.removeEventListener("start",this.beginOrbit);
    this.controls.removeEventListener("end",this.endOrbit);
    this.resizeObserver.disconnect();
    if(this.clearEstimate)this.controls.removeEventListener("change",this.clearEstimate);
    this.clearEstimate=undefined;
    this.canvas.removeEventListener("pointerdown", this.onPointerDown);
    this.canvas.removeEventListener("pointerup", this.onPointerUp);
    this.disposeSplat();
    this.disposeTextureMap(this.pbrSpecs1k);
    this.disposeTextureMap(this.pbrSpecs2k);
    this.interiorAtlas1k?.dispose();
    this.interiorAtlas2k?.dispose();
    this.mapEngine.dispose();
    this.ornaments.dispose();
    this.trees.dispose();
    this.weatherEngine.dispose();
    this.ktx2Loader.dispose();
    this.pmremGenerator.dispose();
    this.depthRT.dispose();
    this.renderer.dispose();
  }
}

import aerialPins from "./aerialPins.json";
import * as THREE from "three";
import { KTX2Loader } from "three/examples/jsm/loaders/KTX2Loader.js";
import type { PilotManifest } from "../types";

interface TerrainDeltaMeta {
  delta_id: string;
  url: string;
  edtf_start: number;
  edtf_end: number;
  min_m: number;
  max_m: number;
  label: string;
}

interface TerrainMeta {
  pilot_slug: string;
  dem_url: string;
  dem_min_rel_m: number;
  dem_max_rel_m: number;
  grid_res: number;
  enu_rect: { west_m: number; east_m: number; south_m: number; north_m: number };
  deltas: TerrainDeltaMeta[];
}

interface MapLayerMeta {
  year: number;
  max_zoom: number;
  color_mode: string;
  color_epistemic_tier: number;
  max_delta_L: number;
  bw_url: string;
  color_url: string;
}

interface MapsManifest {
  pilot_slug: string;
  splatmap_url: string;
  layers: MapLayerMeta[];
}

/**
 * Isolated Ground & Terrain GPU Compositor (Sprint 6 / ADR-011 / ADR-012 / RT-07).
 * Uses its own ShaderMaterial (keeps splatmap samplers completely off building materials!).
 *
 * Supports:
 *  - Clipped 2017 NOAA S3 1-ft LiDAR bare-earth DEM + historical cut/fill deltas
 *    (Mt. Prospect Reservoir 1856-1940 embankment/basin; Charlotte Gardens rubble/regrade)
 *  - Capped KTX2 ETC1S aerial pyramids (1924/1951 z=18, 1996 z=19, 2024 z=20) with PNG fallback
 *  - Instant Archival B&W <-> Realistic OKLab Color crossfade
 *  - Split-screen temporal swipe & circular spotlight loupe
 *  - Class C world-space procedural streetscape detail (Belgian block/trolley rails -> asphalt -> rubble)
 *  - Seasonal snow cover, rain puddle specular roughness, autumn fallen leaf tint
 *  - Toggleable rectangular study guide
 */
export class MapLayerEngine {
  private group = new THREE.Group();
  private terrainMesh: THREE.Mesh | null = null;
  private material: THREE.ShaderMaterial;
  private shadowStudy = false;
  // Reuse the level pilot grid before displacement. Keep the aerial separate.
  private readonly receiver = new THREE.ShaderMaterial({
    lights: true,
    side: THREE.DoubleSide,
    uniforms: THREE.UniformsUtils.clone(THREE.UniformsLib.lights),
    vertexShader: THREE.ShaderLib.shadow.vertexShader,
    fragmentShader: /* glsl */ `
      #include <common>
      #include <bsdfs>
      #include <lights_pars_begin>
      #include <shadowmap_pars_fragment>
      #include <shadowmask_pars_fragment>
      void main() {
        vec3 paper = vec3(0.76, 0.79, 0.78);
        vec3 ink = vec3(0.20, 0.28, 0.36);
        gl_FragColor = vec4(mix(ink, paper, getShadowMask()), 1.0);
      }
    `,
  });
  private ktx2Loader: KTX2Loader;
  private texLoader = new THREE.TextureLoader();
  private texCache = new Map<string, THREE.Texture>();
  private deltaCache = new Map<string, THREE.Texture>();
  private fallbackTex: THREE.DataTexture;

  private terrainMeta: TerrainMeta | null = null;
  private mapsManifest: MapsManifest | null = null;
  private studyGuide: THREE.LineSegments | null = null;
  private activeYear = 1977;
  private primaryOrtho = 1951;
  private loadSequence = 0;
  private shownPrimary = 0;
  private shownCompare = 0;
  private primaryPng = false;
  private comparePng = false;

  get aerial(){
    return {primary:this.shownPrimary, compare:this.shownCompare,
      primaryPng:this.primaryPng, comparePng:this.comparePng};
  }

  hideAerial(){
    ++this.loadSequence;
    this.shownPrimary = this.shownCompare = 0;
    this.primaryPng = this.comparePng = false;
    this.syncRails();
    this.syncSurface();
  }

  private syncSurface(){
    if(this.terrainMesh)this.terrainMesh.visible = this.shadowStudy ||
      (this.shownPrimary>0 && this.material.uniforms.uOpacity.value>0.01);
  }
  private railsRequested = false;

  // A simulator control, never an assertion about service dates or track alignment.
  private syncRails(): void {
    const u = this.material.uniforms;
    u.uEstimatedRails.value = this.railsRequested && this.shownPrimary === 1924
      && this.primaryOrtho === 1924 && this.activeYear >= 1900 && this.activeYear <= 1950
      && u.uStreetscapeMix.value > 0 && u.uOpacity.value > 0.01;
  }


  constructor(parent: THREE.Scene, ktx2Loader: KTX2Loader) {
    this.ktx2Loader = ktx2Loader;
    parent.add(this.group);

    this.fallbackTex = new THREE.DataTexture(new Uint8Array([38, 48, 62, 255]), 1, 1, THREE.RGBAFormat);
    this.fallbackTex.colorSpace = THREE.SRGBColorSpace;
    this.fallbackTex.needsUpdate = true;

    const flatHeight = new THREE.DataTexture(new Uint8Array([128, 0, 0, 255]), 1, 1, THREE.RGBAFormat);
    flatHeight.needsUpdate = true;

    this.material = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: true,
      side: THREE.DoubleSide,
      uniforms: {
        uPrimaryBwTex: { value: this.fallbackTex },
        uPrimaryColorTex: { value: this.fallbackTex },
        uCompareTex: { value: this.fallbackTex },
        uPrimaryFlipY: { value: 1.0 },
        uCompareFlipY: { value: 1.0 },
        uSplatTex: { value: this.fallbackTex },
        uDemTex: { value: flatHeight },
        uDeltaTex: { value: flatHeight },
        uDemMin: { value: 0.0 },
        uDemMax: { value: 0.0 },
        uDeltaMin: { value: 0.0 },
        uDeltaMax: { value: 0.0 },
        uDeltaMix: { value: 0.0 },
        uTerrainExag: { value: 0.65 },
        uGroundMask: { value: false },
        uInspectAerial: { value: false },
        uOpacity: { value: 0.96 },
        uColorizeMix: { value: 1.0 },
        uSwipePos: { value: 1.0 },
        uLoupeMode: { value: 0.0 },
        uStreetscapeMix: { value: 0.38 },
        uEstimatedRails: { value: false },
        uLake: { value: false },
        uTrack: { value: [] },
        uEraYear: { value: 1977.0 },
        uSnowCover: { value: 0.0 },
        uRainWetness: { value: 0.0 },
        uAutumnLeaf: { value: 0.0 },
        uSunDir: { value: new THREE.Vector3(-0.4, 0.8, 0.4).normalize() },
        uSunColor: { value: new THREE.Color(0xfff5e0) },
        uNightFactor: { value: 0.0 },
        uColorProvLens: { value: 0.0 },
        uPrimaryColorTier: { value: 0.66 },
      },
      vertexShader: /* glsl */ `
        uniform sampler2D uDemTex;
        uniform sampler2D uDeltaTex;
        uniform float uDemMin;
        uniform float uDemMax;
        uniform float uDeltaMin;
        uniform float uDeltaMax;
        uniform float uDeltaMix;
        uniform float uTerrainExag;

        varying vec2 vUv;
        varying vec3 vWorldPos;
        varying float vElev;

        float decodeRG(vec4 s, float mn, float mx) {
          float n = (s.r * 255.0 * 256.0 + s.g * 255.0) / 65535.0;
          return mix(mn, mx, n);
        }

        void main() {
          vUv = uv;
          // PNG DEM & delta textures load with flipY=true (row 0 North -> t=1.0 == uv.y)
          float hDem = decodeRG(texture2D(uDemTex, uv), uDemMin, uDemMax);
          float hDelta = decodeRG(texture2D(uDeltaTex, uv), uDeltaMin, uDeltaMax) * uDeltaMix;
          // Gentle terrain displacement centered at -0.15m so buildings remain seated flush without clipping
          float disp = (hDem * 0.14 + hDelta) * uTerrainExag;
          vec3 pos = position;
          pos.y += disp;
          vElev = disp;
          vec4 wp = modelMatrix * vec4(pos, 1.0);
          vWorldPos = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: /* glsl */ `
        uniform sampler2D uPrimaryBwTex;
        uniform sampler2D uPrimaryColorTex;
        uniform sampler2D uCompareTex;
        uniform float uPrimaryFlipY;
        uniform float uCompareFlipY;
        uniform sampler2D uSplatTex;
        uniform bool uGroundMask;
        uniform bool uInspectAerial;
        uniform float uOpacity;
        uniform float uColorizeMix;
        uniform float uSwipePos;
        uniform float uLoupeMode;
        uniform float uStreetscapeMix;
        uniform bool uEstimatedRails;
        uniform bool uLake;
        uniform vec2 uTrack[10];
        uniform float uEraYear;
        uniform float uSnowCover;
        uniform float uRainWetness;
        uniform float uAutumnLeaf;
        uniform vec3 uSunDir;
        uniform vec3 uSunColor;
        uniform float uNightFactor;
        uniform float uColorProvLens;
        uniform float uPrimaryColorTier;

        varying vec2 vUv;
        varying vec3 vWorldPos;
        varying float vElev;

        float hash21(vec2 p) {
          p = fract(p * vec2(123.34, 456.21));
          p += dot(p, p + 45.32);
          return fract(p.x * p.y);
        }

        vec3 colorTierRgb(float normTier) {
          if (normTier < 0.17) return vec3(0.063, 0.725, 0.506);
          if (normTier < 0.50) return vec3(0.231, 0.510, 0.965);
          if (normTier < 0.83) return vec3(0.961, 0.620, 0.043);
          return vec3(0.925, 0.286, 0.600);
        }

        void main() {
          if (uGroundMask) { gl_FragColor = vec4(1.,0.,1.,1.); return; }
          // KTX2 textures load with flipY=false (row 0 North -> t=0.0); PNG fallbacks have flipY=true (t=1.0)
          vec2 primaryUv = vec2(vUv.x, mix(vUv.y, 1.0 - vUv.y, uPrimaryFlipY));
          vec2 compareUv = vec2(vUv.x, mix(vUv.y, 1.0 - vUv.y, uCompareFlipY));
          vec3 bwRgb = texture2D(uPrimaryBwTex, primaryUv).rgb;
          vec3 colRgb = texture2D(uPrimaryColorTex, primaryUv).rgb;
          vec3 primary = mix(bwRgb, colRgb, uColorizeMix);
          vec3 secondary = texture2D(uCompareTex, compareUv).rgb;

          // Split-screen swipe or circular loupe comparison
          float useCompare = 0.0;
          float seam = 0.0;
          if (uLoupeMode > 0.5) {
            float d = length(vUv - vec2(uSwipePos, 0.5));
            useCompare = step(d, 0.19);
            seam = smoothstep(0.008, 0.001, abs(d - 0.19));
          } else {
            useCompare = step(uSwipePos, vUv.x);
            seam = step(0.001, 1.0 - abs(uSwipePos - 1.0)) * smoothstep(0.004, 0.0005, abs(vUv.x - uSwipePos));
          }
          if (uInspectAerial) {
            // Early layers use the grayscale texture. Modern layers use native RGB.
            vec3 aerial = mix(bwRgb, secondary, useCompare);
            gl_FragColor = vec4(mix(aerial, vec3(0.02, 0.69, 0.94), seam), 1.0);
            #include <colorspace_fragment>
            return;
          }
          vec3 base = mix(primary, secondary, useCompare);

          // Class C procedural world-space streetscape micro-detail (PNG splatmap has flipY=true -> sample at vUv)
          vec4 splat = texture2D(uSplatTex, vUv);
          float wRoad = splat.r;
          float wPark = splat.b;
          float wWater = splat.a;

          // Procedural Belgian block cobble (pre-1925) -> sheet asphalt / cracks (1925-2026)
          vec2 wp = vWorldPos.xz;
          float cobble = sin(wp.x * 16.0) * sin(wp.y * 12.0);
          float fineNoise = hash21(floor(wp * 4.5));
          // Paired embedded rails follow the displaced terrain, at standard gauge.
          float rail = 0.0;
          float pixel = max(.025, .5 * length(fwidth(wp)));
          if (uEstimatedRails && useCompare < 0.5 && uEraYear >= 1900.0 && uEraYear < 1951.0) {
            float dist = 1e4;
            for (int i = 0; i < 9; i++) {
              vec2 a = uTrack[i], delta = uTrack[i+1] - a;
              float t = clamp(dot(wp-a, delta) / dot(delta, delta), 0.0, 1.0);
              dist = min(dist, length(wp - a - t*delta));
            }
            // Stop at the ends of the illustration. Clamped distance invents U-turns.
            if (dot(wp-uTrack[0],uTrack[1]-uTrack[0]) < 0.0 ||
                dot(wp-uTrack[9],uTrack[9]-uTrack[8]) > 0.0) dist = 1e4;
            float head = abs(abs(dist - 1.65) - .7175);
            rail = (1.0 - smoothstep(.055, .055 + pixel, head)) * min(1.0, .22 / pixel);
          }
          vec3 roadDetail = uEraYear < 1925.0
            ? mix(vec3(0.42, 0.41, 0.39), vec3(0.55, 0.53, 0.50), 0.5 + 0.5 * cobble)
            : mix(vec3(0.19, 0.20, 0.22), vec3(0.27, 0.28, 0.30), fineNoise);

          vec3 parkDetail = mix(vec3(0.22, 0.32, 0.16), vec3(0.32, 0.40, 0.20), fineNoise);
          // Autumn fallen leaf litter over parks and curbs
          parkDetail = mix(parkDetail, vec3(0.56, 0.34, 0.12), uAutumnLeaf * 0.55 * fineNoise);
          vec3 procRgb = mix(base, roadDetail, wRoad * uStreetscapeMix * 0.48);
          procRgb = mix(procRgb, vec3(.57,.59,.60), rail * uStreetscapeMix);
          procRgb = mix(procRgb, parkDetail, wPark * uStreetscapeMix * 0.42);
          // Only the Bronx lake remains enabled during the reservoir hold.
          float showWater = uLake && uEraYear >= 1888.0 ? wWater : 0.0;
          vec3 waterTint = mix(vec3(0.13, 0.26, 0.34), vec3(0.76, 0.85, 0.91), uSnowCover * 0.8);
          procRgb = mix(procRgb, waterTint, showWater * 0.42);

          // Rain wetness darkening & specular puddle glint
          vec3 viewDir = normalize(cameraPosition - vWorldPos);
          vec3 halfV = normalize(uSunDir + viewDir);
          float spec = pow(max(0.0, dot(vec3(0.0, 1.0, 0.0), halfV)), 42.0);
          procRgb *= (1.0 - uRainWetness * 0.30);
          procRgb += uSunColor * spec * uRainWetness * (wRoad * 0.8 + 0.2) * 0.75;

          // World-space snow cover (slightly thinner on plowed roads)
          float roadClear = mix(1.0, 0.58, wRoad);
          procRgb = mix(procRgb, vec3(0.84, 0.89, 0.94), uSnowCover * roadClear * 0.88);

          // Diurnal sun shading
          float sunLit = mix(0.22 + 0.88 * max(0.0, uSunDir.y), 0.16, uNightFactor);
          procRgb *= sunLit;

          if (uColorProvLens > 0.01) {
            procRgb = mix(procRgb, colorTierRgb(uPrimaryColorTier), uColorProvLens * 0.55);
          }

          // Crisp cyan swipe/loupe seam line
          procRgb = mix(procRgb, vec3(0.22, 0.74, 0.97), seam);

          gl_FragColor = vec4(procRgb, uOpacity);
        }
      `,
    });
  }

  // Bind a manifest slot to its shipped pixels before either cache lookup or decode.
  // Terrain and splat maps use a separate cache and cannot supply a dated image.
  private readonly aerialCache = new Map<string, THREE.Texture>();

  private async loadAerial(area: string, year: number, role: "bw"|"color"|"png", url: string) {
    const variant = year >= 1996 ? "native" : role;
    const path = role === "png" ? `./orthos/${area}_${year}.png` : `./maps/${area}/ortho_${year}_${variant}.ktx2`;
    const hash = (aerialPins as Record<string, string>)[path];
    if (!hash || path !== url) return this.fallbackTex;
    const cached = this.aerialCache.get(path);
    if (cached) return cached;
    try {
      const response = await fetch(path, {cache: "no-cache", redirect: "error"});
      if (!response.ok) return this.fallbackTex;
      const bytes = await response.arrayBuffer();
      const sum = await crypto.subtle.digest("SHA-256", bytes);
      const hex = Array.from(new Uint8Array(sum), n => n.toString(16).padStart(2, "0")).join("");
      if (hex !== hash) return this.fallbackTex;
      let tex: THREE.Texture;
      if (role === "png") {
        const blob = URL.createObjectURL(new Blob([bytes], {type: "image/png"}));
        try {
          tex = await this.texLoader.loadAsync(blob);
        } finally {
          URL.revokeObjectURL(blob);
        }
      } else {
        tex = await new Promise<THREE.Texture>((resolve, reject) => this.ktx2Loader.parse(bytes, resolve, reject));
      }
      const other = this.aerialCache.get(path);
      if (other) {
        tex.dispose();
        return other;
      }
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
      tex.needsUpdate = true;
      this.aerialCache.set(path, tex);
      return tex;
    } catch {
      return this.fallbackTex;
    }
  }

  private async loadTextureSafe(url: string): Promise<THREE.Texture> {
    if (this.texCache.has(url)) {
      return this.texCache.get(url)!;
    }
    try {
      const tex = url.endsWith(".ktx2")
        ? await this.ktx2Loader.loadAsync(url)
        : await this.texLoader.loadAsync(url);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.wrapS = THREE.ClampToEdgeWrapping;
      tex.wrapT = THREE.ClampToEdgeWrapping;
      tex.needsUpdate = true;
      this.texCache.set(url, tex);
      return tex;
    } catch {
      return this.fallbackTex;
    }
  }

  async loadPilot(manifest: PilotManifest): Promise<void> {
    this.setShadowStudy(false);
    this.hideAerial();
    this.terrainMeta = null;
    this.mapsManifest = null;
    this.deltaCache.clear();
    this.material.uniforms.uDemMin.value = this.material.uniforms.uDemMax.value = 0;
    this.material.uniforms.uSplatTex.value = this.fallbackTex;
    this.setEstimatedRails(false);
    if (this.terrainMesh) {
      this.group.remove(this.terrainMesh);
      this.terrainMesh.geometry.dispose();
      this.terrainMesh = null;
    }
    if (this.studyGuide) {
      this.group.remove(this.studyGuide);
      this.studyGuide.geometry.dispose();
      (this.studyGuide.material as THREE.Material).dispose();
      this.studyGuide = null;
    }

    const rect = manifest.orthos[0].enu_rect;
    let w = rect.east_m - rect.west_m;
    let d = rect.north_m - rect.south_m;
    let cx = 0.5 * (rect.west_m + rect.east_m);
    let cz = -0.5 * (rect.south_m + rect.north_m);

    // 1. Load clipped NOAA S3 1-ft DEM metadata & deltas
    if (manifest.terrain_meta_url) {
      try {
        const res = await fetch(manifest.terrain_meta_url);
        if (res.ok) {
          this.terrainMeta = (await res.json()) as TerrainMeta;
          const demTex = await this.loadTextureSafe(this.terrainMeta.dem_url);
          demTex.colorSpace = THREE.NoColorSpace;
          this.material.uniforms.uDemTex.value = demTex;
          this.material.uniforms.uDemMin.value = this.terrainMeta.dem_min_rel_m;
          this.material.uniforms.uDemMax.value = this.terrainMeta.dem_max_rel_m;
          for (const dt of this.terrainMeta.deltas) {
            const dTex = await this.loadTextureSafe(dt.url);
            dTex.colorSpace = THREE.NoColorSpace;
            this.deltaCache.set(dt.delta_id, dTex);
          }
          w = this.terrainMeta.enu_rect.east_m - this.terrainMeta.enu_rect.west_m;
          d = this.terrainMeta.enu_rect.north_m - this.terrainMeta.enu_rect.south_m;
          cx = 0.5 * (this.terrainMeta.enu_rect.west_m + this.terrainMeta.enu_rect.east_m);
          cz = -0.5 * (this.terrainMeta.enu_rect.south_m + this.terrainMeta.enu_rect.north_m);
        }
      } catch {
        this.terrainMeta = null;
      }
    }

    // 2. Load capped KTX2 maps manifest & Class C streetscape splatmap
    if (manifest.maps_manifest_url) {
      try {
        const res = await fetch(manifest.maps_manifest_url);
        if (res.ok) {
          const maps = (await res.json()) as MapsManifest;
          if(maps.pilot_slug!==manifest.pilot_slug) throw Error("Aerial area mismatch");
          this.mapsManifest = maps;
          const splatTex = await this.loadTextureSafe(this.mapsManifest.splatmap_url);
          splatTex.colorSpace = THREE.NoColorSpace;
          this.material.uniforms.uSplatTex.value = splatTex;
        }
      } catch {
        this.mapsManifest = null;
      }
    }

    // Legacy Class C illustration on a nominal 1024px grid. Historical registration is held.
    // Boston Road (SW→NE) and Eastern Parkway (west→east).
    this.material.uniforms.uLake.value = manifest.pilot_slug === "charlotte_st";
    const route = manifest.pilot_slug === "charlotte_st"
      ? [[0,886],[152,790],[254,721],[330,633],[395,553],[467,509],[680,490],[779,470],[870,428],[1024,305]]
      : [[610,577],[645,577],[690,579],[735,582],[780,589],[825,598],[870,609],[922,622],[975,635],[1024,647]];
    this.material.uniforms.uTrack.value = route.map(([x, y]) =>
      new THREE.Vector2(cx + w*(x/1024 - .5), cz + d*(y/1024 - .5)));

    const segs = 96;
    const geom = new THREE.PlaneGeometry(w, d, segs, segs);
    geom.rotateX(-Math.PI / 2);
    this.terrainMesh = new THREE.Mesh(geom, this.material);
    this.terrainMesh.layers.enable(2);
    this.terrainMesh.position.set(cx, -0.18, cz);
    this.terrainMesh.receiveShadow = true;
    this.syncSurface();
    this.group.add(this.terrainMesh);

    // 3. Rectangular guide only. No archival HOLC boundaries are loaded.
    const boxGeom = new THREE.EdgesGeometry(new THREE.BoxGeometry(w * 0.55, 1.5, d * 0.55));
    this.studyGuide = new THREE.LineSegments(
      boxGeom,
      new THREE.LineBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.72 }),
    );
    this.studyGuide.position.set(cx, 1.0, cz);
    this.studyGuide.visible = false;
    this.group.add(this.studyGuide);

    // The caller requests the dated pair once all pilot resources are ready.
    this.setYear(this.activeYear);
  }

  async setOrthoLayers(primaryYr: number, compareYr: number, manifest?: PilotManifest): Promise<void> {
    if(this.shownPrimary===primaryYr && this.shownCompare===compareYr)return;
    if (this.primaryOrtho !== primaryYr) this.setEstimatedRails(false);
    this.hideAerial();
    const sequence=this.loadSequence;
    this.primaryOrtho = primaryYr;
    const pair=async(year:number)=>{
      const layer=this.mapsManifest?.layers.find(l=>l.year===year);
      const fallback=manifest?.orthos.find(o=>o.year===year);
      if(!fallback || fallback.pilot_slug!==manifest?.pilot_slug)return null;
      const area=fallback.pilot_slug;
      if(layer && layer.color_epistemic_tier===(year<1996?3:1)){
        const bw=await this.loadAerial(area, year, "bw", layer.bw_url);
        const color=year>=1996 && layer.color_url===layer.bw_url?bw:await this.loadAerial(area, year, "color", layer.color_url);
        if(bw!==this.fallbackTex && color!==this.fallbackTex && color.flipY===bw.flipY){
          return {bw,color,png:false,tier:(layer.color_epistemic_tier-1)/3};
        }
      }
      // A native PNG and registered KTX2 can have different transforms AND Y origins.
      // Never blend them. Use the same unregistered fallback for both channels.
      const png=await this.loadAerial(area, year, "png", fallback.url);
      return png===this.fallbackTex?null:{bw:png,color:png,png:true,tier:year>=1996?0:0.66};
    };
    const primary=pair(primaryYr);
    const [a,b]=await Promise.all([primary,primaryYr===compareYr?primary:pair(compareYr)]);
    if(sequence!==this.loadSequence || !a || !b)return;
    const u=this.material.uniforms;
    u.uPrimaryBwTex.value=a.bw;
    u.uPrimaryColorTex.value=a.color;
    u.uPrimaryFlipY.value=a.bw.flipY?0:1;
    u.uPrimaryColorTier.value=a.tier;
    u.uCompareTex.value=b.color;
    u.uCompareFlipY.value=b.color.flipY?0:1;
    this.primaryPng=a.png;
    this.comparePng=b.png;
    this.shownPrimary=primaryYr;
    this.shownCompare=compareYr;
    this.syncSurface();
    this.syncRails();
  }

  setYear(year: number): void {
    if (year !== this.activeYear) this.setEstimatedRails(false);
    this.activeYear = year;
    this.material.uniforms.uEraYear.value = year;
    if (!this.terrainMeta) {
      this.material.uniforms.uDeltaMix.value = 0.0;
      return;
    }
    // Do not resolve the overlapping Bronx 1984 intervals by array order.
    const candidates = this.terrainMeta.deltas.filter(d =>
      year >= d.edtf_start && year <= d.edtf_end && d.delta_id !== "td_bk_mt_prospect_reservoir_1856_1940");
    const active = candidates.length === 1 ? candidates[0] : undefined;
    if (active && this.deltaCache.has(active.delta_id)) {
      this.material.uniforms.uDeltaTex.value = this.deltaCache.get(active.delta_id)!;
      this.material.uniforms.uDeltaMin.value = active.min_m;
      this.material.uniforms.uDeltaMax.value = active.max_m;
      this.material.uniforms.uDeltaMix.value = 1.0;
    } else {
      this.material.uniforms.uDeltaMix.value = 0.0;
    }
  }

  setGroundMask(enabled:boolean):void {
    this.material.uniforms.uGroundMask.value=enabled;
  }

  setAerialInspection(enabled: boolean): void {
    this.material.uniforms.uInspectAerial.value = enabled;
  }

  setShadowStudy(enabled: boolean): void {
    this.shadowStudy = enabled;
    if (enabled) this.setEstimatedRails(false);
    if (this.terrainMesh) {
      this.terrainMesh.material = enabled ? this.receiver : this.material;
      this.syncSurface();
    }
  }

  setOpacity(opacity: number): void {
    if (opacity <= 0.01) this.setEstimatedRails(false);
    this.material.uniforms.uOpacity.value = opacity;
    this.syncSurface();
  }

  setColorizeMix(mix: number): void {
    this.material.uniforms.uColorizeMix.value = mix;
  }

  setColorProvLens(mix: number): void {
    this.material.uniforms.uColorProvLens.value = mix;
  }

  setSwipe(pos: number, loupe: boolean): void {
    this.material.uniforms.uSwipePos.value = pos;
    this.material.uniforms.uLoupeMode.value = loupe ? 1.0 : 0.0;
  }

  setStreetscapeMix(mix: number): void {
    if (mix <= 0) this.setEstimatedRails(false);
    this.material.uniforms.uStreetscapeMix.value = mix;
  }

  setEstimatedRails(visible: boolean): void {
    this.railsRequested = !this.shadowStudy && visible && this.primaryOrtho === 1924
      && this.activeYear >= 1900 && this.activeYear <= 1950
      && this.material.uniforms.uOpacity.value > 0.01 && this.material.uniforms.uStreetscapeMix.value > 0;
    this.syncRails();
  }

  setPolicyOverlayVisible(visible: boolean): void {
    if (this.studyGuide) this.studyGuide.visible = visible;
  }

  updateWeather(
    snowCover: number,
    rainWetness: number,
    autumnLeaf: number,
    sunDir: THREE.Vector3,
    sunColor: THREE.Color,
    nightFactor: number,
  ): void {
    this.material.uniforms.uSnowCover.value = snowCover;
    this.material.uniforms.uRainWetness.value = rainWetness;
    this.material.uniforms.uAutumnLeaf.value = autumnLeaf;
    this.material.uniforms.uSunDir.value.copy(sunDir);
    this.material.uniforms.uSunColor.value.copy(sunColor);
    this.material.uniforms.uNightFactor.value = nightFactor;
  }

  dispose(): void {
    this.texCache.forEach((t) => t.dispose());
    this.texCache.clear();
    this.aerialCache.forEach(t => t.dispose());
    this.aerialCache.clear();
    this.receiver.dispose();
    this.material.dispose();
    if (this.terrainMesh) this.terrainMesh.geometry.dispose();
  }
}

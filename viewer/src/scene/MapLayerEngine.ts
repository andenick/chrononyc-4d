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
 *  - Toggleable NARA RG 195 PD overlay ring (zero CC-BY-NC Richmond data)
 */
export class MapLayerEngine {
  private group = new THREE.Group();
  private terrainMesh: THREE.Mesh | null = null;
  private material: THREE.ShaderMaterial;
  private ktx2Loader: KTX2Loader;
  private texLoader = new THREE.TextureLoader();
  private texCache = new Map<string, THREE.Texture>();
  private deltaCache = new Map<string, THREE.Texture>();
  private fallbackTex: THREE.DataTexture;

  private terrainMeta: TerrainMeta | null = null;
  private mapsManifest: MapsManifest | null = null;
  private holcOverlay: THREE.LineSegments | null = null;
  private activeYear = 1977;
  private primaryOrtho = 1951;
  private compareOrtho = 2024;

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
        uOpacity: { value: 0.96 },
        uColorizeMix: { value: 0.85 },
        uSwipePos: { value: 1.0 },
        uLoupeMode: { value: 0.0 },
        uStreetscapeMix: { value: 0.38 },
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
        uniform float uOpacity;
        uniform float uColorizeMix;
        uniform float uSwipePos;
        uniform float uLoupeMode;
        uniform float uStreetscapeMix;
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
          if (uEraYear >= 1900.0 && uEraYear < 1951.0) {
            float dist = 1e4;
            for (int i = 0; i < 9; i++) {
              vec2 a = uTrack[i], delta = uTrack[i+1] - a;
              float t = clamp(dot(wp-a, delta) / dot(delta, delta), 0.0, 1.0);
              dist = min(dist, length(wp - a - t*delta));
            }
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
          // Soft water sheen where Mt. Prospect Reservoir / Indian Lake exist
          float showWater = wWater * (uEraYear < 1940.0 ? 1.0 : 0.35);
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

  private async loadTextureSafe(url: string, fallbackPng?: string): Promise<THREE.Texture> {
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
      if (fallbackPng) {
        try {
          const fb = await this.texLoader.loadAsync(fallbackPng);
          fb.colorSpace = THREE.SRGBColorSpace;
          this.texCache.set(url, fb);
          return fb;
        } catch {
          return this.fallbackTex;
        }
      }
      return this.fallbackTex;
    }
  }

  async loadPilot(manifest: PilotManifest): Promise<void> {
    if (this.terrainMesh) {
      this.group.remove(this.terrainMesh);
      this.terrainMesh.geometry.dispose();
      this.terrainMesh = null;
    }
    if (this.holcOverlay) {
      this.group.remove(this.holcOverlay);
      this.holcOverlay.geometry.dispose();
      (this.holcOverlay.material as THREE.Material).dispose();
      this.holcOverlay = null;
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
          this.mapsManifest = (await res.json()) as MapsManifest;
          const splatTex = await this.loadTextureSafe(this.mapsManifest.splatmap_url);
          splatTex.colorSpace = THREE.NoColorSpace;
          this.material.uniforms.uSplatTex.value = splatTex;
        }
      } catch {
        this.mapsManifest = null;
      }
    }

    // Class C route estimates traced on the registered 1024px OTI mosaic.
    // Boston Road (SW→NE) and Eastern Parkway (west→east).
    const route = manifest.pilot_slug === "charlotte_st"
      ? [[0,886],[152,790],[254,721],[330,633],[395,553],[467,509],[680,490],[779,470],[870,428],[1024,305]]
      : [[610,577],[645,577],[690,579],[735,582],[780,589],[825,598],[870,609],[922,622],[975,635],[1024,647]];
    this.material.uniforms.uTrack.value = route.map(([x, y]) =>
      new THREE.Vector2(cx + w*(x/1024 - .5), cz + d*(y/1024 - .5)));

    const segs = 96;
    const geom = new THREE.PlaneGeometry(w, d, segs, segs);
    geom.rotateX(-Math.PI / 2);
    this.terrainMesh = new THREE.Mesh(geom, this.material);
    this.terrainMesh.position.set(cx, -0.18, cz);
    this.terrainMesh.receiveShadow = true;
    this.group.add(this.terrainMesh);

    // 3. Clean-room NARA RG 195 PD overlay boundary box (toggleable policy context, zero CC-BY-NC)
    const boxGeom = new THREE.EdgesGeometry(new THREE.BoxGeometry(w * 0.55, 1.5, d * 0.55));
    this.holcOverlay = new THREE.LineSegments(
      boxGeom,
      new THREE.LineBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.72 }),
    );
    this.holcOverlay.position.set(cx, 1.0, cz);
    this.holcOverlay.visible = false;
    this.group.add(this.holcOverlay);

    await this.setOrthoLayers(this.primaryOrtho, this.compareOrtho, manifest);
    this.setYear(this.activeYear);
  }

  async setOrthoLayers(primaryYr: number, compareYr: number, manifest?: PilotManifest): Promise<void> {
    this.primaryOrtho = primaryYr;
    this.compareOrtho = compareYr;

    const fbPrimary = manifest?.orthos.find((o) => o.year === primaryYr)?.url;
    const fbCompare = manifest?.orthos.find((o) => o.year === compareYr)?.url;
    const lyr = this.mapsManifest?.layers.find((l) => l.year === primaryYr);
    const cmp = this.mapsManifest?.layers.find((l) => l.year === compareYr);

    if (lyr) {
      const [bw, col] = await Promise.all([
        this.loadTextureSafe(lyr.bw_url, fbPrimary),
        this.loadTextureSafe(lyr.color_url, fbPrimary),
      ]);
      this.material.uniforms.uPrimaryBwTex.value = bw;
      this.material.uniforms.uPrimaryColorTex.value = col;
      this.material.uniforms.uPrimaryFlipY.value = bw.flipY ? 0.0 : 1.0;
      this.material.uniforms.uPrimaryColorTier.value = (lyr.color_epistemic_tier - 1) / 3.0;
    } else if (fbPrimary) {
      const t = await this.loadTextureSafe(fbPrimary);
      this.material.uniforms.uPrimaryBwTex.value = t;
      this.material.uniforms.uPrimaryColorTex.value = t;
      this.material.uniforms.uPrimaryFlipY.value = t.flipY ? 0.0 : 1.0;
      this.material.uniforms.uPrimaryColorTier.value = primaryYr >= 1996 ? 0.0 : 0.66;
    }

    if (cmp) {
      const cmpTex = await this.loadTextureSafe(cmp.color_url, fbCompare);
      this.material.uniforms.uCompareTex.value = cmpTex;
      this.material.uniforms.uCompareFlipY.value = cmpTex.flipY ? 0.0 : 1.0;
    } else if (fbCompare) {
      const cmpTex = await this.loadTextureSafe(fbCompare);
      this.material.uniforms.uCompareTex.value = cmpTex;
      this.material.uniforms.uCompareFlipY.value = cmpTex.flipY ? 0.0 : 1.0;
    }
  }

  setYear(year: number): void {
    this.activeYear = year;
    this.material.uniforms.uEraYear.value = year;
    if (!this.terrainMeta) {
      this.material.uniforms.uDeltaMix.value = 0.0;
      return;
    }
    const active = this.terrainMeta.deltas.find((d) => year >= d.edtf_start && year <= d.edtf_end);
    if (active && this.deltaCache.has(active.delta_id)) {
      this.material.uniforms.uDeltaTex.value = this.deltaCache.get(active.delta_id)!;
      this.material.uniforms.uDeltaMin.value = active.min_m;
      this.material.uniforms.uDeltaMax.value = active.max_m;
      this.material.uniforms.uDeltaMix.value = 1.0;
    } else {
      this.material.uniforms.uDeltaMix.value = 0.0;
    }
  }

  setOpacity(opacity: number): void {
    this.material.uniforms.uOpacity.value = opacity;
    if (this.terrainMesh) this.terrainMesh.visible = opacity > 0.01;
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
    this.material.uniforms.uStreetscapeMix.value = mix;
  }

  setPolicyOverlayVisible(visible: boolean): void {
    if (this.holcOverlay) this.holcOverlay.visible = visible;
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
    this.material.dispose();
    if (this.terrainMesh) this.terrainMesh.geometry.dispose();
  }
}

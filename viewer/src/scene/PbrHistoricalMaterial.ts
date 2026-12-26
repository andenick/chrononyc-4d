import * as THREE from "three";
import { INTERIOR_AND_PARTY_WALL_GLSL } from "./InteriorMappingChunk.glsl";

/**
 * Shared Uniform Bundle injected across ALL ChronoNYC building MeshStandardMaterials.
 * Keeps 1 single compiled WebGLProgram across all streamed .glb primitives (Policy v2.0).
 *
 * Fragment Sampler Budget Audit (iOS Safari WebGL2 max = 16):
 *   1. map (KTX2 ETC1S sRGB albedo)
 *   2. normalMap (KTX2 UASTC linear normal)
 *   3. aoMap/roughnessMap/metalnessMap (1 shared KTX2 UASTC packed ORM texture)
 *   4. envMap (PMREM procedural Sky)
 *   5. directionalShadowMap
 *   6. uHistPhotoTex (projected historical photo plate)
 *   7. uHistDepthTex (Pass-1 shadow-map depth occlusion buffer)
 *   8. uInteriorAtlasTex (4x4 KTX2 ETC1S interior room atlas)
 *   Total: 8/16 fragment samplers (PASS).
 */
export interface ChronoSharedUniforms {
  uHistView: THREE.IUniform<THREE.Matrix4>;
  uHistProj: THREE.IUniform<THREE.Matrix4>;
  uHistForward: THREE.IUniform<THREE.Vector3>;
  uHistPhotoTex: THREE.IUniform<THREE.Texture>;
  uHistDepthTex: THREE.IUniform<THREE.Texture>;
  uInteriorAtlasTex: THREE.IUniform<THREE.Texture>;
  uPhotoBlend: THREE.IUniform<number>;
  uProvenanceLens: THREE.IUniform<number>;
  uColorProvLens: THREE.IUniform<number>;
  uColorizeMix: THREE.IUniform<number>;
  uSnowCover: THREE.IUniform<number>;
  uRainWetness: THREE.IUniform<number>;
  uNightWindowIntensity: THREE.IUniform<number>;
  uVacancyRate: THREE.IUniform<number>;
  uEraYear: THREE.IUniform<number>;
  uSelectedUidHash: THREE.IUniform<number>;
  uPartyWallActive: THREE.IUniform<number>;
}

// Single module-level program cache key shared by every building material permutation!
export const CHRONO_PBR_CACHE_KEY = "chrononyc_pbr_v3_F7_M1";

/**
 * Ensures every streamed .glb BufferGeometry exposes identical attributes:
 *  - aChronoTier (vec3 from COLOR_0)
 *  - aChronoMeta (vec4 from COLOR_1: R=partyScar, G=colorTier, B=soot, A=winStyle/10)
 * Default fallback sets A = 0.0 so non-upgraded geometry NEVER gets accidental windows!
 */
export function normalizeBuildingGeometryAttributes(geom: THREE.BufferGeometry): void {
  const posAttr = geom.getAttribute("position");
  const count = posAttr ? posAttr.count : 0;

  if (!geom.getAttribute("aChronoTier")) {
    const col0 = geom.getAttribute("color");
    if (col0) {
      geom.setAttribute("aChronoTier", col0);
    } else if (count > 0) {
      const arr = new Float32Array(count * 3);
      for (let i = 0; i < count; i++) {
        arr[i * 3] = 0.231;
        arr[i * 3 + 1] = 0.51;
        arr[i * 3 + 2] = 0.965;
      }
      geom.setAttribute("aChronoTier", new THREE.BufferAttribute(arr, 3));
    }
  }

  if (!geom.getAttribute("aChronoMeta")) {
    const col1 = geom.getAttribute("color_1") ?? geom.getAttribute("color1");
    if (col1 && col1.itemSize === 4) {
      geom.setAttribute("aChronoMeta", col1);
    } else if (col1 && col1.itemSize === 3 && count > 0) {
      // Promote legacy VEC3 COLOR_1 cleanly with A = 0.0 (safe no-windows default)
      const arr = new Float32Array(count * 4);
      for (let i = 0; i < count; i++) {
        arr[i * 4] = col1.getX(i);
        arr[i * 4 + 1] = col1.getY(i);
        arr[i * 4 + 2] = col1.getZ(i);
        arr[i * 4 + 3] = 0.0;
      }
      geom.setAttribute("aChronoMeta", new THREE.BufferAttribute(arr, 4));
    } else if (count > 0) {
      const arr = new Float32Array(count * 4);
      for (let i = 0; i < count; i++) {
        arr[i * 4] = 0.0;
        arr[i * 4 + 1] = 0.66;
        arr[i * 4 + 2] = 0.14;
        arr[i * 4 + 3] = 0.0;
      }
      geom.setAttribute("aChronoMeta", new THREE.BufferAttribute(arr, 4));
    }
  }

  if (!geom.getAttribute("uv1") && geom.getAttribute("uv")) {
    geom.setAttribute("uv1", geom.getAttribute("uv"));
  }
}

export interface PbrMaterialSpec {
  albedo: THREE.Texture;
  normal: THREE.Texture;
  orm: THREE.Texture;
  tintHex: string;
  roughness: number;
  metalness: number;
}

export interface BuildingShaderOptions {
  isRuin?: boolean;
  isSelected?: boolean;
  cellSeed?: number;
  allowWindows?: boolean;
  floorHeightM?: number;
  bayWidthM?: number;
}

/**
 * Create a MeshStandardMaterial extended with our single shared Policy v2.0 onBeforeCompile hook.
 */
export function createChronoPbrMaterial(
  spec: PbrMaterialSpec,
  shared: ChronoSharedUniforms,
  opts: BuildingShaderOptions = {},
): THREE.MeshStandardMaterial {
  const mat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(spec.tintHex),
    map: spec.albedo,
    normalMap: spec.normal,
    aoMap: spec.orm,
    roughnessMap: spec.orm,
    metalnessMap: spec.orm,
    roughness: Math.max(0.10, Math.min(1.0, spec.roughness)),
    metalness: spec.metalness,
    vertexColors: false,
    side: THREE.DoubleSide,
  });

  mat.customProgramCacheKey = () => CHRONO_PBR_CACHE_KEY;

  const uIsRuin = { value: opts.isRuin ? 1.0 : 0.0 };
  const uIsSelected = { value: opts.isSelected ? 1.0 : 0.0 };
  const uCellSeed = { value: opts.cellSeed ?? 1.0 };
  const uAllowWindows = { value: opts.allowWindows === false ? 0.0 : 1.0 };
  const uFloorHeightM = { value: opts.floorHeightM ?? 3.3 };
  const uBayWidthM = { value: opts.bayWidthM ?? 2.6 };

  mat.userData.uIsSelected = uIsSelected;
  mat.userData.uIsRuin = uIsRuin;

  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, shared, {
      uIsRuin,
      uIsSelected,
      uCellSeed,
      uAllowWindows,
      uFloorHeightM,
      uBayWidthM,
    });

    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        /* glsl */ `
        #include <common>
        attribute vec3 aChronoTier;
        attribute vec4 aChronoMeta;
        varying vec3 vChronoWorldPos;
        varying vec3 vChronoWorldNormal;
        varying vec3 vChronoTier;
        varying vec4 vChronoMeta;
        varying vec2 vChronoUv;
        `,
      )
      .replace(
        "#include <worldpos_vertex>",
        /* glsl */ `
        #include <worldpos_vertex>
        vec4 chronoLocalPos = vec4( transformed, 1.0 );
        vec3 chronoLocalNormal = objectNormal;
        #ifdef USE_INSTANCING
          chronoLocalPos = instanceMatrix * chronoLocalPos;
          chronoLocalNormal = mat3( instanceMatrix ) * chronoLocalNormal;
        #endif
        vChronoWorldPos = ( modelMatrix * chronoLocalPos ).xyz;
        vChronoWorldNormal = normalize( mat3( modelMatrix ) * chronoLocalNormal );
        vChronoTier = aChronoTier;
        vChronoMeta = aChronoMeta;
        vChronoUv = uv;
        `,
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        /* glsl */ `
        #include <common>
        uniform mat4 uHistView;
        uniform mat4 uHistProj;
        uniform vec3 uHistForward;
        uniform sampler2D uHistPhotoTex;
        uniform sampler2D uHistDepthTex;
        uniform sampler2D uInteriorAtlasTex;
        uniform float uPhotoBlend;
        uniform float uProvenanceLens;
        uniform float uColorProvLens;
        uniform float uColorizeMix;
        uniform float uSnowCover;
        uniform float uRainWetness;
        uniform float uNightWindowIntensity;
        uniform float uVacancyRate;
        uniform float uPartyWallActive;
        uniform float uIsRuin;
        uniform float uIsSelected;
        uniform float uCellSeed;
        uniform float uAllowWindows;
        uniform float uFloorHeightM;
        uniform float uBayWidthM;

        varying vec3 vChronoWorldPos;
        varying vec3 vChronoWorldNormal;
        varying vec3 vChronoTier;
        varying vec4 vChronoMeta;
        varying vec2 vChronoUv;

        ${INTERIOR_AND_PARTY_WALL_GLSL}

        vec3 colorTierRgb(float normTier) {
          if (normTier < 0.17) return vec3(0.063, 0.725, 0.506); // C1 Emerald
          if (normTier < 0.50) return vec3(0.231, 0.510, 0.965); // C2 Blue
          if (normTier < 0.83) return vec3(0.961, 0.620, 0.043); // C3 Amber
          return vec3(0.925, 0.286, 0.600);                      // C4 Magenta
        }
        `,
      )
      .replace(
        "#include <color_fragment>",
        /* glsl */ `
        #include <color_fragment>
        float isRoof = step(0.65, vChronoWorldNormal.y);
        float sootAmt = vChronoMeta.b;
        float partyScar = vChronoMeta.r * uPartyWallActive * (1.0 - isRoof);
        float faceWinStyle = floor(vChronoMeta.a * 10.0 + 0.5);

        // Single-pass exposed party-wall scar (zero decal z-fighting!)
        if (partyScar > 0.35) {
          diffuseColor.rgb = computePartyWallScar(diffuseColor.rgb, vChronoUv, sootAmt);
        }

        // Continuous weathering soot darkening (stronger near top parapets / ruins)
        float heightGrad = smoothstep(0.0, 22.0, vChronoWorldPos.y);
        diffuseColor.rgb *= (1.0 - sootAmt * (0.28 + 0.24 * heightGrad));

        // Rain wetness darkening
        diffuseColor.rgb *= (1.0 - uRainWetness * 0.24);

        // POLICY v2.0 STRICT GATE: Windows ONLY on faces explicitly tagged with COLOR_1.a >= 0.1
        // AND structures permitting shader windows! Monuments, arches, fountains, colonnades,
        // reservoirs, ruins, plinths, cornices, roofs, bulkheads & party walls STAY PURE MASONRY/METAL.
        vec3 chronoEmissiveAdd = vec3(0.0);
        if (uAllowWindows > 0.5 && faceWinStyle >= 0.5 && isRoof < 0.5 && partyScar < 0.35 && uIsRuin < 0.5) {
          vec3 vDir = normalize(cameraPosition - vChronoWorldPos);
          vec3 winSample = sampleChronoFenestration(
            uInteriorAtlasTex,
            vChronoUv,
            vDir,
            normalize(vChronoWorldNormal),
            uCellSeed,
            uNightWindowIntensity,
            uVacancyRate,
            faceWinStyle,
            uFloorHeightM,
            uBayWidthM
          );
          if (winSample.r >= 0.0) {
            diffuseColor.rgb = winSample;
            chronoEmissiveAdd = max(vec3(0.0), winSample - vec3(0.35)) * uNightWindowIntensity * 0.85;
          }
        }

        // Two-pass offscreen depth-occluded historical photo projection
        if (uPhotoBlend > 0.01) {
          vec4 hViewPos = uHistView * vec4(vChronoWorldPos, 1.0);
          vec4 hClip = uHistProj * hViewPos;
          if (hClip.w > 0.0) {
            vec3 hNdc = hClip.xyz / hClip.w;
            if (abs(hNdc.x) <= 1.0 && abs(hNdc.y) <= 1.0 && hNdc.z >= -1.0 && hNdc.z <= 1.0) {
              vec2 hUv = hNdc.xy * 0.5 + 0.5;
              float fragDepth = hNdc.z * 0.5 + 0.5;
              float storedDepth = texture2D(uHistDepthTex, hUv).r;
              float occ = smoothstep(0.008, 0.001, fragDepth - storedDepth);
              float facing = clamp(dot(normalize(vChronoWorldNormal), -uHistForward), 0.0, 1.0);
              vec3 plateRgb = texture2D(uHistPhotoTex, hUv).rgb;
              float projMask = occ * smoothstep(0.05, 0.35, facing) * uPhotoBlend;
              diffuseColor.rgb = mix(diffuseColor.rgb, plateRgb, projMask * 0.82);
            }
          }
        }

        // Instant Archival B&W <-> Realistic Color crossfade
        float archLuma = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
        diffuseColor.rgb = mix(vec3(archLuma), diffuseColor.rgb, uColorizeMix);

        // World-space upward-normal snow accumulation
        float snowUp = smoothstep(0.55, 0.90, vChronoWorldNormal.y) * uSnowCover;
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.86, 0.90, 0.95), snowUp * 0.92);

        // Dual T1-T4 Geometry Provenance Lens & C1-C4 Color Provenance Lens
        if (uProvenanceLens > 0.01) {
          diffuseColor.rgb = mix(diffuseColor.rgb, vChronoTier, uProvenanceLens * 0.82);
        }
        if (uColorProvLens > 0.01) {
          diffuseColor.rgb = mix(diffuseColor.rgb, colorTierRgb(vChronoMeta.g), uColorProvLens * 0.82);
        }

        // Selection highlight rim
        if (uIsSelected > 0.5) {
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.22, 0.74, 0.97), 0.42);
        }
        `,
      )
      .replace(
        "#include <roughnessmap_fragment>",
        /* glsl */ `
        #include <roughnessmap_fragment>
        roughnessFactor = mix(roughnessFactor, 0.14, uRainWetness * smoothstep(0.4, 0.9, vChronoWorldNormal.y));
        roughnessFactor = mix(roughnessFactor, 0.92, uSnowCover * smoothstep(0.55, 0.9, vChronoWorldNormal.y));
        `,
      )
      .replace(
        "#include <emissivemap_fragment>",
        /* glsl */ `
        #include <emissivemap_fragment>
        totalEmissiveRadiance += chronoEmissiveAdd;
        `,
      );
  };

  return mat;
}

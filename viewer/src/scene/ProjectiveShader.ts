import * as THREE from "three";

/**
 * Port of src/chrononyc/shader_library.py:
 * Exact off-axis OpenGL/WebGL2 perspective projection matrix supporting cropped
 * historical prints with shifted principal point [cxPx, cyPx] (top-left origin).
 */
export function buildOffAxisWebGLProjectionMatrix(
  widthPx: number,
  heightPx: number,
  fPx: number,
  cxPx: number,
  cyPx: number,
  nearM = 1.0,
  farM = 450.0,
): THREE.Matrix4 {
  const p00 = (2.0 * fPx) / widthPx;
  const p11 = (2.0 * fPx) / heightPx;
  const p02 = (widthPx - 2.0 * cxPx) / widthPx;
  const p12 = (2.0 * cyPx - heightPx) / heightPx;
  const p22 = -(farM + nearM) / (farM - nearM);
  const p23 = -(2.0 * farM * nearM) / (farM - nearM);

  const m = new THREE.Matrix4();
  // THREE.Matrix4.set accepts row-major arguments and stores column-major internally
  m.set(
    p00, 0, p02, 0,
    0, p11, p12, 0,
    0, 0, p22, p23,
    0, 0, -1, 0,
  );
  return m;
}

/**
 * Generate a clean, legally unencumbered synthetic historical calibration plate
 * (architectural grid + archival vignette + era label) so the two-pass depth-occluded
 * projective shader can be verified immediately without loading Amber/Red rasters.
 */
export function createArchivalPlateTexture(
  title: string,
  subtitle: string,
  accentHex: string,
): THREE.CanvasTexture {
  const canvas = document.createElement("canvas");
  canvas.width = 768;
  canvas.height = 512;
  const ctx = canvas.getContext("2d")!;

  const grad = ctx.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, "#3b352c");
  grad.addColorStop(0.55, "#5a5042");
  grad.addColorStop(1, "#2a251e");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 768, 512);

  // Perspective calibration grid
  ctx.strokeStyle = "rgba(255, 240, 210, 0.28)";
  ctx.lineWidth = 1.5;
  for (let x = 0; x <= 768; x += 64) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 512);
    ctx.stroke();
  }
  for (let y = 0; y <= 512; y += 64) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(768, y);
    ctx.stroke();
  }

  // Stylized masonry frame lines
  ctx.strokeStyle = accentHex;
  ctx.lineWidth = 6;
  ctx.strokeRect(18, 18, 732, 476);

  // Optical crosshairs
  ctx.strokeStyle = "rgba(56, 189, 248, 0.85)";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(364, 256);
  ctx.lineTo(404, 256);
  ctx.moveTo(384, 236);
  ctx.lineTo(384, 276);
  ctx.stroke();

  // Caption stamp
  ctx.fillStyle = "rgba(9, 13, 22, 0.72)";
  ctx.fillRect(42, 396, 684, 78);
  ctx.fillStyle = "#f8fafc";
  ctx.font = "bold 24px ui-monospace, SFMono-Regular, monospace";
  ctx.fillText(title, 62, 430);
  ctx.fillStyle = "#cbd5e1";
  ctx.font = "16px ui-monospace, SFMono-Regular, monospace";
  ctx.fillText(subtitle, 62, 458);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

export interface ProjectiveUniforms {
  [uniform: string]: THREE.IUniform<unknown>;
  uHistView: THREE.IUniform<THREE.Matrix4>;
  uHistProj: THREE.IUniform<THREE.Matrix4>;
  uHistForward: THREE.IUniform<THREE.Vector3>;
  uHistPhotoTex: THREE.IUniform<THREE.Texture>;
  uHistDepthTex: THREE.IUniform<THREE.Texture>;
  uBaseColor: THREE.IUniform<THREE.Color>;
  uPhotoBlend: THREE.IUniform<number>;
  uProvenanceLens: THREE.IUniform<number>;
  uSelected: THREE.IUniform<number>;
  uHasVertexColor: THREE.IUniform<number>;
}

const VERT_GLSL3 = `
out vec3 vWorldPos;
out vec3 vWorldNormal;
out vec3 vEpistemicColor;

#ifdef USE_COLOR
  // Three.js declares 'attribute vec3 color' automatically when vertexColors: true
#endif

void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorldPos = wp.xyz;
  vWorldNormal = normalize(mat3(modelMatrix) * normal);
  #ifdef USE_COLOR
    vEpistemicColor = color;
  #else
    vEpistemicColor = vec3(0.231, 0.510, 0.965);
  #endif
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

// Mirrors src/chrononyc/shader_library.py GLSL_PASS2_PROJECTIVE_OCCLUSION_FRAGMENT
const FRAG_GLSL3 = `
precision highp float;

uniform mat4 uHistView;
uniform mat4 uHistProj;
uniform vec3 uHistForward;
uniform sampler2D uHistPhotoTex;
uniform sampler2D uHistDepthTex;
uniform vec3 uBaseColor;
uniform float uPhotoBlend;
uniform float uProvenanceLens;
uniform float uSelected;

in vec3 vWorldPos;
in vec3 vWorldNormal;
in vec3 vEpistemicColor;
out vec4 fragColor;

void main() {
  vec3 N = normalize(vWorldNormal);
  vec3 sunDir = normalize(vec3(-0.45, 0.82, 0.42));
  vec3 fillDir = normalize(vec3(0.6, 0.25, -0.5));
  float ndl = max(dot(N, sunDir), 0.0);
  float fill = max(dot(N, fillDir), 0.0) * 0.22;
  vec3 col = uBaseColor * (0.36 + 0.62 * ndl + fill);

  // Two-pass shadow-map depth-occluded historical photo projection
  vec4 hClip = uHistProj * uHistView * vec4(vWorldPos, 1.0);
  if (uPhotoBlend > 0.001 && hClip.w > 0.05) {
    vec3 ndc = hClip.xyz / hClip.w;
    vec2 uv = 0.5 * ndc.xy + 0.5;
    float zFrag = 0.5 * ndc.z + 0.5;
    if (all(greaterThanEqual(uv, vec2(0.0))) && all(lessThanEqual(uv, vec2(1.0))) && zFrag >= 0.0 && zFrag <= 1.0) {
      float facing = dot(N, -uHistForward);
      float zHist = texture(uHistDepthTex, uv).r;
      float slopeBias = max(0.006 * (1.0 - max(facing, 0.0)), 0.0015);
      if (facing > 0.12 && zFrag <= zHist + slopeBias) {
        vec3 projCol = texture(uHistPhotoTex, uv).rgb;
        col = mix(col, projCol, uPhotoBlend);
      }
    }
  }

  // London Charter Epistemic Tier (1..4) overlay via vertex COLOR_0
  vec3 provCol = vEpistemicColor * (0.55 + 0.45 * ndl);
  vec3 outCol = mix(col, provCol, uProvenanceLens);

  if (uSelected > 0.5) {
    outCol = mix(outCol, vec3(0.22, 0.74, 0.97), 0.45);
  }
  fragColor = vec4(outCol, 1.0);
}
`;

export function createProjectiveBuildingMaterial(
  baseColorHex: string,
  sharedUniforms: Pick<
    ProjectiveUniforms,
    "uHistView" | "uHistProj" | "uHistForward" | "uHistPhotoTex" | "uHistDepthTex" | "uPhotoBlend" | "uProvenanceLens"
  >,
  hasVertexColor: boolean,
): THREE.ShaderMaterial {
  const mat = new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3,
    vertexColors: hasVertexColor,
    side: THREE.DoubleSide,
    uniforms: {
      uHistView: sharedUniforms.uHistView,
      uHistProj: sharedUniforms.uHistProj,
      uHistForward: sharedUniforms.uHistForward,
      uHistPhotoTex: sharedUniforms.uHistPhotoTex,
      uHistDepthTex: sharedUniforms.uHistDepthTex,
      uPhotoBlend: sharedUniforms.uPhotoBlend,
      uProvenanceLens: sharedUniforms.uProvenanceLens,
      uBaseColor: { value: new THREE.Color(baseColorHex) },
      uSelected: { value: 0.0 },
      uHasVertexColor: { value: hasVertexColor ? 1.0 : 0.0 },
    },
    vertexShader: VERT_GLSL3,
    fragmentShader: FRAG_GLSL3,
  });
  return mat;
}

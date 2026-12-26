/**
 * Branchless Tangent-Space 4x4 Unit-Cube Parallax Interior Mapping Shader Chunk
 * + Single-Pass Exposed Party-Wall Scar Procedural Helper (Sprint 8 / WS14 / ADR-016 / RT-09).
 *
 * Costs ~20 ALU ops + 1 texture sample (uInteriorAtlasTex), zero extra interior polygons,
 * and zero overlapping party-wall decal quads.
 */
export const INTERIOR_AND_PARTY_WALL_GLSL = /* glsl */ `
vec3 sampleChronoInterior(
  sampler2D atlasTex,
  vec2 wallUvMeters,
  vec3 viewDirLocal,
  vec3 wallNormal,
  float cellSeed,
  float nightFactor,
  float vacancyRate,
  float isRuin
) {
  // Tile window grid roughly 1 bay every ~2.4m horizontally x ~3.0m floor height (metric UVs = 0.25/m)
  vec2 gridUv = wallUvMeters * vec2(0.42, 0.34);
  vec2 cellId = floor(gridUv);
  vec2 cellUv = fract(gridUv);

  // Subtle recessed sash border frame (reveals dark mullion + sill/lintel silhouette)
  float inWinX = smoothstep(0.16, 0.21, cellUv.x) * (1.0 - smoothstep(0.79, 0.84, cellUv.x));
  float inWinY = smoothstep(0.18, 0.23, cellUv.y) * (1.0 - smoothstep(0.82, 0.87, cellUv.y));
  float winMask = inWinX * inWinY;
  if (winMask <= 0.01) {
    return vec3(-1.0); // Sentinel: masonry wall pixel
  }

  // Remap window pixel to [0..1] inside unit-cube room opening
  vec2 roomUv = (cellUv - vec2(0.18, 0.20)) / vec2(0.64, 0.65);
  // Build approximate wall tangent basis from Y-up normal
  vec3 upAxis = abs(wallNormal.y) > 0.9 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
  vec3 tang = normalize(cross(upAxis, wallNormal));
  vec3 bitang = normalize(cross(wallNormal, tang));

  vec3 rd = vec3(
    dot(viewDirLocal, tang),
    dot(viewDirLocal, bitang),
    max(0.08, abs(dot(viewDirLocal, wallNormal)))
  );

  // Branchless unit-cube slab intersection (~0.5 depth ratio)
  vec3 ro = vec3(roomUv, 0.0);
  vec3 invR = 1.0 / (rd + vec3(1e-4));
  vec3 tMax = (step(vec3(0.0), rd) - ro) * invR;
  float tHit = min(min(tMax.x, tMax.y), tMax.z);
  vec3 hitPos = ro + rd * clamp(tHit, 0.0, 2.0);
  vec2 hitUv = clamp(hitPos.xy, 0.02, 0.98);

  // Select atlas room tile (row 3 reserved for gutted dark ruin cavities)
  float h = fract(sin(dot(cellId + vec2(cellSeed, cellSeed * 1.37), vec2(12.9898, 78.233))) * 43758.5453);
  float col = floor(h * 4.0);
  float row = isRuin > 0.5 ? 3.0 : floor(fract(h * 7.13) * 3.0);
  vec2 atlasUv = (vec2(col, 3.0 - row) + hitUv) * 0.25;
  vec3 roomRgb = texture2D(atlasTex, atlasUv).rgb;

  // Center sash crossbar mullion (double-hung window feel)
  float mullion = smoothstep(0.03, 0.008, abs(roomUv.y - 0.50));
  roomRgb = mix(roomRgb, vec3(0.08, 0.08, 0.09), mullion * 0.85);

  // Census/vacancy-weighted night illumination (0.0 on ruins or empty rooms)
  float litRand = fract(h * 19.7);
  float occ = (1.0 - clamp(vacancyRate, 0.0, 1.0)) * (1.0 - isRuin);
  float roomLit = step(1.0 - occ * 0.72, litRand) * nightFactor;
  vec3 litColor = roomRgb * (0.35 + 2.15 * roomLit) + vec3(0.98, 0.78, 0.44) * roomLit * 0.55;
  return mix(vec3(0.09, 0.11, 0.14), litColor, winMask);
}

vec3 computePartyWallScar(vec3 baseWall, vec2 uvMeters, float sootAmount) {
  // Single-pass blind lot-line face: plaster outlines, vertical ghost chimney flue & tarred band
  float floorBand = smoothstep(0.06, 0.01, abs(fract(uvMeters.y * 0.75) - 0.04));
  float ghostFlue = smoothstep(0.18, 0.02, abs(fract(uvMeters.x * 0.14 + 0.35) - 0.5));
  float tarPatch = smoothstep(0.45, 0.85, fract(sin(floor(uvMeters.x * 0.25) * 41.3 + floor(uvMeters.y * 0.2) * 19.7) * 91.7));
  vec3 plaster = vec3(0.47, 0.42, 0.38);
  vec3 flueDark = vec3(0.14, 0.12, 0.11);
  vec3 col = mix(baseWall, plaster, 0.55);
  col = mix(col, vec3(0.28, 0.25, 0.23), floorBand * 0.55);
  col = mix(col, flueDark, ghostFlue * (0.48 + 0.28 * sootAmount));
  col = mix(col, vec3(0.16, 0.15, 0.16), tarPatch * 0.22);
  return col;
}
`;

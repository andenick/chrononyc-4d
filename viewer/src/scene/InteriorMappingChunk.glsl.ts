/**
 * ChronoNYC 4D Reconstruction Policy v2.0 — Typology-Aware Per-Face Fenestration
 * Shader Chunk (7 Distinct NYC Window Styles + Single-Pass Party-Wall Scar).
 *
 * Strictly dispatched by COLOR_1.a (`faceWinStyle = floor(aChronoMeta.a * 10.0 + 0.5)`):
 *   0 = NONE (monuments, arches, fountains, colonnades, reservoirs, ruins, roofs, cornices, plinths, party walls!)
 *   1 = Classic NYC Tenement / Pre-War Apartment (double-hung masonry punch, stone lintel/sill)
 *   2 = Brownstone Rowhouse (taller parlor bays, carved stone surrounds, wide masonry piers)
 *   3 = Postwar Brick Cooperative (35 Eastern Pkwy — wide horizontal aluminum ribbon windows)
 *   4 = Modern Glass Curtain Wall (1 Grand Army Plaza — floor-to-ceiling reflective glazing)
 *   5 = Suburban Raised Ranch (Charlotte Gardens — sparse residential picture/double-hung + white trim)
 *   6 = Civic / Collegiate Gothic / Library Wing Slots (tall vertical mullioned bronze/stone bays)
 *   7 = Cast-Iron Ground-Floor Storefront (tall retail display glazing + warm shop glow + transom)
 *
 * Zero extra fragment samplers — uses the single shared uInteriorAtlasTex!
 */
export const INTERIOR_AND_PARTY_WALL_GLSL = /* glsl */ `
vec3 sampleChronoFenestration(
  sampler2D atlasTex,
  vec2 wallUvMeters,
  vec3 viewDirLocal,
  vec3 wallNormal,
  float cellSeed,
  float nightFactor,
  float vacancyRate,
  float winStyle,
  float floorH,
  float bayW
) {
  int style = int(floor(winStyle + 0.5));
  if (style <= 0) {
    return vec3(-1.0); // STRICT ZERO-WINDOW SENTINEL
  }

  // Compute physical bay grid in true meters
  float safeBay = max(1.6, bayW);
  float safeFloor = max(2.6, floorH);
  float uScale = 1.0 / safeBay;
  float vScale = 1.0 / safeFloor;

  float xMin = 0.22; float xMax = 0.78;
  float yMin = 0.19; float yMax = 0.80;
  float frameThick = 0.04;
  float mullionMode = 1.0; // 1 = double-hung crossbar, 2 = ribbon/vertical, 3 = curtain, 4 = storefront
  vec3 trimColor = vec3(0.76, 0.73, 0.67);
  float reflectBoost = 0.0;

  if (style == 2) {
    // Brownstone: narrower, taller classical bays with carved stone surrounds
    uScale = 1.0 / max(2.2, safeBay);
    xMin = 0.26; xMax = 0.74;
    yMin = 0.14; yMax = 0.84;
    trimColor = vec3(0.56, 0.45, 0.39);
  } else if (style == 3) {
    // Postwar brick co-op (35 Eastern Pkwy): wide horizontal ribbon windows
    uScale = 1.0 / max(3.0, safeBay);
    xMin = 0.10; xMax = 0.90;
    yMin = 0.28; yMax = 0.76;
    trimColor = vec3(0.72, 0.75, 0.78);
    mullionMode = 2.0;
    reflectBoost = 0.18;
  } else if (style == 4) {
    // Modern glass curtain wall (1 Grand Army Plaza): expansive sky-tinted reflective glazing
    uScale = 1.0 / max(2.8, safeBay);
    xMin = 0.05; xMax = 0.95;
    yMin = 0.06; yMax = 0.94;
    trimColor = vec3(0.84, 0.87, 0.90);
    mullionMode = 3.0;
    reflectBoost = 0.65;
  } else if (style == 5) {
    // Suburban raised ranch (Charlotte Gardens): sparse wider-spaced windows w/ crisp white trim
    uScale = 1.0 / max(3.1, safeBay);
    xMin = 0.30; xMax = 0.70;
    yMin = 0.26; yMax = 0.74;
    trimColor = vec3(0.92, 0.92, 0.90);
    frameThick = 0.06;
  } else if (style == 6) {
    // Civic / Collegiate Gothic / Central Library wing slots: tall multi-mullion bays
    uScale = 1.0 / max(2.6, safeBay);
    xMin = 0.18; xMax = 0.82;
    yMin = 0.10; yMax = 0.88;
    trimColor = vec3(0.24, 0.22, 0.20);
    mullionMode = 2.0;
    reflectBoost = 0.24;
  } else if (style == 7) {
    // Ground-floor cast-iron storefront: tall plate-glass bays + transom bar
    uScale = 1.0 / 3.8;
    vScale = 1.0 / 3.6;
    xMin = 0.10; xMax = 0.90;
    yMin = 0.08; yMax = 0.88;
    trimColor = vec3(0.14, 0.16, 0.18);
    mullionMode = 4.0;
    reflectBoost = 0.28;
  }

  vec2 gridUv = wallUvMeters * vec2(uScale, vScale);
  vec2 cellId = floor(gridUv);
  vec2 cellUv = fract(gridUv);

  // Subtle recessed sash / trim surround frame
  float outerX = step(xMin - frameThick, cellUv.x) * step(cellUv.x, xMax + frameThick);
  float outerY = step(yMin - frameThick, cellUv.y) * step(cellUv.y, yMax + frameThick);
  float outerMask = outerX * outerY;

  float inX = smoothstep(xMin - 0.015, xMin + 0.015, cellUv.x) * (1.0 - smoothstep(xMax - 0.015, xMax + 0.015, cellUv.x));
  float inY = smoothstep(yMin - 0.015, yMin + 0.015, cellUv.y) * (1.0 - smoothstep(yMax - 0.015, yMax + 0.015, cellUv.y));
  float winMask = inX * inY;

  if (outerMask < 0.01 && winMask < 0.01) {
    return vec3(-1.0); // Opaque wall masonry pixel
  }
  if (winMask < 0.02) {
    // Stone lintel / sill / crisp white ranch trim border
    float isLintel = step(yMax, cellUv.y);
    float isSill = step(cellUv.y, yMin);
    return trimColor * (isLintel > 0.5 ? 0.92 : isSill > 0.5 ? 1.04 : 0.85);
  }

  // Interior cube parallax coordinates inside window opening
  vec2 roomUv = clamp((cellUv - vec2(xMin, yMin)) / max(vec2(0.05), vec2(xMax - xMin, yMax - yMin)), 0.0, 1.0);
  vec3 upAxis = abs(wallNormal.y) > 0.9 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
  vec3 tang = normalize(cross(upAxis, wallNormal));
  vec3 bitang = normalize(cross(wallNormal, tang));
  vec3 rd = vec3(
    dot(viewDirLocal, tang),
    dot(viewDirLocal, bitang),
    max(0.08, abs(dot(viewDirLocal, wallNormal)))
  );
  vec3 ro = vec3(roomUv, 0.0);
  vec3 invR = 1.0 / (rd + vec3(1e-4));
  vec3 tMax = (step(vec3(0.0), rd) - ro) * invR;
  float tHit = min(min(tMax.x, tMax.y), tMax.z);
  vec2 hitUv = clamp((ro + rd * clamp(tHit, 0.0, 2.0)).xy, 0.02, 0.98);

  float h = fract(sin(dot(cellId + vec2(cellSeed, cellSeed * 1.37), vec2(12.9898, 78.233))) * 43758.5453);
  float col = floor(h * 4.0);
  float row = floor(fract(h * 7.13) * 3.0);
  vec2 atlasUv = (vec2(col, 3.0 - row) + hitUv) * 0.25;
  vec3 roomRgb = texture2D(atlasTex, atlasUv).rgb;

  // Typology-specific mullions & glazing tint
  float mullion = 0.0;
  if (mullionMode < 1.5) {
    mullion = smoothstep(0.035, 0.01, abs(roomUv.y - 0.50));
  } else if (mullionMode < 2.5) {
    mullion = max(
      smoothstep(0.03, 0.008, abs(roomUv.x - 0.33)),
      max(smoothstep(0.03, 0.008, abs(roomUv.x - 0.67)), smoothstep(0.028, 0.008, abs(roomUv.y - 0.66)))
    );
  } else if (mullionMode < 3.5) {
    mullion = max(smoothstep(0.02, 0.005, abs(roomUv.x - 0.50)), smoothstep(0.02, 0.005, abs(roomUv.y - 0.50)));
  } else {
    // Storefront transom bar + center door mullion
    mullion = max(smoothstep(0.032, 0.008, abs(roomUv.y - 0.72)), smoothstep(0.022, 0.006, abs(roomUv.x - 0.50)));
  }

  // Fresnel sky reflection on glass curtain wall / ribbon / storefront windows
  float ndv = clamp(abs(dot(normalize(wallNormal), normalize(viewDirLocal))), 0.0, 1.0);
  float fresnel = pow(1.0 - ndv, 3.0);
  vec3 skyRefl = mix(vec3(0.46, 0.62, 0.78), vec3(0.14, 0.20, 0.32), nightFactor);
  vec3 glassRgb = mix(roomRgb * 0.52, skyRefl, clamp(reflectBoost * (0.45 + 0.55 * fresnel), 0.0, 0.78));

  // Census/vacancy-weighted night illumination (storefronts warmer & brighter)
  float litRand = fract(h * 19.7);
  float occ = (1.0 - clamp(vacancyRate, 0.0, 1.0));
  float thresh = style == 7 ? 0.30 : (1.0 - occ * 0.68);
  float roomLit = step(thresh, litRand) * nightFactor;
  vec3 warmGlow = style == 7 ? vec3(1.0, 0.84, 0.52) : vec3(0.98, 0.78, 0.44);
  vec3 litColor = glassRgb * (0.72 + 1.45 * roomLit) + warmGlow * roomLit * (style == 7 ? 0.85 : 0.48);

  return mix(litColor, trimColor * 0.32, mullion * 0.88);
}

vec3 computePartyWallScar(vec3 baseWall, vec2 uvMeters, float sootAmount) {
  float floorBand = smoothstep(0.06, 0.01, abs(fract(uvMeters.y * 0.31) - 0.04));
  float ghostFlue = smoothstep(0.18, 0.02, abs(fract(uvMeters.x * 0.06 + 0.35) - 0.5));
  float tarPatch = smoothstep(0.45, 0.85, fract(sin(floor(uvMeters.x * 0.12) * 41.3 + floor(uvMeters.y * 0.1) * 19.7) * 91.7));
  vec3 plaster = vec3(0.47, 0.42, 0.38);
  vec3 flueDark = vec3(0.14, 0.12, 0.11);
  vec3 col = mix(baseWall, plaster, 0.55);
  col = mix(col, vec3(0.28, 0.25, 0.23), floorBand * 0.55);
  col = mix(col, flueDark, ghostFlue * (0.48 + 0.28 * sootAmount));
  col = mix(col, vec3(0.16, 0.15, 0.16), tarPatch * 0.22);
  return col;
}
`;

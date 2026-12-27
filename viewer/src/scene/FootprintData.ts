import type { PilotManifest } from "../types";

export function validFootprints(
  data: unknown, pilot: Pick<PilotManifest,"pilot_slug"|"mesh_count">
): data is GeoJSON.FeatureCollection {
  const prefix = pilot.pilot_slug === "charlotte_st" ? "bldg_bx_" :
    pilot.pilot_slug === "eastern_pkwy" ? "bldg_bk_" : "";
  if (!prefix || !data || typeof data !== "object" || !("type" in data) ||
      data.type !== "FeatureCollection" || !("features" in data) ||
      !Array.isArray(data.features) || !data.features.length ||
      data.features.length !== pilot.mesh_count) return false;
  const seen = new Set<string>();
  const iso = /^\d{4}-\d{2}-\d{2}$/;
  const ring = (r: unknown) => Array.isArray(r) && r.length >= 4 &&
    r.every(p => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1])
      && Math.abs(p[0])<=180 && Math.abs(p[1])<=90) &&
    r[0][0] === r[r.length-1][0] && r[0][1] === r[r.length-1][1];
  const polygon = (p: unknown) => Array.isArray(p) && p.length>0 && p.every(ring);
  return data.features.every(f => {
    const p = f?.properties, uid = p?.building_uid;
    if (f?.type !== "Feature" || typeof uid !== "string" || !uid.startsWith(prefix) ||
        seen.has(uid) || !iso.test(p.valid_from_iso) || !iso.test(p.valid_to_iso) ||
        p.valid_from_iso > p.valid_to_iso) return false;
    seen.add(uid);
    const g = f.geometry, coords = g?.coordinates;
    return g?.type === "Polygon" ? polygon(coords) :
      g?.type === "MultiPolygon" && Array.isArray(coords) && coords.length>0 && coords.every(polygon);
  });
}

type Hit={properties?:{[name:string]:unknown}};

export function pickFootprint(direct:Hit[], nearby:()=>Hit[]):string|null {
  // Only widen to the painted border if the exact hit test missed.
  const hits=direct.length?direct:nearby();
  const ids=new Set(hits.map(f=>f.properties?.building_uid));
  const [uid]=ids;
  return ids.size===1 && typeof uid==="string" ? uid : null;
}

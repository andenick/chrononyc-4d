import { garageYears } from "./Garages";
import { contested } from "./TimelineHolds";

export type DatedShape={id:string;kind:string;bin?:string;built?:number;end?:number;start?:string;stop?:string};

export function eligible(r:DatedShape, date:string) {
  if (contested(r.id,Number(date.slice(0,4))))return false;
  if (r.kind==="context")return date==="2026-12-26";
  if (garageYears.get(r.id)===null || r.bin==="2127567")return date==="2026-12-26";
  // LP-1945 pp. 4–5. Suppress the whole modern footprint through the
  // extension year. Its original rear boundary is not known here.
  if (r.bin==="1017788" && r.kind==="building" && date<"1956-01-01")return false;
  if (r.start && r.stop) return date >= r.start && date <= r.stop;
  const year=Number(date.slice(0,4));
  if(date==="2026-12-26") return r.kind==="building" || r.kind==="monument";
  // Three entries at the lower bound have no verified opening year.
  if(r.built===1800)return false;
  return !!r.built && r.built<year && (r.kind==="building" || (!!r.end && r.end>year));
}

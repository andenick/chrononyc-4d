import { withheld } from "./EvidenceHolds";
import { reviewEligible } from "./LinkedPlan";
import type { Area } from "./HistoricalReview";
import { garageYears } from "./Garages";
import { contested } from "./TimelineHolds";

type Row=Area["records"][number];

export function limit(r:Row,date:string,allow:boolean){
  if(contested(r.id,+date.slice(0,4)))return "Disputed interval";
  if(!allow && withheld.has(r.id))return "Disputed geometry or date";
  if(reviewEligible(r,date))return "";
  if(r.built===1800)return "Unverified 1800 date";
  if(r.kind==="historic"&&(!r.built||!r.end))return "Incomplete date range";
  if(r.kind==="historic"&&r.built&&r.end&&r.built+1>=r.end)
    return r.built>r.end?"Reversed dates":"No full year between dates";
  if(r.kind==="monument"||r.kind==="context"||garageYears.get(r.id)===null||
    (r.kind==="building"&&(!r.built||r.built===2026)))return "Inventory snapshot only";
  return "Outside date range";
}

export function totals(area:Area,date:string,allow:boolean,missing:number){
  const counts=new Map<string,number>();
  for(const r of area.records){
    const reason=limit(r,date,allow)||"Date eligible";
    counts.set(reason,(counts.get(reason)??0)+1);
  }
  const extra=area.inventory!;
  const lists=[
    area.records.length+" in comparison",
    extra.other.length+" under Modern records",
    "  "+extra.other.filter(r=>r.paths.length).length+" with lines · "+extra.other.filter(r=>!r.paths.length).length+" text only",
    ...(extra.held?[extra.held+" pending terms review"]:[]),
    ...(area.slug==="eastern_pkwy"?["1 in separate case"]:[])
  ];
  return [extra.total+" records · "+lists.join(" · "),date+" filter",
    ...[...counts].sort().map(([name,n])=>name+" · "+n),
    ...(missing?[missing+" eligible but missing a model"]:[]),
    "Counts include records outside the view. A gap cannot establish vacancy."
  ].join("\n");
}

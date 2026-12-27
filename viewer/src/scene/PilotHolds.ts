import { contested, transitions } from "./TimelineHolds";
import { withheld } from "./EvidenceHolds";
import { garageYears } from "./Garages";
export { withheld };

// The detailed pilot has only one composite Arch. Earlier phases are
// schematic studies in the comparison viewer. Undated garage outlines
// can be inspected there on the explicit inventory snapshot.
const firstYear = new Map([
  ["bldg_bk_gap_arch_1892",1902],
  ["bldg_bx_b2966_2010282",1986],
]);

export function pilotHold(uid:string, year:number) {
  return withheld.has(uid) || contested(uid,year) || garageYears.get(uid)===null ||
    year < (firstYear.get(uid)??0);
}

export function pilotHolds(year:number) {
  const keys=new Set([...withheld,...Object.keys(transitions),...garageYears.keys(),...firstYear.keys()]);
  return [...keys].filter(uid=>pilotHold(uid,year));
}

// R1X • linked municipal records. Keep the lot label searchable and
// avoid transferring an address or date to a different footprint version.
import { garageYears } from "./Garages";

const points:Record<string,string>={
  "3388742":"34 Butler Place",
  "3388743":"26 Butler Place",
  "4538649":"31-34 37 Street",
  "4538650":"31-36 37 Street",
  "4538648":"31-38 37 Street",
  "1091051":"16 East 16 Street",
};

type Key={id:string;name:string;bin?:string;kind:string};
const address=(r:Key)=>["building","pilot"].includes(r.kind)?points[r.bin??""]:undefined;
export function label(r:Key){
  if(garageYears.has(r.id))return "Garage · "+r.name;
  if(r.bin==="1090084"&&r.kind==="building")return "Newsstand · Union Square";
  return address(r)??r.name;
}

export function identityNote(r:Key){
  if(garageYears.has(r.id)){
    const year=garageYears.get(r.id);
    return "NYC OTI 5110 · Garage. "+(year?"Footprint year "+year+".":"Construction year unknown. Snapshot only.")+
      " The lot address does not establish use or occupancy.";
  }
  if(address(r))return "NYC Address Points · Lot label "+r.name+". Separate entrances and earlier addresses unverified.";
  if(r.bin==="1090084"&&r.kind==="building")return "Parks M089-BLG0084 · Lot label "+r.name+". Historical location unknown.";
  if(r.bin==="3347227")return "Dossier height 24.4 m. Tile and mesh differ. Check the rendered span in 3D.";
  if(r.id==="bldg_bk_mt_prospect_reservoir_1856")return "Dossier height 37.5 m conflicts with the tile. Historical datum unresolved.";
  if(r.bin==="1085790"&&r.kind==="building")return "Address points include 138 and 140 E 14 St and 133 E 13 St. Do not join the former shape by BIN alone.";
  if(r.bin==="2010278")return "OTI and recent DOB jobs give lot 17. Dossier says lot 1. Historical boundary and roof unverified.";
  if(r.bin==="2088309")return "Eight stories in DOB records. The ranch category is unreliable.";
  return "";
}

import { garageYears } from "./Garages";
// Modern context stays separate from the dated observation and picking layers.
export type Plan={family:string;title:string;basis:string;width:number;span:number;north:number;
  center:[number,number];wgs84:[number,number];accepted:false};
type Item={id:string;name:string;group:string;note:string;source:string;paths:[number,number][][]};
export type Inventory={total:number;other:Item[];held:number;featured:string;plans:Plan[];accepted:false};

const evidence:Record<string,string>={
  bldg_bx_b2978_2010525:"1679 Southern Boulevard · AddressPoint 2019061 lies inside. City files give 1913 and an alteration in 2004. Occupancy unverified.",
  bldg_bk_b1060_3024467:"Montauk Club · LPC dates the building to 1889–91. The Plaza Street addresses help explain why a filter on the 8th Avenue label missed it.",
  "enfh-gkve-M089-0":"Union Square Park · Part one of two polygons with the same Parks identifier. The two parts do not represent separate historic parks.",
  "uiay-nctu-214-0":"31st Avenue · First segment of the 33rd–35th Street approval, April 6 to December 29, 2024. The line is offset from the street axis.",
};
export function validateInventory(data:Inventory){
  const point=(p:number[])=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
  return data.accepted===false && Array.isArray(data.plans)&&data.plans.length>=2&&
    data.plans.every(p=>p.accepted===false&&point(p.center)&&point(p.wgs84)&&Number.isFinite(p.north)&&
      Number.isFinite(p.span)&&p.span>0&&Number.isFinite(p.width)&&p.width>0)&&
    Array.isArray(data.other)&&data.other.some(r=>r.id===data.featured&&r.paths.length)&&
    data.other.every(r=>typeof r.id==="string"&&typeof r.source==="string"&&!r.source.startsWith("i9wp-")&&
      Array.isArray(r.paths)&&r.paths.every(path=>path.length>=2&&path.every(point)));
}

export function mountSurvey(d:Inventory, main:number, align:(plan:Plan)=>void, locate:(item:Item)=>void){
  const el=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T;
  const picker=el<HTMLSelectElement>("extra-list");
  const query=el<HTMLInputElement>("extra-search");
  const kind=el<HTMLSelectElement>("extra-kind");
  const example=d.other.find(i=>i.id===d.featured)!;
  const options=new Map<Plan,HTMLButtonElement>();
  let current=example;
  const count=d.total-main;
  el("extra-count").textContent=count+" of "+d.total+" records are outside the main comparison layer."+
    (count===d.other.length+d.held+1?" One is in the separate case.":"")+
    (d.held?" "+d.held+" entrance records are excluded pending terms review.":"");
  for(const group of new Set(d.other.map(r=>r.group)))kind.add(new Option(group,group));
  function filter(){
    const terms=query.value.trim().toLowerCase().split(/\s+/);
    const rows=d.other.filter(i=>(!kind.value||kind.value===i.group)&&
      terms.every(t=>[i.name,i.id,i.source,garageYears.has(i.id)?"Garage":"",evidence[i.id]].join(" ").toLowerCase().includes(t)));
    picker.replaceChildren(new Option(rows.length+" matches · Select",""));
    for(const row of rows)picker.add(new Option(row.name+" · "+row.id,row.id));
    picker.value=rows.includes(current)?current.id:"";
  }
  function choose(item:Item){
    current=item;
    picker.value=item.id;
    locate(item);
  }
  query.oninput=kind.onchange=filter;
  picker.onchange=()=>{
    const item=d.other.find(i=>i.id===picker.value);
    if(item)choose(item);
  };
  el("example").onclick=()=>{query.value=kind.value="";filter();choose(example)};
  for(const p of d.plans){
    const b=document.createElement("button");
    b.textContent=p.width+" m";
    b.title=p.family+" · "+p.basis;
    b.setAttribute("aria-label",p.title+", "+p.width+" metres");
    b.onclick=()=>align(p);
    el("plan-list").append(b);
    options.set(p,b);
  }
  filter();
  return {
    selected:()=>current,
    mark(plan?:Plan){
      for(const [p,b] of options)b.setAttribute("aria-pressed",String(plan===p));
      el("plan-status").textContent=plan?plan.family+" · "+plan.basis+". True north at center. Dark margins have no coverage.":
        "Compare a fixed ground width across dates. The view uses the selected image alone.";
    },
    show(active:boolean){
      el("extra").hidden=!active;
      if(!active)return;
      el("extra-note").textContent=[current.name,current.group+" · "+current.source,current.id,
        garageYears.has(current.id)?"OTI 5110 · Garage.":"",evidence[current.id],current.note,!current.paths.length?"No line shown.":""].filter(Boolean).join("\n");
    }
  };
}

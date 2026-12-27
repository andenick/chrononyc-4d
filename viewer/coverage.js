// Browser only. Counts are derived from the shipped register, never from the map.
function wireCoverage(){
 const all=Object.values(register).flat();
 const states={
   empty:q=>!q.notes.length,
   report:q=>q.notes.some(n=>!n.trace?.length),
   locator:q=>q.notes.some(n=>n.trace?.length)
 };
 for(const kind of Object.keys(scopes||{}))states[kind]=q=>q.notes.some(n=>n.scope===kind);
 const short=["BK","BX","MN","QN"];
 function node(parent,tag,text){
   const el=document.createElement(tag);
   if(text!==undefined)el.textContent=text;
   parent.append(el);
   return el;
 }
 function refresh(){
   const type=$("availability").value, field=$("axis").value;
   const mode=states[type], items=all.filter(mode);
   const table=$("coverage-grid");
   table.replaceChildren();
   const caption=node(table,"caption",items.length+" of "+all.length+" open questions · "+$("availability").selectedOptions[0].textContent);
   caption.setAttribute("aria-live","polite");
   const header=node(node(table,"thead"),"tr");
   node(header,"th",field==="period"?"Period":"Topic").scope="col";
   tabs.forEach((tab,i)=>{
     const th=node(header,"th",short[i]);
     th.setAttribute("aria-label",tab.textContent);
     th.scope="col";
   });
   const body=node(table,"tbody");
   for(const label of new Set(all.map(q=>q[field]))){
     const tr=node(body,"tr");
     node(tr,"th",label).scope="row";
     for(const [i,place] of places.entries()){
       const group=register[place[0]].filter(q=>q[field]===label);
       const n=group.filter(mode).length;
       const td=node(tr,"td");
       const b=node(td,"button",n+"");
       b.style.setProperty("--portion",100*n/group.length+"%");
       b.dataset.area=place[0];
       b.dataset.group=label;
       b.disabled=!n;
       b.setAttribute("aria-label",tabs[i].textContent+" · "+label+" · "+n+" of "+group.length);
       b.onclick=()=>{
         if(site!==place)choose(i);
         $("ledger").open=true;
         scope(false);
         $("search").value="";
         $("period").value=field==="period"?label:"";
         $("topic").value=field==="question"?label:"";
         $("observation-scope").value=scopes?.[type]?type:"";
         $("filter").value=scopes?.[type]?"all":type;
         renderQuestions();
         $("back-grid").hidden=false;
         $("back-grid").onclick=()=>{
           b.focus({preventScroll:true});
           b.scrollIntoView({block:"center"});
         };
         $("questions").querySelector("summary").focus({preventScroll:true});
         $("ledger").scrollIntoView({block:"start"});
       };
     }
   }
 }
 $("axis").onchange=$("availability").onchange=()=>{
   $("back-grid").hidden=true;
   refresh();
 };
 $("show-grid").onclick=()=>{
   $("coverage").open=true;
   $("availability").focus({preventScroll:true});
   $("coverage").scrollIntoView({block:"start"});
 };
 refresh();
}
if(coverage)wireCoverage();

// Only the reviewed annotations and locators are searchable.
const field=$("query"), scopeFilter=$("scope"), panel=$("finder");
const rows=[];
const normalize=s=>s.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[’']/g,"");
for(const [key,area] of Object.entries(areas)){
 area.notes.forEach((n,i)=>{
   const text=[area.name,n.id,n.category,n.period,n.observation,n.limit,n.reason,
     n.next_check,...n.trace.map(t=>t.locator)].join(" ");
   rows.push({key,i,n,name:area.name,text:normalize(text)});
 });
}
for(const title of new Set(rows.map(r=>r.n.category))) scopeFilter.add(new Option(title,title));
function filterNotes(){
 const terms=normalize(field.value).trim().split(/\s+/);
 const hits=rows.filter(r=>(!scopeFilter.value||scopeFilter.value===r.n.category) &&
   terms.every(term=>r.text.includes(term)));
 label("result-count",hits.length+" of "+rows.length+" observations");
 const list=$("results");
 list.replaceChildren();
 for(const {key,i,n,name} of hits){
   const b=create(list,name+" · "+n.category+"\n"+n.observation,()=>{
     enter(key,i);
     panel.open=false;
     note.focus();
   });
   b.dataset.id=n.id;
 }
 if(!hits.length)label("results","No matches in these notes. Try a shorter phrase or clear the filter.");
 list.scrollTop=0;
}
field.oninput=scopeFilter.onchange=filterNotes;
$("reset-query").onclick=()=>{field.value="";scopeFilter.value="";filterNotes();field.focus()};
filterNotes();

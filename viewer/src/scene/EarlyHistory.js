// A shared reading guide for both private readers. It never creates site notes.
export function through1810(row){
  return /\/E0[123]\//.test(row.id);
}

export function readingGuide(host,context,rows){
  host.replaceChildren();
  host.hidden=!context;
  if(!context)return;
  const add=(parent,tag,text)=>{
    const item=document.createElement(tag);
    item.textContent=text;
    parent.append(item);
    return item;
  };
  const local=rows.filter(q=>q.notes.some(n=>n.scope==="site")).length;
  const empty=rows.filter(q=>!q.notes.length).length;
  const tally=add(host,"p",rows.length+" questions in this period · "+local+" with site evidence · "+empty+" without observations");
  tally.className="early-count";
  const panel=add(host,"details","");
  add(panel,"summary",context.title+" · Regional reading");
  add(panel,"p",context.limit);
  for(const source of context.sources){
    const line=add(panel,"section","");
    add(line,"strong",source.publisher);
    add(line,"p",source.note);
    add(line,"p",source.locator);
    add(line,"code",source.url);
  }
  add(panel,"p","These three readings are separate from the question totals. Source checks are in R1AL_REGIONAL.md.");
}

// Make the same four comparison scenes portable without a server or account.
// Input is the local, restricted review build. Never use this for public output.
import { build } from "vite";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { resolve, sep, dirname } from "node:path";
import { createHash } from "node:crypto";

const [dir, file, mode] = process.argv.slice(2);
const compact=mode==="--compact";
const catalog=compact && process.argv[5];
const archives={};
const extension=catalog && process.argv[6]==="--extension";
const root = resolve(dir);
if (!file || resolve(file).startsWith(resolve("..")+sep) || resolve(file).startsWith(root+sep)) {
  throw Error("Choose private output outside both the checkout and the build");
}
const pack = {}, revisions = {};
if(compact)await mkdir(file);
async function store(path,bytes){
  const full=resolve(file,path);
  if(!full.startsWith(resolve(file)+sep))throw Error("External asset");
  await mkdir(dirname(full),{recursive:true});
  await writeFile(full,bytes,{flag:"wx"});
}
async function embed(path, mime, sha) {
  const full = resolve(root, path);
  if (!full.startsWith(root+sep)) throw Error("External reference");
  const buf = await readFile(full);
  if (sha && createHash("sha256").update(buf).digest("hex")!==sha) throw Error("Changed asset "+path);
  if(compact){
    if(!sha)throw Error("Missing digest "+path);
    if(!extension)await store(path,buf);
    return path;
  }
  return "data:"+mime+";base64,"+buf.toString("base64");
}
const slugs=["charlotte_st","eastern_pkwy","union_square","astoria_33_31"];
const brooklyn=JSON.parse(await readFile(resolve(root,"review/eastern_pkwy/scene.json"),"utf8"));
if (brooklyn.prior_box) slugs.push("separate_3029669");
for (const slug of slugs) {
  const area=JSON.parse(await readFile(resolve(root,"review",slug,"scene.json"),"utf8"));
  if (area.public!==false || area.slug!==slug) throw Error(slug);
  for (const img of Object.values(area.images)) img.path=await embed(img.path,img.path.endsWith(".webp")?"image/webp":"image/png",img.sha256);
  for(const item of area.dates?.cases??[])item.path=await embed(item.path,"image/webp",item.sha256);
  for(const item of area.sections?.plates??[])item.path=await embed(item.path,"image/jpeg",item.sha256);
  for(const study of area.street?.cases??[]){
    for(const item of study.plates)item.path=await embed(item.path,"image/jpeg",item.sha256);
    if(study.variant)study.variant.path=await embed(study.variant.path,"model/gltf-binary",study.variant.sha256);
  }
  if(area.bankPhoto) area.bankPhoto.path=await embed(area.bankPhoto.path,"image/jpeg",area.bankPhoto.sha256);
  for(const item of area.illustrations??[])item.path=await embed(item.path,"image/jpeg",item.sha256);
  for(const r of area.records)if(r.mesh){
    // Older runs did not pin their mesh references. Permit offline replays
    // only, deriving a digest from the local bytes before embedding them.
    if(!r.mesh_sha256&&!compact){
      const path=resolve(root,r.mesh);
      if(!path.startsWith(root+sep))throw Error("External mesh");
      r.mesh_sha256=createHash("sha256").update(await readFile(path)).digest("hex");
    }
    r.mesh=await embed(r.mesh,"model/gltf-binary",r.mesh_sha256);
    for(const study of r.studies??[])study.path=await embed(study.path,"model/gltf-binary",study.sha256);
  }
  if(compact){
    if(catalog && slug!=="separate_3029669"){
      const bytes=await readFile(resolve(catalog,slug+".json"));
      const record=JSON.parse(bytes);
      if(record.area!==slug||record.public!==false||!(record.cards.length===3||(slug==="eastern_pkwy"&&[4,5,6].includes(record.cards.length)))||
         record.rows.length!==120||record.rows.some(q=>q.area!==slug||q.status!=="open"))
        throw Error("Wrong archive "+slug);
      for(const card of record.cards){
        if(!/^review\/archive\/[a-f0-9]{64}\.(jpg|png)$/.test(card.path))throw Error("Invalid plate path");
        const scan=await readFile(resolve(catalog,card.path.split("/").at(-1)));
        if(createHash("sha256").update(scan).digest("hex")!==card.sha256)throw Error("Plate changed");
        await store(card.path,scan);
      }
      if(record.pier){
        const {path,sha256}=record.pier;
        if(slug!=="eastern_pkwy"||!/^[a-f0-9]{64}$/.test(sha256)||path!=="review/archive/"+sha256+".glb")
          throw Error("Invalid pier study");
        const model=await readFile(resolve(catalog,sha256+".glb"));
        if(createHash("sha256").update(model).digest("hex")!==sha256)throw Error("Pier study changed");
        await store(path,model);
      }
      await store("review/archive/"+slug+".json",bytes);
      archives[slug]=createHash("sha256").update(bytes).digest("hex");
    }
    const bytes=JSON.stringify(area);
    revisions[slug]=createHash("sha256").update(bytes).digest("hex");
    const scenePath="review/"+slug+"/scene.json";
    if(extension){
      if(bytes!==await readFile(resolve(root,scenePath),"utf8"))throw Error("Base record changed");
    }else await store(scenePath,bytes);
  }
  pack[slug]=area;
}
const [{output}]=await build({
  configFile:false,
  build:{lib:{entry:"src/scene/HistoricalReview.ts",formats:["iife"],name:"Review"},
    target:"es2022",write:false,minify:true},
});
const css=output.find(x=>x.fileName.endsWith(".css")).source;
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
// Only this opt-in, private single file carries the roof study. The compact
// build keeps its original asset budget. Never load scripts from a URL.
let roof="";
if(mode==="--roof"){
  roof=await readFile(resolve(root,"roof.html"),"utf8");
  if(createHash("sha256").update(roof).digest("hex")!=="be3386d3f414e66704f10bf56ce32d5318b5974e10cd46a70748eaa88812d918")
    throw Error("Recheck the standalone roof viewer before packaging");
}
const figures={};
if(roof){
  for(const [slug,index,type,pin] of [
    ["union_square",5,"jpeg","a827c8f6e0d7ccaf61dd33fe73e0911c6f66abe93c98bbb249c5fcc03b92d8d9"],
    ["astoria_33_31",6,"png","7c95852f1ec3f83f68d8ae5da327365b6e7185154605f5bd9cfe659b0638aff8"]
  ]){
    const bytes=await readFile(process.argv[index]);
    if(createHash("sha256").update(bytes).digest("hex")!==pin)throw Error("Figure mismatch");
    figures[slug]="data:image/"+type+";base64,"+bytes.toString("base64");
  }
}
const payload=JSON.stringify(compact?null:pack).replaceAll("<","\\u003c");
await writeFile(compact?resolve(file,"index.html"):file,`<!doctype html><html lang="en"><meta charset="utf-8">
<link rel="icon" href="data:,"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark"><title>ChronoNYC 4D · Private review</title>
<style>*{box-sizing:border-box}body{margin:0;background:#0e1a25;color:white;font:14px/1.45 system-ui,sans-serif}${css}</style>
<body>Loading the four study areas…<script>${js}</script>
<script>
const areas=${payload};
const revisions=${JSON.stringify(revisions)};
const archives=${JSON.stringify(archives)};
${mode==="--survey"?'document.body.dataset.paired="survey";':mode==="--paired"?'document.body.dataset.paired="true";':mode==="--solar"?'document.body.dataset.paired="solar";':mode==="--trees"?'document.body.dataset.paired="trees";':""}
const requested=(areas?location.hash.slice(1).split("/")[0]:new URL(location.href).searchParams.get("review"))||"union_square";
const area=Object.hasOwn(areas??revisions,requested)?requested:"union_square";
window.addEventListener("hashchange",()=>location.reload());
Review.startReview(area,areas?.[area],!areas,revisions[area],archives[area])${roof?`.then(()=>{
  const plate=${JSON.stringify(figures)}[area];
  if(!plate&&area!=="charlotte_st")return;
  const launch=document.createElement("button");
  launch.id=plate?"plate-study":"roof-study";
  launch.textContent=plate?(area==="union_square"?"See photos published in 1894 →":"Check the 1924 alignment →"):"Compare the roof in 3D →";
  document.getElementById("clock").append(launch);
  launch.style.marginTop="10px";
  if(plate&&matchMedia("(max-width:365px)").matches){
    const card=document.getElementById("clock");
    card.style.cssText="margin:5px 0;padding:7px 10px";
    document.getElementById("clock-evidence").style.lineHeight="1.25";
  }
  launch.onclick=()=>{
    const panel=document.createElement("dialog");
    panel.setAttribute("aria-label",launch.textContent);
    panel.style.cssText="width:100%;height:100%;max-width:none;max-height:none;border:0;margin:0;padding:0;background:#142934";
    const close=document.createElement("button");
    close.textContent="← Return to the map";
    close.style.cssText="height:46px;width:100%;color:white;background:#142934;font:16px system-ui";
    close.onclick=()=>panel.close();
    panel.append(close);
    if(plate){
      const box=document.createElement("div");
      box.tabIndex=0;
      box.style.cssText="overflow:auto;height:calc(100% - 46px)";
      const img=new Image();
      img.src=plate;
      img.alt=document.getElementById("clock-evidence").textContent+(area==="union_square"?
        " Hotel Dam and Hotel Hungaria signs appear behind Washington. The Spingler House sign appears behind Lincoln.":
        " The band crosses 33-02 but misses 33-04. A two-metre move west misses both centers.");
      img.style.cssText="display:block;max-width:100%;max-height:100%;margin:auto;cursor:zoom-in";
      const zoom=document.createElement("button");
      zoom.textContent="Enlarge";
      zoom.style.cssText="height:46px;min-width:88px";
      close.style.width="calc(100% - 88px)";
      zoom.onclick=img.onclick=()=>{
        const fit=zoom.textContent==="Enlarge";
        zoom.textContent=fit?"Fit":"Enlarge";
        img.style.maxWidth=img.style.maxHeight=fit?"none":"100%";
        img.style.cursor=fit?"zoom-out":"zoom-in";
        // Center the relevant evidence on small screens. The full figure
        // stays scrollable in either direction by touch or keyboard.
        if(fit){
          const x=area==="union_square" ? .28 : .366;
          box.scrollLeft=x*img.width-box.clientWidth/2;
          box.scrollTop=.49*img.height-box.clientHeight/2;
          box.focus({preventScroll:true});
        }
      };
      box.append(img);
      panel.append(zoom,box);
    }else{
    const frame=document.createElement("iframe");
    frame.title="Measured surfaces at 1500 Boston Road";
    frame.style.cssText="display:block;border:0;width:100%;height:calc(100% - 46px)";
    frame.srcdoc=${JSON.stringify(roof).replaceAll("<","\\u003c")};
    panel.append(frame);
    }
    panel.onclose=()=>{panel.remove();launch.focus()};
    document.body.append(panel);
    panel.showModal();
  };
})`:""}.catch(e=>{document.body.textContent="Unable to open review. Use a browser with WebGL 2. "+e.message; console.error(e)});
</script></body></html>`);

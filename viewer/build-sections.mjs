// Private evidence study, never emitted to the Vite public tree.
import {build} from "vite";
import {readFile,writeFile} from "node:fs/promises";
import {createHash} from "node:crypto";
import {resolve,sep} from "node:path";

const [dir,out]=process.argv.slice(2);
if(!out || resolve(out).startsWith(resolve("..")+sep)) throw Error("Use private output outside checkout");
const manifest=JSON.parse(await readFile(resolve(dir,"study.json"),"utf8"));
if(manifest.public!==false||manifest.historical_approval!==false) throw Error("Private studies only");
const payload={};
for(const id of ["arch","1892","1898","1900","1901","library","portal"]){
  const b=await readFile(resolve(dir,id+".glb"));
  if(createHash("sha256").update(b).digest("hex")!==manifest.files[id]) throw Error(id);
  payload[id]=b.toString("base64");
}
const [{output}]=await build({configFile:false,build:{lib:{
  entry:"src/scene/Sections.ts",formats:["iife"],name:"Sections"},target:"es2022",write:false}});
const css=output.find(x=>x.fileName.endsWith(".css")).source;
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
await writeFile(out,`<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Grand Army Plaza · ChronoNYC 4D</title><style>${css}</style>
<body><main>Loading the seven private sections…</main><script>${js}</script>
<script>Sections.start(${JSON.stringify(payload)}).catch(e=>{document.querySelector("main").textContent="This study needs WebGL 2. "+e.message;console.error(e)})</script></body></html>`,{flag:"wx"});

import {build} from "vite";
import {readFile,writeFile} from "node:fs/promises";
import {resolve,sep} from "node:path";
import {createHash} from "node:crypto";
const [input,target]=process.argv.slice(2);
if (!target || resolve(target).startsWith(resolve("..")+sep)) throw Error("Use a private output file");
const packet=await readFile(input);
const meta=JSON.parse(await readFile("../research/r1/eighth/light/observations.json"));
if (meta.public!==false || meta.accepted!==false || createHash("sha256").update(packet).digest("hex")!==meta.payload)
  throw Error("Changed inputs");
const [{output}]=await build({configFile:false,build:{
  lib:{entry:"src/scene/Daylight.ts",formats:["iife"],name:"Daylight"},
  target:"es2022",write:false,minify:true}});
const css=output.find(x=>x.fileName.endsWith(".css")).source;
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
const raw=packet.toString("utf8").replaceAll("<","\\u003c");
await writeFile(target,`<!doctype html><html lang="en"><meta charset="utf-8">
<link rel="icon" href="data:,"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ChronoNYC 4D · Sunlight studies</title>
<style>${css}</style><body>Preparing the daylight study…
<script>${js}</script><script>Daylight.run(${raw}).catch(()=>{
document.body.textContent="Unable to verify the private study. Use a WebGL 2 browser with the original bundle."})</script></body></html>`);

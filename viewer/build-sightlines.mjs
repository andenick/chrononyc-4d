// Private artifact only. The source and measured packet never enter viewer/public.
import { build } from "vite";
import { readFile, writeFile, realpath } from "node:fs/promises";
import { resolve, dirname, sep } from "node:path";
import { createHash } from "node:crypto";

const [folder] = process.argv.slice(2);
if (!folder || (await realpath(folder)+sep).startsWith(await realpath("..")+sep))
  throw Error("Use an unsynced private directory outside this repository");
const raw=await readFile(resolve(folder,"packet.json"));
const meta=JSON.parse(await readFile(resolve(folder,"inputs.json")));
if (meta.public!==false || meta.accepted!==false || createHash("sha256").update(raw).digest("hex")!==meta.payload)
  throw Error("Unverified packet");
if (!meta.preview) {
  const pinned=await readFile("../research/r1/ninth/view/inputs.json");
  if (JSON.stringify(meta)!==JSON.stringify(JSON.parse(pinned))) throw Error("Source mismatch");
}
const [{output}]=await build({configFile:false,build:{
  lib:{entry:"src/scene/Sightlines.ts",formats:["iife"],name:"Sightlines"},
  target:"es2022",write:false,minify:true}});
const css=output.find(x=>x.fileName.endsWith(".css")).source;
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
const template=await readFile("sightlines.html","utf8");
const payload=raw.toString("utf8").replaceAll("<","\\u003c");
const html=template.replace("/*CSS*/",()=>css).replace("/*JS*/",()=>js).replace("/*DATA*/null",()=>payload);
if (Buffer.byteLength(html)>=45e6) throw Error("Split the study before distributing");
const dest=resolve(folder,"Sightlines.html");
if (await realpath(dirname(dest))!==await realpath(folder)) throw Error("Destination");
await writeFile(dest,html);

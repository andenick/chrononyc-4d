// Bundle only the private pixel reader. No external script, server or tile requests.
import { build } from "vite";
import { readFile, writeFile } from "node:fs/promises";
import { resolve, sep } from "node:path";
import { createHash } from "node:crypto";
const [manifest,file]=process.argv.slice(2);
if(!file||resolve(file).startsWith(resolve("..")+sep))throw Error("Use a new private output outside checkout");
const data=JSON.parse(await readFile(manifest,"utf8"));
const hash=b=>createHash("sha256").update(b).digest("hex");
const receipts=await readFile("../research/r1/second/tiles/receipts.json");
if(data.public!==false||data.accepted!==false||data.receipt!==hash(receipts)||Object.keys(data.tiles).length!==936)
  throw Error("Unapproved source manifest");
for(const {year,x,y,sha256} of JSON.parse(receipts).tiles){
  const tile=data.tiles[[year,x,y].join("/")];
  if(tile.sha256!==sha256||hash(Buffer.from(tile.body,"base64"))!==sha256)throw Error("Invalid tile");
}
const [{output}]=await build({configFile:false,build:{
  lib:{entry:"src/scene/NativeReview.ts",formats:["iife"],name:"Native"},
  target:"es2022",write:false,minify:true}});
const css=output.find(x=>x.fileName.endsWith(".css")).source;
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
const html=`<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src blob: data:">
<title>Source windows · ChronoNYC 4D</title>
<style>${css}</style><body>Opening private sources…
<script>${js}</script><script>Native.start(${JSON.stringify(data).replaceAll("<","\\u003c")})</script></body></html>`;
if(Buffer.byteLength(html)>=64000000)throw Error("Split private reader");
await writeFile(file,html,{flag:"wx",mode:0o600});

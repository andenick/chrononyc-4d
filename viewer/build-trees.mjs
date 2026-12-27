// Self-contained private review artifact. No third-party scripts or network reads.
import {build} from "vite";
import {readFile,writeFile} from "node:fs/promises";
import {resolve,sep} from "node:path";
import {createHash} from "node:crypto";

const [input,target]=process.argv.slice(2);
if(!target||resolve(target).startsWith(resolve("..")+sep))throw Error("Private output only");
const dir="../research/r1/seventh/trees/";
const pin=JSON.parse(await readFile(dir+"summary.json","utf8"));
const raw=await readFile(input);
if(createHash("sha256").update(raw).digest("hex")!==pin.payload||pin.public!==false||pin.accepted!==false)
  throw Error("Unexpected payload");
const obs=JSON.parse(await readFile(dir+"notes.json","utf8"));
const [{output}]=await build({configFile:false,build:{
  lib:{entry:"src/scene/TreeReview.ts",formats:["iife"],name:"TreeReview"},
  target:"es2022",write:false,minify:true}});
const css=output.find(x=>x.fileName.endsWith(".css")).source;
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
const data=JSON.stringify([JSON.parse(raw),obs]).replaceAll("<","\\u003c");
const body=`<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src blob: data:">
<title>Street tree records · ChronoNYC 4D</title><style>${css}</style>
<body>Opening street tree records…
<script>${js}</script><script>TreeReview.start(...${data})</script></body></html>`;
if(Buffer.byteLength(body)>64000000)throw Error("Split viewer");
await writeFile(target,body,{flag:"wx",mode:0o600});

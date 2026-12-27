import {build} from "vite";
import {writeFile} from "node:fs/promises";
import {resolve,sep} from "node:path";
const file=resolve(process.argv[2]);
if(file.startsWith(resolve("..")+sep))throw Error("Keep the probe external");
const [{output}]=await build({configFile:false,build:{write:false,
  lib:{entry:"qa/shadow-probe.ts",formats:["es"],name:"ShadowProbe"},target:"es2022"}});
const js=output.find(x=>x.type==="chunk").code.replaceAll("</script","<\\/script");
await writeFile(file,'<!doctype html><html lang="en"><head><link rel="icon" href="data:,"></head><body><script type="module">'+js+'</script></body></html>');

// Build a self-contained private viewer. No CDN, persistent state or network.
import { build } from 'vite';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve, relative } from 'node:path';
import { createHash } from 'node:crypto';

const [file, output] = process.argv.slice(2);
if (!file || !output || !relative(resolve('..'),resolve(output)).startsWith('../')) {
  throw new Error('Choose a private HTML path outside the repository');
}
const raw = await readFile(file);
const hash = x => createHash('sha256').update(x).digest('hex');
if (hash(raw) !== '91dc42ecc2b998170228cbc30b5562cdeb636f8d0202e580ed883e6e68dda167')
  throw new Error('Unverified study');
const [{output: files}] = await build({
  configFile: false,
  build: {lib: {entry:'src/roof.ts',formats:['iife'],name:'Roof'}, write:false, target:'es2022', minify:true}
});
const script = files.find(x=>x.type==='chunk').code.replaceAll('</script','<\\/script');
const html = (await readFile('roof.template.html','utf8'))
  .replace('<!-- styles -->',()=>'<style>'+files.find(x=>x.fileName.endsWith('.css')).source+'</style>')
  .replace('<!-- study -->',()=>'<script>'+script+'\nRoof.openStudy('+raw.toString().replaceAll('<','\\u003c')+')</script>');
await writeFile(output,html,{flag:'wx'});
console.log('study',hash(raw),'viewer',hash(html));

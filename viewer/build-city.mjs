// Bundle only private reader code. Raw imagery stays outside the working tree.
import {build} from 'vite'
import {readFile,writeFile} from 'node:fs/promises'
import {relative,resolve} from 'node:path'
const file=process.argv[2]
if(!file || !relative(resolve('..'),resolve(file)).startsWith('../'))
  throw new Error('Use a private path outside the repository')
const [{output}]=await build({configFile:false,build:{lib:{entry:'city-compare.js',name:'Atlas',formats:['iife']},write:false,target:'es2022',minify:true}})
const license=await readFile('node_modules/three/LICENSE','utf-8')
await writeFile(file,'/*! '+license+' */\n'+output.find(x=>x.type==='chunk').code)

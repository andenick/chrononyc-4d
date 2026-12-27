// Evaluate production clock and Three's directional-light matrix, without DOM or network.
const path = require('node:path'), fs = require('node:fs')
const dir = path.resolve(__dirname, '../../../../viewer')
const local = require('node:module').createRequire(path.join(dir, 'package.json'))
const T=local('three'), ts=local('typescript')
const exportsClock={}
const source=fs.readFileSync(path.join(dir,'src/scene/SolarClock.ts'),'utf8')
new Function('exports','require',ts.transpileModule(source,{compilerOptions:{
    target:ts.ScriptTarget.ES2020,module:ts.ModuleKind.CommonJS
}}).outputText)(exportsClock,local)
const {lon,lat,summer}=JSON.parse(fs.readFileSync(0,'utf8'))
const light=new T.DirectionalLight(0xfffbeb,1.85)
light.shadow.mapSize.set(1024,1024)
Object.assign(light.shadow.camera,{near:20,far:900,left:-320,right:320,top:320,bottom:-320})
light.shadow.bias=-.0005
// WebGLShadowMap allocates and updates this on the first render.
light.shadow.camera.updateProjectionMatrix()
const rows=[]
function observe(key,doy,hour){
  const sun=exportsClock.computeSolarPosition(lat,lon,doy,hour,1924)
  light.position.copy(sun.dir).multiplyScalar(280)
  light.updateMatrixWorld(true)
  light.target.updateMatrixWorld(true)
  light.shadow.updateMatrices(light)
  rows.push({key,doy,hour,az:sun.azimuthDeg,alt:sun.elevationDeg,xyz:sun.dir.toArray(),
     utc:sun.utc/1000,matrix:light.shadow.matrix.toArray()})
}
for (const day of [32,80,167,266,356]){
  for (const hour of [9,12,15])observe(day+'-'+hour,day,hour)
}
observe('midnight',80,0)
observe('ridge',32,exportsClock.eventHour('1941-02-01T12:00:00-05:00',lon))
observe('summer',summer.doy,exportsClock.eventHour(summer.iso_datetime,lon))
console.log(JSON.stringify({revision:T.REVISION,rows}))

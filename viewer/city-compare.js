import {blockArchive,blockControls} from './city-block.js';
import {earlyMap} from './city-early.js';
import {installField} from './city-field.js';
import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const $=id=>document.getElementById(id), txt=(id,text)=>$(id).textContent=text;
const {index,services,islands,studies,anomalies,reviews,field,phase,early,block,atlas}=JSON.parse($('payload').textContent);
$('payload').remove();
const updateField=installField(field,index,code=>{
  $('search').value='';
  $('group').selectedIndex=0;
  choose();
  $('place').value=code;
  change();
  window.scrollTo({top:0,behavior:'instant'});
},anomalies);
const years=Object.keys(services).map(Number), label=y=>y===2001?'2001–02':String(y);
const all=['All locations','Pilot areas','Islands','Manhattan','Bronx','Brooklyn','Queens','Staten Island'];
const collection=block?'20 close-ups':'14-date studies';
if(phase){
 all.push(collection);
 $('scope').add(new Option('Reported dates · before review','raw'));
 $('scope').value='dated';
 $('years').classList.add('phases');
}
const ctx=$('map').getContext('2d');
let set=[], a, rows=[], shown=[], image, year=block?1924:2024, mode='plan', sel=null, seq=0;
let scene,camera,controls,gl,solids,tex,offsets=[];
const state=$('stage').dataset;
let surveyImage;
const historical=earlyMap(early,ctx,$,label,link,()=>{
  mode='survey';year=1924;$('scope').value='dated';change()
});
blockArchive(block,index,$,link);
const test=blockControls(block,$,()=>paint());
if(test){
 $('wordmark').after($('survey'));
 $('group').setAttribute('aria-label','Filter by borough or select 20 close-ups');
}
const node=(name,s)=>{const n=document.createElement(name);n.textContent=s;return n};
function link(label,url){
 const n=node('a',label);n.href=url;n.target='_blank';n.rel='noopener noreferrer';return n
}
// Keep the raw register recoverable. See docs/program/CITY_OVAL.md.
const campus=new Map([['1256116','1089111'],['1256117','1089110'],['1249848','1088609']]);
function disputed(r){
 return (field||block) && a.code==='MN0902' && !r[7] && r[5]===1930 && campus.get(r[0])===r[1];
}
const review=()=>phase?.cases[a?.code]?.[year];
const flattened=r=>$('scope').value==='dated' && review()?.flat.includes(r[0]);
function exclusion(r,y){
 if(review()?.hide.includes(r[0]) && !disputed(r))return 'evidence holds';
 if(!r[5] || (r[7] && !r[6]))return 'missing dates';
 if((r[6] && r[5]>=r[6]) || (!r[7] && r[6]))return 'date conflicts';
 if(disputed(r) && y<2015)return 'campus date holds';
 return 'outside period';
}
function isDated(r,y){
 if(review() ? review().hide.includes(r[0]) : disputed(r) && y<2015)return false;
 return registerDate(r,y)
}
function registerDate(r,y){
 const end=y===2001?2002:y;
 return r[5] && r[5]<y && (r[7]?r[6]>end:!r[6]);
}
function filtered(){
 const value=$('scope').value;
 return rows.filter(r=>value==='dated'?isDated(r,year):value==='raw'?registerDate(r,year):r[7]===(value==='old'))
}
function path(parts){
 const p=new Path2D();
 for(const part of parts)for(const ring of part){
    ring.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));
    p.closePath()
 }
 return p
}
function plan(){
 ctx.setTransform(1,0,0,1,0,0);
 ctx.clearRect(0,0,1024,1024);
 test?.transform(ctx,mode);
 if(image)ctx.drawImage(image,0,0,1024,1024);
 if(mode==='photo'||mode==='survey'){ctx.setTransform(1,0,0,1,0,0);return}
 ctx.scale(.1024,.1024);
 if(mode==='plan'){
    for(const r of shown){
       ctx.strokeStyle='#092322cc';ctx.lineWidth=37;ctx.stroke(r.path);
       ctx.fillStyle=r[7]?'#eb792a4d':'#4bdbc038';ctx.fill(r.path,'evenodd');
       ctx.strokeStyle=r[7]?'#ffc580':'#9affea';ctx.lineWidth=16;ctx.stroke(r.path);
    }
    if(sel){
       ctx.fillStyle='#ffe17a96';ctx.fill(sel.path,'evenodd');
       ctx.lineWidth=36;ctx.strokeStyle='#ffdd5a';ctx.stroke(sel.path)
    }
 }
 if(a.outline.length){
   ctx.setLineDash([64,65]);ctx.lineWidth=31;ctx.strokeStyle='#fff4c6';ctx.stroke(path(a.outline));ctx.setLineDash([])
 }
 ctx.setTransform(1,0,0,1,0,0)
}
function selection(r){
 sel=r;delete state.picked;
 if(!r){
   txt('pick',mode==='photo'?'Choose Outlines or 3D to inspect building records.':
      !shown.length?'No matching records in this layer. The aerial may still show structures.':
      mode==='orbit'&&!shown.some(k=>k[2]&&k[1]!=='3347227')?'No usable roof heights. Choose Outlines to see flat records.':
      'Tap a building to inspect its source, dates and reported height.');
   return
 }
 let [id,bin,h,,cut,born,end,old,row]=r;
 let text=(old?'Retired':'Current')+' row '+row+' · BIN '+(bin||'unknown')+' · '+(h?h.toFixed(1)+' m':'height unknown');
 text+=' · Reported start '+(born||'unknown')+(old?' · Reported end '+(end||'unknown'):'');
 if(disputed(r))text+=' · 1930 conflicts with campus evidence. Completion date unresolved.';
 if(flattened(r))text+=' · Height withheld for this survey.';
 if(review()?.deck && id==='378582')text+=' · Roof parking documented. Height and extent uncertain.';
 if(review()?.deck && id==='1290617')text+=' · Probable park deck. Surface elevation unverified.';
 if(cut)text+=' · Clipped at frame edge';
 if(end && born>=end)text+=' · Date conflict. Check the source.';
 if(!isDated(r,year))text+=' · Outside the strict date filter.';
 if(block)text+=' · DOITT '+id;
 if(!Number(id))text+=' · No usable record ID.';
 txt('pick',text);
 state.picked=(old?'past':'now')+'-'+row
}
function showSources(){
 const area=$('links'),f=a.frames[year];
 area.replaceChildren(node('p','Mosaic coverage by opacity '+(f.coverage*100).toFixed(2)+'%. Very light pixels '+(f.white*100).toFixed(2)+'%. White may indicate scan borders or genuine bright surfaces.'));
 for(let [name,url,key] of [['Current footprints',a.url,a.sha256],['Retired footprints',a.retired_url,a.retired_sha256]]){
   const p=node('p','');p.append(link(name,url),' · '+key.slice(0,12)+'…');area.append(p)
 }
 const root='https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/'+services[year]+'/MapServer';
 const p=node('p','');
 const layer=phase?.layers[year];
 if(layer){
   p.append(link(label(year)+' · '+layer.credit,root),' · ',link('NYC catalog',layer.item),' · '+layer.when+' ');
   for(const tile of f.tiles)p.append(' · ',link(tile.split('/').slice(-2).reverse().join('/'),tile));
   area.append(p,link('NYC terms',layer.terms),' · Cropped and reduced. Catalog dates may describe multiple flights.');
   return
 }
 p.append(link(label(year)+' · '+({1951:'NYC OTI · NYS DOS',1996:'NYC OTI · NYC',2001:'NYP DOS',2006:'New York State Orthoimagery Program',2008:'New York State Orthoimagery Program'}[year]||'NYC OTI'),root));
 if(block && f.tiles){
   const entry=block.catalog[year];
   p.append(' · ',link('Catalog',entry.item),' · '+f.size+' px · z'+f.z);
   for(const u of f.tiles)p.append(' · ',link(u.split('/').slice(-2).reverse().join('/'),u));
 }else for(let x=Math.floor(a.left/256);x*256<a.left+a.size;x++)for(let y=Math.floor(a.top/256);y*256<a.top+a.size;y++)
   p.append(' · ',link(x+'/'+y,root+'/tile/'+a.z+'/'+y+'/'+x));
 area.append(p);
 area.append([2001,2006,2008].includes(year)?link('NYC terms','https://www.nyc.gov/home/terms-of-use.page'):
    link('CC BY 4.0','https://creativecommons.org/licenses/by/4.0/'),' · Aerials cropped, reduced and annotated.');
}
function extras(){
 const box=$('source');box.replaceChildren();
 if(a.nta==='SI9591'||a.nta==='BX0291'){
   box.append(node('p','These references cover the island pair. A caption may describe the other island.'))
 }
 for(const r of islands.filter(v=>v.code===a.nta)){
   let d=node('details','');d.append(node('summary',r.date+' · '+r.title));
   d.append(node('p',r.caption));
   if(r.src){
     let i=new Image();i.alt=r.title;i.src='data:image/webp;base64,'+r.src;d.append(i)
   }else d.append(node('p','Image withheld. Read the catalog limits.'));
   d.append(node('p',r.observation),node('p',r.limit),link(r.author,r.url),node('p',r.rights+(r.src?' Reduced preview.':'')));
   if(r.license_url)d.append(link('License',r.license_url));
   box.append(d)
 }
}
function init3(){
 if(gl)return true;
 const el=$('webgl');
 if(!el.getContext('webgl2',{antialias:true,alpha:true})){
    $('orbit').disabled=true;
    $('orbit').title='WebGL 2 unavailable';return false
 }
 gl=new T.WebGLRenderer({canvas:el,antialias:true,alpha:true});
 gl.setSize(1024,1024,false);
 scene=new T.Scene();
 camera=new T.OrthographicCamera(-1,1,1,-1,.01,30);
 camera.up.set(0,0,1);
 controls=new OrbitControls(camera,el);
 controls.minZoom=.45;controls.maxZoom=12;
 controls.maxPolarAngle=Math.PI*.475;
 controls.addEventListener('change',draw3);
 const sun=new T.DirectionalLight(0xffefd0,2.35);
 sun.position.set(-4,-2,6);
 scene.add(new T.HemisphereLight(0xfffaf1,0x948679,1.7),sun);
 tex=new T.CanvasTexture($('map'));tex.colorSpace=T.SRGBColorSpace;
 const ground=new T.Mesh(new T.PlaneGeometry(2,2),new T.MeshBasicMaterial({map:tex,alphaTest:.5}));
 scene.add(ground);
 return true
}
function draw3(){
 if(!gl||mode!=='orbit')return;
 gl.render(scene,camera);
 state.azimuth=String(controls.getAzimuthalAngle());state.zoom=String(camera.zoom);
 state.calls=String(gl.info.render.calls);
}
function home(){
 if(!gl)return;
 camera.position.set(1.25,-3.1,3.7);
 controls.target.set(0,0,.06);
 camera.zoom=.735;
 camera.updateProjectionMatrix();controls.update();draw3()
}
function clear3(){
 if(solids){
   scene.remove(solids);
   solids.geometry.dispose();solids.material.dispose();solids=null
 }
 offsets=[]
}
function model(){
 clear3();
 tex.needsUpdate=true;
 const geometries=[],point=([x,y])=>new T.Vector2(x/5000-1,1-y/5000);
 let end=0;
 const deck=Boolean(image && review()?.deck && $('scope').value==='dated');
 state.deck='off';
 for(const r of shown){
    if(!r[2]||r[1]==='3347227'||flattened(r))continue; // The arch opening is absent in the registry polygon.
    let parts=r[3].map(([outer,...holes])=>{
       const s=new T.Shape(outer.map(point));
       s.holes=holes.map(h=>new T.Path(h.map(point)));
       return s
    });
    const g=new T.ExtrudeGeometry(parts,{depth:r[2]*2/a.width_m,bevelEnabled:false});
    const n=g.attributes.position.count;
    const colors=new T.BufferAttribute(new Float32Array(n*3),3);
    let main=new T.Color(r[7]?0xcc814a:0x4b9091),roof=new T.Color(r[7]?0xffc580:0xc0e6d7);
    for(let k=0;k<n;k++){
      let col=g.attributes.normal.getZ(k)>.9?roof:main;
      colors.setXYZ(k,col.r,col.g,col.b)
    }
    g.setAttribute('color',colors);
    if(deck){
       const uv=new T.BufferAttribute(new Float32Array(n*2).fill(-1),2);
       if((a.code==='BX0491' && r[0]==='1290617' && r[1]==='2130575') ||
          (a.code==='QN0707' && r[0]==='378582' && r[1]==='4112479')){
          const pos=g.attributes.position;
          for(let k=0;k<n;k++)if(g.attributes.normal.getZ(k)>.9){
             uv.setXY(k,(pos.getX(k)+1)*.5,(pos.getY(k)+1)*.5)
          }
          state.deck='aerial'
       }
       g.setAttribute('deckUV',uv)
    }
    offsets.push({begin:end,end:end+n,row:r});
    end+=n;geometries.push(g)
 }
 if(geometries.length){
   const mat=new T.MeshLambertMaterial({vertexColors:true});
   if(deck){
      // Reuse the ground texture only on the positively identified top face.
      mat.customProgramCacheKey=()=> 'park-deck';
      mat.onBeforeCompile=shader=>{
         shader.uniforms.aerial={value:tex};
         shader.vertexShader='attribute vec2 deckUV; varying vec2 surface;\n'+shader.vertexShader
             .replace('#include <begin_vertex>','#include <begin_vertex>\n surface=deckUV;');
         shader.fragmentShader='uniform sampler2D aerial; varying vec2 surface;\n'+shader.fragmentShader
             .replace('#include <opaque_fragment>',
              'if(surface.x>=0.0){ outgoingLight=texture2D(aerial,surface).rgb; }\n#include <opaque_fragment>');
      }
   }
   solids=new T.Mesh(mergeGeometries(geometries),mat);
   scene.add(solids);
   for(const item of geometries)item.dispose()
 }
 state.volumes=String(offsets.length);
 draw3();
}
let press;
$('webgl').addEventListener('pointerdown',e=>{press=[e.clientX,e.clientY]});
$('webgl').addEventListener('pointerup',e=>{
 if(!press||Math.hypot(e.clientX-press[0],e.clientY-press[1])>7||!solids)return;
 const box=$('webgl').getBoundingClientRect();
 const p=new T.Vector2(2*(e.clientX-box.x)/box.width-1,1-2*(e.clientY-box.y)/box.height);
 const cast=new T.Raycaster();
 cast.setFromCamera(p,camera);
 const hit=cast.intersectObject(solids,false)[0];
 const marker=hit&&offsets.find(obj=>obj.end>hit.faceIndex*3);
 selection(marker?.row);
 const color=solids.geometry.attributes.color;
 for(let obj of offsets){
   const c=new T.Color(obj===marker?0xffaa22:obj.row[7]?0xcc814a:0x4b9091);
   const roof=new T.Color(obj===marker?0xffdb58:obj.row[7]?0xffc580:0xc0e6d7);
   for(let i=obj.begin;i<obj.end;i++){
     const colorValue=solids.geometry.attributes.normal.getZ(i)>.9?roof:c;
     color.setXYZ(i,colorValue.r,colorValue.g,colorValue.b)
   }
 }
 color.needsUpdate=true;draw3()
});
$('map').onclick=e=>{
 if(state.ready!=='yes')return;
 const b=$('map').getBoundingClientRect();
 const p=(e.clientX-b.x)/b.width,q=(e.clientY-b.y)/b.height;
 if(mode==='photo'&&test){test.magnify(p,q);return}
 if(mode!=='plan')return;
 const [x,y]=(test?test.point(p,q):[p,q]).map(n=>n*10000);
 selection(shown.findLast(r=>ctx.isPointInPath(r.path,x,y,'evenodd')));
 plan()
};
function paint(refit=false){
 if(!a)return;
 if(mode==='orbit'&&!init3())mode='plan';
 $('map').hidden=mode==='orbit';$('webgl').hidden=mode!=='orbit';
 for(const k of ['plan','orbit','photo'])$(k).setAttribute('aria-pressed',mode===k);
 for(let y of years){
   $('y'+y).hidden=!a.frames[y];
   $('y'+y).setAttribute('aria-pressed',y===year)
 }
 state.deck='off';
 shown=filtered();
 if(test)shown=test.select(a,year,mode,$('scope').value,shown,rows);
 selection(null);plan();
 $('stage').classList.toggle('scene',mode==='orbit');
 state.mode=mode;state.volumes='0';
 if(mode==='orbit'){model();if(refit)home()}else clear3();
 const scope=$('scope').value, f=a.frames[year];
 if(field||block){
   const replay=$('replay');
   replay.hidden=false;
   replay.href='#'+[a.code,year,mode,scope].join('/')+(test?.suffix()||'');
   replay.textContent='Reopen this view at the default camera';
 }
 txt('badge',mode==='photo'?'Aerial only':{now:'Modern · all dates',old:'Retired · all dates',dated:'Date candidates',raw:'Before review'}[scope]);
 const anomaly=anomalies.find(k=>k.code===a.code&&Number(k.year)===year);
 txt('message',!f.coverage?'No imagery · missing coverage':f.white>=.999?'Blank white source · hidden':
   f.coverage<1?'Partial coverage':f.white>.08?'White areas require review':
   anomaly&&(anomaly.white_rows||anomaly.white_columns)?'Bright scan lines · verify source':'');
 if(phase && mode==='orbit' && state.volumes==='0'){
   const notice=$('message');
   notice.textContent=notice.textContent?notice.textContent+' · 0 volumes':'Flat aerial · 0 volumes';
 }
 txt('epoch',label(year));
 const summary=shown.length+' footprints · '+shown.filter(r=>r[2]).length+' reported heights';
 txt('totals',summary+' · '+Math.round(a.width_m)+' m across'+
   (mode==='orbit'?' · '+state.volumes+' volumes shown':'')+
   (mode==='orbit'&&shown.some(r=>r[1]==='3347227')?' · Arch omitted. Its footprint would fill the opening.':''));
 txt('help',mode==='orbit'?'Drag to orbit. Pinch or scroll to zoom. Tap a roof to inspect.':
      mode==='plan'?'North up. Tap a footprint for its record. Change dates to compare.':'North up. Select a year or switch to Outlines.');
 if(mode==='plan'&&!shown.length)txt('help','0 outlines in this layer. Compare the imagery or choose another register.');
 if(mode==='orbit'&&state.volumes==='0')txt('help',!image?'0 volumes · No usable aerial. Modern study boundary only.':'0 volumes · Showing the aerial on a flat plane. Drag to orbit.');
 const evidence=$('evidence');
 evidence.replaceChildren();
 if(reviews[a.code]){
   const heading=node('div',label(year)+' · Date candidate review');heading.className='over';
   evidence.append(heading,node('p',reviews[a.code][year]));
   if((field||block) && a.code==='MN0902'){
      const note=node('p',phase?'The science centers are documented together by 2015. Their reported 1930 date is disputed. ':'Three present-day shapes carry a disputed 1930 date. The science centers are documented by 2015. Earlier dated views omit them. ');
      note.append(link('DOB filings','https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=1088609'),' · ',
          link('CUNY notice','https://asrc.gc.cuny.edu/headlines/2015/11/cuny-asrc-highlighted-in-architectural-record/'));
      evidence.append(note)
   }
   if((field||block) && scope==='dated' && mode!=='photo'){
      const reasons=new Map();
      for(const r of rows)if(!isDated(r,year)){
         const reason=exclusion(r,year);
         reasons.set(reason,(reasons.get(reason)||0)+1)
      }
      const missing=shown.filter(r=>!r[2]).length;
      const excluded=Array.from(reasons,([label,n])=>n+' '+label).join(' · ');
      if(excluded)evidence.append(node('p','Excluded from this date · '+excluded));
      const flat=shown.filter(flattened).length;
      if(flat)evidence.append(node('p','Reference outlines with height withheld · '+flat));
      if(missing)evidence.append(node('p','Outlines without heights · '+missing+' remain flat.'));
   }
   if(scope!=='dated'||mode==='photo'||mode==='survey'){
      const compare=node('button','Show these date candidates');
      compare.onclick=()=>{$('scope').value='dated';if(mode==='photo'||mode==='survey')mode='plan';paint();$('stage').scrollIntoView({block:'center'})};
      evidence.append(compare)
   }
   evidence.append(node('p',a.kind==='sample'?'Visual comparison only. Dates, heights and alignments remain open.':'C and R identify current and retired source rows. Each discrepancy remains open.'));
 }
 txt('warning',[$('orbit').disabled?'WebGL unavailable. Plan view is active.':'',
    a.share!=null&&a.share<.5?'Less than half this window lies inside the named planning area.':'',
    mode!=='photo'&&mode!=='survey'&&scope==='raw'?'Reported dates only. May include disputed buildings.':
    mode!=='photo'&&mode!=='survey'&&scope!=='dated'?'Overlay includes records from other dates.':''].filter(Boolean).join(' '));
 if(phase){
    const decision=review();
    $('compareControls').hidden=!decision;
    $('changes').hidden=false;
    $('changes').value='';
    if(decision){
       const compare=$('against');
       const last=Number(compare.value);
       compare.replaceChildren(...years.filter(y=>y!==year).map(y=>new Option(label(y),String(y))));
       compare.value=String(last && last!==year?last:year===2024?(block?1924:2008):2024);
       $('before').hidden=mode==='survey'||!(decision.hide.length || decision.flat.length || decision.deck);
       $('before').textContent=scope==='raw'?'After review':'Before review';
       $('decision').textContent=decision.note ? 'Dated view · '+decision.note : (phase.layers[year]?.when ?? 'Switch dates to compare at the same camera angle.');
       if(a.code==='QN0707' && year>=1996){
         evidence.append(link('DOB · roof parking','https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=4112479&job__=420953819&%24select=job__,pre__filing_date,job_description'),
           ' · ',link('Phased removal','https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=4112479&job__=420649490&%24select=job__,pre__filing_date,job_description'))
       }
       if(a.code==='BX0491' && year>=2010){
         evidence.append(link('NYC Parks · track and playing fields','https://data.cityofnewyork.us/resource/qnem-b8re.json?gispropnum=X030'))
       }
    }
 }
 historical?.show(mode,a,year,image,surveyImage);
 test?.finish(mode,f);
 showSources();
 state.year=String(year);state.area=a.code;state.ready='yes';state.count=String(shown.length)
}
async function change(){
 const token=++seq,id=$('place').value;
 state.ready='no';
 const r=set.find(v=>v.code===id);
 const fresh=r!==a;
 $('stage').style.visibility='hidden';
 if(!r){
    historical?.show(null,null);test?.reset();a=null;rows=[];shown=[];image=null;clear3();
    txt('title','No matches');txt('warning','Clear the search or switch collection.');
    for(const k of ['totals','region','info','source','pick','links','count','help','evidence','message','localSources'])txt(k,'');
    $('compareControls').hidden=true;$('changes').value='';$('replay').hidden=true;updateField(null);delete state.picked;state.area='';state.ready='empty';return
 }
 try{
   if(!r.frames[year]){
      txt('fallback',label(year)+' unavailable here. Showing 2024.');
      year=2024
   }else txt('fallback','');
   const f=r.frames[year];
   let img=null,newRows=rows,oldMap=surveyImage;
   if(f.src&&f.white<.999){
      img=new Image();img.src='data:image/webp;base64,'+f.src;
      await img.decode()
   }
   if(fresh){
      if(historical)oldMap=await historical.load(r.code);
      let packed=new Blob([Uint8Array.from(atob(r.vectors),ch=>ch.charCodeAt(0))]);
      newRows=await new Response(packed.stream().pipeThrough(new DecompressionStream('gzip'))).json();
      for(const v of newRows)v.path=path(v[3])
   }
   if(token!==seq)return;
   a=r;rows=newRows;image=img;surveyImage=oldMap;
   txt('count',($('place').selectedIndex+1)+' / '+set.length);
   txt('title',a.name);txt('region',a.borough+' · '+(a.kind==='pilot'?'Pilot area':a.code)+(a.share!=null?' · '+(100*a.share).toFixed(1)+'% inside':''));
   txt('info',studies[a.code]||(a.note?'1924, 1951, 1996 and 2024 · '+a.note:''));
   if(fresh){extras();updateField(a)}
   paint(fresh);$('stage').style.visibility='visible'
 }catch(e){
   if(token!==seq)return;
   state.ready='error';txt('warning','This study could not load. Check browser support and the file digest.');
   console.error(e)
 }
}
function choose(){
 const current=$('place').value, group=$('group').value, q=$('search').value.trim().toLowerCase();
 set=index.filter(r=>{
   const match=group===all[0]||(group===all[1]&&r.kind==='pilot')||
     (group===all[2]&&r.kind==='island')||r.borough===group||(group===collection && phase?.order.includes(r.code));
   return match&&q.split(/\s+/).every(k=>(r.name+' '+r.code+' '+r.borough).toLowerCase().includes(k))
 });
 $('place').replaceChildren(...set.map(r=>new Option(phase && r.kind!=='pilot' ? r.code+' · '+r.name : r.name+' · '+(r.kind==='pilot'?r.borough:r.code),r.code)));
 if(set.some(r=>r.code===current))$('place').value=current;
 $('prev').disabled=$('next').disabled=set.length<2;change()
}
function step(n){
 if(!set.length)return;
 $('place').selectedIndex=($('place').selectedIndex+n+set.length)%set.length;
 change()
}
$('group').replaceChildren(...all.map(name=>new Option(name,name)));
$('group').onchange=()=>{$('search').value='';choose()};
$('search').oninput=choose;$('place').onchange=change;
$('next').onclick=()=>step(1);$('prev').onclick=()=>step(-1);
$('fit').onclick=()=>{if(mode==='orbit')home();else if(mode==='survey')$('divide').click();else if(test && a){test.fit();paint()}else {selection(null);if(a)plan()}};
$('scope').onchange=()=>{if(mode==='photo'||mode==='survey')mode='plan';if(state.ready==='yes')paint()};
for(let k of ['orbit','photo','plan'])$(k).onclick=()=>{mode=k;if(state.ready==='yes')paint(true)};
for(let y of years){
 const b=node('button',label(y));b.id='y'+y;
 b.onclick=()=>{year=y;change()};
 $('years').append(b)
}
// Only accept reader-owned identifiers. Deep links restore a standard comparison,
 // independent of prior zoom, orbit and any previously selected record.
function navigate(hash=location.hash){
 const parts=hash.slice(1).split('/');
 const [code,date,target,scope]=parts;
 if((field||block) && (parts.length===4 || (block&&parts.length===6&&['omit','only'].includes(parts[4])&&/^[0-9]{4}$/.test(parts[5]))) && index.some(r=>r.code===code && r.frames[date]) && years.map(String).includes(date) &&
       (['photo','plan','orbit'].includes(target) || (early && target==='survey')) && (['old','dated','now'].includes(scope) || (phase && scope==='raw'))){
    $('search').value='';
    $('group').selectedIndex=0;
    $('place').replaceChildren(new Option(code,code));
    $('scope').value=scope;
    year=Number(date);
    test?.restore(parts);
    mode=target;
    if(mode==='orbit' && gl)home();
 }
 choose()
}
if(phase){
 const quick=$('changes');
 for(const code of phase.order){
   const r=index.find(t=>t.code===code);
   quick.add(new Option(r.name,code))
 }
 quick.onchange=()=>{
   if(!quick.value)return;
   const key=quick.value;
   $('group').value=collection;$('search').value='';
   $('place').replaceChildren(new Option(key,key));choose()
 };
 $('swap').onclick=()=>{
   if(state.ready!=='yes')return;
   const target=Number($('against').value);
   $('against').append(new Option(label(year),String(year),true,true));
   year=target;change()
 };
 $('before').onclick=()=>{
   if(state.ready!=='yes')return;
   $('scope').value=$('scope').value==='raw'?'dated':'raw';
   if(mode==='photo'||mode==='survey')mode='plan';
   paint()
 }
}
window.addEventListener('hashchange',()=>navigate());
$('replay').onclick=e=>{
 if(location.hash===$('replay').hash){
   e.preventDefault();navigate();
 }
};
navigate()
export {index, field, early, block, atlas, link, navigate}

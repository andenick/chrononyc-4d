// The sheet and the live stage stay separate. Never stretch a sheet to match a parcel.
import {index, field, early, block, atlas, link, navigate} from './city-compare.js'

const $=id=>document.getElementById(id)
const set=(id,value)=>$(id).textContent=value
const pressed=(id,value)=>$(id).setAttribute('aria-pressed',String(value))
const el=(name,text,css)=>{
  const n=document.createElement(name)
  n.textContent=text
  if(css)n.className=css
  return n
}
const btn=(text,fn)=>{
  const b=el('button',text)
  b.onclick=fn
  return b
}
const src=data=>'data:image/webp;base64,'+data
const byCode=new Map(index.map(r=>[r.code,r]))
const places=new Map(atlas.areas.map(r=>[r.code,r]))
const districts=['Bronx','Brooklyn','Manhattan','Queens','Staten Island']
const stage=$('stage'), where=stage.dataset, home=stage.parentNode
const selectors=['sheets','records','research','world']
const tabs=['sheetsTab','edTab','eraTab','worldTab']
const views={scenePhoto:'photo',scenePlan:'plan',sceneOrbit:'orbit'}
const dates=[1924,1951,1996,2024]
const pad=n=>String(n).padStart(2,'0')
let current=atlas.cards[0], pool=atlas.cards, view, age, style
let epoch=8, streetReady, matches=[], hitCount=0
function replace(url){
  if(location.hash!==url) history.replaceState(null,'',url)
}
function show(next){
  view=next
  document.body.classList.toggle('shelf',view!=='world')
  document.body.dataset.section=view
  for(const [i,id] of selectors.entries()){
    if(i<3)$(id).hidden=view!==id
    pressed(tabs[i],view===id)
  }
  if(next==='sheets')$('sceneHolder').append(stage)
  else if(stage.parentNode!==home)home.insertBefore(stage,$('surveyTools'))
  window.scrollTo(0,0)
}
function explorer(code,year,mode){
  show('world')
  const dest='#'+[code,year,mode,'dated'].join('/')
  replace(dest)
  navigate(dest)
}
function groups(value='all'){
  $('mapGroup').value=value
  pool=atlas.cards.filter(r=>value==='all'||r.group===value||places.get(r.code).borough===value)
  $('mapPick').replaceChildren(...pool.map(r=>new Option(r.title+' · '+r.year+' · '+r.key,r.key)))
}
function sheet(wide){
  pressed('sheetButton',wide)
  pressed('cropButton',!wide)
  $('wholeFrame').hidden=!wide
  $('atlasCrop').hidden=wide
  $('zoomPrint').textContent=wide?'Zoom detail':'Zoom'
}
function displayScene(){
  if(view!=='sheets'||where.ready!=='yes'||where.area!==current.code)return
  const date=Number(where.year)
  const p=byCode.get(current.code)
  const series=block.catalog[date]
  set('sceneLabel',date+' · NYC')
  set('caseTotals',p.name+' · '+Math.round(p.width_m)+' m across · '+
    (where.mode==='orbit'?(+where.volumes?where.volumes+' model volumes · Drag to orbit, tap a roof':
      '0 volumes · No dated heights to display. Drag to orbit the flat view.'):
     !p.frames[date].coverage&&where.mode==='photo'?'Aerial unavailable · Try another date':
     where.mode==='plan'?where.count+' outlines · Tap to inspect':'Aerial mosaic · North up · Tap to magnify'))
  set('atlasPicked',where.picked?$('pick').textContent:'')
  $('photoCredit').replaceChildren(link(series.credit==='NYC OTI'?series.credit:'NYC OTI · '+series.credit,series.item),' · ',
      link('CC BY 4.0','https://creativecommons.org/licenses/by/4.0/'),' · Cropped · ',
      link('Current',p.url),' / ',link('Retired footprints',p.retired_url))
  for(const [id,key] of Object.entries(views))pressed(id,where.mode===key)
  for(const y of dates)pressed('s'+y,y===date)
  const fragment='#pair/'+current.key+'/'+date+'/'+where.mode
  $('caseLink').href=fragment
  replace(fragment)
}
new MutationObserver(displayScene).observe(stage,{attributes:true,attributeFilter:['data-picked','data-mode','data-ready','data-area','data-year']})
function pick(r,year=r.default,mode='photo'){
  if(!pool.includes(r))groups()
  current=r
  age=year
  style=mode
  show('sheets')
  $('sheets').dataset.card=r.key
  $('mapPick').value=r.key
  set('mapNumber',pad(pool.indexOf(r)+1)+' / '+pool.length)
  const p=places.get(r.code), county=r.group==='county'
  const basis={local:'Local comparison',context:'Wider context',index:'Sheet index'}
  set('caseTitle',r.title)
  set('caseLocation',p.borough+' · '+(county?'Sheet '+r.number+' of '+r.total:'Coast Survey')+' · '+basis[r.scope])
  set('sheetDate',r.year+(county?' · Census':' · Chart'))
  const crop=$('atlasCrop')
  crop.src=src(r.src)
  crop.alt=r.reading
  $('wholePrint').src=src(r.preview)
  $('wholePrint').alt='Overview with selected detail outlined'
  const [w,h]=r.dimensions, [x,y,s]=r.box
  $('wholeFrame').style.width=100*Math.min(1,w/h)+'%'
  $('wholePrint').style.width='100%'
  Object.assign($('cropBox').style,{left:x/w*100+'%',top:y/h*100+'%',width:s/w*100+'%',height:s/h*100+'%'})
  sheet(false)
  set('printReading',r.reading)
  $('printCredit').replaceChildren(link('Open original',r.url),' · '+r.credit+' · Detail and reduced sheet'+(county?'. The date refers to the census. Some copies were made later.':''))
  set('mapHint',r.limit+' Compare the '+r.default+' view. The two views have separate scales and orientations.')
  navigate('#'+[r.code,age,style,'dated'].join('/'))
}
function step(n){pick(pool[(pool.indexOf(current)+n+pool.length)%pool.length])}
$('mapGroup').replaceChildren(...[['all','All maps'],['county','1950 census'],['coast','Coast Survey'],...districts.map(d=>[d,d])].map(([v,l])=>new Option(l,v)))
$('mapGroup').onchange=()=>{groups($('mapGroup').value);pick(pool[0])}
$('mapPick').onchange=()=>pick(pool[$('mapPick').selectedIndex])
$('mapBack').onclick=()=>step(-1)
$('mapForward').onclick=$('nextStudy').onclick=()=>step(1)
$('sheetButton').onclick=()=>sheet(true)
$('cropButton').onclick=()=>sheet(false)
function magnify(k){
  $('bigPicture').dataset.scale=k
  const frame=$('bigPicture')
  frame.scrollTo(Math.max(0,frame.scrollWidth-frame.clientWidth)/2,Math.max(0,frame.scrollHeight-frame.clientHeight)/2)
  pressed('zoomOne',k===1)
  pressed('zoomTwo',k===2)
}
$('zoomPrint').onclick=$('atlasCrop').onclick=()=>{
  $('bigMap').src=src(current.src)
  $('bigMap').alt=current.reading
  set('bigNote',current.reading)
  $('plateZoom').showModal()
  magnify(1)
}
$('zoomOne').onclick=()=>magnify(1)
$('zoomTwo').onclick=()=>magnify(2)
$('zoomClose').onclick=()=>$('plateZoom').close()
function chooseScene(m){
  if(where.ready!=='yes')return
  $('fit').click()
  $(m).click()
  displayScene()
}
for(const [id,m] of Object.entries(views))$(id).onclick=()=>chooseScene(m)
for(const y of dates){
  const b=btn(String(y),()=>$('y'+y).click())
  b.id='s'+y
  $('spreadDates').append(b)
}
$('jump3d').onclick=()=>{
  chooseScene('orbit')
  $('sheetRight').scrollIntoView({block:'start'})
}
$('resetPair').onclick=()=>$('fit').click()
$('browseBuilding').onclick=()=>explorer(current.code,where.year,where.mode)
$('sheetsTab').onclick=()=>pick(current)
$('worldTab').onclick=()=>{
  if(view!=='world')explorer(view==='sheets'?current.code:where.area||current.code,where.year||current.default,'orbit')
}

const clean=s=>s.toLowerCase().replace(/[’']/g,'').replace(/[^a-z0-9]+/g,' ').trim()
function getIndex(){
  if(!streetReady){
    const input=Uint8Array.from(atob(atlas.ed),c=>c.charCodeAt(0))
    const zip=new Blob([input]).stream().pipeThrough(new DecompressionStream('gzip'))
    streetReady=new Response(zip).json().then(rows=>rows.map(r=>[...r,clean(r[2])]))
  }
  return streetReady
}
function listMore(){
  const list=$('edList')
  for(const [id,b,phrase,path,assignment,verified] of matches.slice(hitCount,hitCount+12)){
    const row=el('article','')
    row.dataset.district=id
    row.append(el('div',b+' · ED '+id,'slabel'))
    if(assignment==='suspect')row.append(el('p','Possible index conflict. Text withheld. Check the printed number and adjacent pages before using this link.','unverified'))
    else row.append(el('p',phrase||'No description in this index.'))
    if(path){
      row.append(link('Open printed description','https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/'+path))
      row.append(el('p',assignment==='printed_ed_correction'?'Page and summary corrected from the printed district entry.':
        verified==='scan_verified'?'Page visually reviewed. Check this specific entry.':'Catalog link only. Scan unreviewed.','imprint'))
    }else{
      row.append(el('p',assignment==='printed_conflict'?'Unresolved. The page prints another district number.':'No page assigned in the index.','unverified'))
    }
    row.append(btn('Browse '+b+' sheets',()=>{
      groups(b)
      pick(pool.find(r=>r.group==='county'))
    }))
    list.append(row)
    hitCount++
  }
  $('edNext').hidden=hitCount===matches.length
}
async function search(){
  const list=await getIndex()
  const query=$('districtQuery').value.trim().toLowerCase().replace(/^(?:ed|ny-1950-)[ ]*(?=\d)/,'')
  const exact=/^\d+-\d+[a-z]?$/.test(query)
  const words=clean(query).split(' ')
  const county=$('districtBoro').value
  const filter=$('districtStatus').value
  matches=list.filter(([id,b,,path,flag,v,text])=>
    (!county||county===b)&&(!filter||filter==='fix'&&flag==='printed_ed_correction'||
      filter==='read'&&v==='scan_verified'||filter==='open'&&!path)&&
    (exact?id.toLowerCase()===query:words.every(w=>text.includes(w)||id.toLowerCase()===w)))
  set('edCount',matches.length.toLocaleString('en-US')+' of 10,844 districts · '+matches.filter(r=>!r[3]).length+' without a page link')
  $('edList').replaceChildren()
  hitCount=0
  listMore()
}
function records(boro='',query=''){
  show('records')
  replace('#districts')
  $('districtBoro').value=boro
  $('districtQuery').value=query
  $('districtStatus').value=''
  search()
}
$('districtBoro').replaceChildren(new Option('All boroughs',''),...districts.map(x=>new Option(x,x)))
$('edTab').onclick=$('edClear').onclick=()=>records()
$('countySearch').onclick=()=>records(places.get(current.code).borough)
$('districtQuery').oninput=$('districtBoro').onchange=$('districtStatus').onchange=search
$('edNext').onclick=listMore

const q=atlas.queue, shelf=field||atlas
$('eraArea').replaceChildren(...atlas.areas.map(r=>new Option(r.borough+' · '+r.name+' · '+r.code,r.code)))
$('topic').replaceChildren(...q.tracks.map((t,i)=>new Option(t,i)))
q.eras.forEach((era,i)=>{
  const b=btn(era,()=>period(i+1))
  b.id='era'+(i+1)
  $('bookLane').append(b)
})
function period(n){
  epoch=n
  const a=places.get($('eraArea').value)
  const topic=Number($('topic').value)
  const key=a.code+'/E'+pad(epoch)+'/T'+pad(topic+1)
  replace('#history/'+key)
  set('questionKey',a.kind==='sample'?key+' · Open':a.code+' · Additional study window · Open')
  set('eraRoute',q.route[n-1])
  set('eraTask',q.next[topic])
  for(let i=1;i<=10;i++)pressed('era'+i,i===n)
  const lane=$('bookLane'), active=$('era'+n)
  lane.scrollLeft+=active.getBoundingClientRect().left-lane.getBoundingClientRect().left-(lane.clientWidth-active.offsetWidth)/2
  const actions=$('eraActions'), list=$('eraList')
  list.replaceChildren()
  actions.replaceChildren()
  const place=byCode.get(a.code)
  const year=dates[n-7]
  if(!place)actions.append(el('p','Use the full edition to open this study window.','small'))
  if(place&&year){
    const f=place.frames[year]
    actions.append(btn((f.coverage?year+' aerial':year+' gap')+' and 3D',()=>explorer(a.code,year,'orbit')))
  }
  if(place&&[5,6].includes(n)&&early.cases[a.code].inside.some(k=>(early.sheets[k].year<1898?5:6)===n)){
    actions.append(btn('USGS map and 1924',()=>explorer(a.code,1924,'survey')))
  }
  if(n===8)actions.append(btn('1950 district search',()=>records(a.borough)))
  const attached=atlas.cards.filter(r=>r.code===a.code&&(r.group==='coast'?4:8)===n)
  for(const r of attached)actions.append(btn(r.year+' · '+r.title,()=>{groups();pick(r)}))
  const nearby=shelf.archive.filter((r,i)=>atlas.eras[i]===n&&[atlas.boro[a.borough],'NYC'].includes(r.borough))
  const texts=n===1?shelf.landscape.filter(r=>['NYC',atlas.boro[a.borough]].includes(r.area)):[]
  set('eraCaption',a.name+' · '+q.eras[n-1])
  set('eraCount',n===1?'Regional reading only. Historic territories extend across modern borders. Sensitive places are withheld.':
    nearby.length+' regional archive records · '+attached.length+' paired studies here. Dates may indicate a publication or edition. Check each caption before using it.')
  for(const r of texts){
    const item=el('article','')
    item.append(el('div',r.time_scope,'slabel'),el('h3',r.publisher),link(r.inspected_text,r.url),el('p',r.limit))
    list.append(item)
  }
  for(const r of nearby){
    const item=el('article','')
    item.append(el('div',r.date+' · '+(r.code===a.code?'Study area':r.borough==='NYC'?'City context':'Borough context'),'slabel'),
                el('h3',r.title))
    if(r.src){
      const i=new Image()
      i.loading='lazy'
      i.src=src(r.src)
      i.alt=r.observation
      item.append(i)
    }else item.append(el('p','Reference only. No preview.','unverified'))
    item.append(el('p',r.observation),el('p',r.limit,'imprint'),link(r.author||'Source',r.url),el('p',r.rights,'imprint'))
    if(r.license_url)item.append(link('License',r.license_url))
    list.append(item)
  }
  if(!list.childElementCount)list.append(el('p','No regional archive record indexed for this period. The historical question remains open.'))
}
function research(code,n=8,t=0){
  show('research')
  $('eraArea').value=code
  $('topic').value=t
  period(n)
}
$('topic').onchange=$('eraArea').onchange=()=>period(epoch)
$('eraTab').onclick=()=>research(where.area||current.code,epoch,Number($('topic').value))
$('caseEra').onclick=()=>research(current.code,current.group==='county'?8:4)
function route(){
  const [dest,id,year,m]=location.hash.slice(1).split('/')
  const r=atlas.cards.find(x=>x.key===id)
  if(dest==='pair'&&r){
    groups()
    pick(r,dates.map(String).includes(year)?Number(year):r.default,Object.values(views).includes(m)?m:'photo')
  }else if(dest==='districts')records()
  else if(dest==='history'&&places.has(id)&&/^E(0[1-9]|10)$/.test(year)&&/^T(0[1-9]|1[0-2])$/.test(m))research(id,Number(year.slice(1)),Number(m.slice(1))-1)
  else if(byCode.has(dest))show('world')
  else pick(atlas.cards[0])
}
groups()
window.addEventListener('hashchange',route)
route()

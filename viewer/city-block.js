// Sensitivity to the reported construction year. Never changes source records.
export function blockControls(data, $, refresh) {
  if (!data) return null
  const yr=$('startYear'), buttons=['allStarts','noStart','oneStart'], types=['all','omit','only']
  let code, choice='all', focus, zoom=1, origin=[.5,.5], replay
  const clamps=x=>Math.max(.5/zoom,Math.min(1-.5/zoom,x))
  const center=()=>origin.map(clamps)
  const update=()=>{ if ($('stage').dataset.ready==='yes') refresh() }
  const setZoom=level=>{zoom=level;update()}
  for (const z of [1,2,4]) $('z'+z).onclick=()=>setZoom(z)
  $('focusBlock').onclick=()=>{
    origin=data.points[code]||[.5,.5]
    setZoom(4)
  }
  buttons.forEach((id,i)=>$(id).onclick=()=>{choice=types[i];update()})
  yr.onchange=()=>{focus=Number(yr.value);update()}
  const context=$('blockControls')
  document.body.classList.add('blocks')
  if(data.compact)document.body.classList.add('compact')
  $('changes').options[0].textContent='20 close-ups'
  $('changes').setAttribute('aria-label','Jump to a detailed study')
  $('decision').classList.add('small')
  $('wordmark').title='ChronoNYC 4D · Block history'
  if(data.compact&&data.draft)$('wordmark').append(' · Draft')
  const known=()=>[0,1,2].includes(types.indexOf(choice))
  return {
    reset(){
      code=null
      context.hidden=true
      $('zoomTools').hidden=true
      $('detailNote').hidden=true
    },
    restore(parts){
      replay=parts
      code=null
    },
    select(site,date,mode,scope,base,rows){
      if(code!==site.code){
        code=site.code
        zoom=1
        origin=[.5,.5]
        const starts=new Set(rows.map(r=>r[5]).filter(Boolean))
        focus=data.focus[code]
        starts.add(focus)
        choice='all'
        if(replay && replay[0]===code && replay.length===6 && starts.has(Number(replay[5]))){
          choice=replay[4]
          focus=Number(replay[5])
        }
        replay=null
        yr.replaceChildren(...[...starts].sort((a,b)=>a-b).map(y=>new Option(String(y),String(y))))
      }
      const detailed=Boolean(data.notes[code])
      const active=scope==='dated' && (mode==='plan'||mode==='orbit')
      const count=base.filter(r=>r[5]===focus).length
      if(!active||!known())choice='all'
      context.hidden=!active
      $('zoomTools').hidden=!['plan','photo'].includes(mode)
      $('focusBlock').hidden=!data.points[code]
      for(const z of [1,2,4])$('z'+z).setAttribute('aria-pressed',zoom===z)
      yr.value=String(focus)
      buttons.forEach((id,i)=>$(id).setAttribute('aria-pressed',types[i]===choice))
      const test=choice==='all'?base:base.filter(r=>(r[5]===focus)===(choice==='only'))
      $('startCount').textContent=count+' of '+base.length+' records report '+focus+'.'+
        (choice==='all'?'':' Test view · '+test.length+' shown.')
      $('detailNote').hidden=!detailed
      if(detailed){
        $('detailHeading').textContent=date+' · Closer look'
        $('blockText').textContent=data.notes[code][date]
      }
      $('stage').dataset.start=focus
      $('stage').dataset.test=choice
      $('stage').dataset.magnification=['photo','plan'].includes(mode)?zoom:1
      return test
    },
    suffix(){
      return choice==='all'?'':'/'+choice+'/'+focus
    },
    finish(mode,frame){
      if (choice!=='all'){
        $('badge').textContent=(choice==='only'?'Only ':'Omit ')+focus
        $('warning').textContent='Year test only. It does not establish which buildings stood here.'
        if(mode==='orbit'&&$('stage').dataset.volumes==='0')$('help').textContent='0 volumes in this test. Choose All to return to the dated layer.'
      }
      if(mode==='photo'){
        $('help').textContent=zoom===1?'Tap a point to magnify it. Switch dates to compare the same ground.':'Tap to recenter. Outlines keeps the crop. Fit restores the full aerial.'
      }else if(mode==='plan'&&zoom>1){
        $('help').textContent='Tap a footprint to inspect. Use Aerial to recenter. Counts refer to the full window.'
      }
      if(!frame.coverage){
        $('message').textContent=(frame.missing_http?'No imagery · tiles unavailable':'No imagery · transparent tiles')+
          (mode==='orbit'&&$('stage').dataset.volumes==='0'?' · 0 volumes':'')
      }
    },
    transform(ctx,mode){
      if(zoom===1||!['photo','plan'].includes(mode))return
      const [x,y]=center()
      ctx.setTransform(zoom,0,0,zoom,1024*(.5-x*zoom),1024*(.5-y*zoom))
    },
    point(x,y){
      return center().map((o,i)=>o+([x,y][i]-.5)/zoom)
    },
    magnify(x,y){
      origin=this.point(x,y)
      setZoom(zoom===1?2:zoom)
    },
    fit(){
      origin=[.5,.5]
      zoom=1
    }
  }
}

// Off-axis photos and administrative documents stay separate from the north-up scene.
export function blockArchive(block,index,$,link) {
  if(!block)return
  const deck=$('blockSources'),site=$('sourcePlace'),list=$('sourceItem')
  const image=$('archivePicture'),aerial=$('pairedPhoto'),date=$('sourceDate')
  const used=new Map(index.map(r=>[r.code,r]))
  const items=()=>block.archive.filter(r=>r.site===site.value)
  function switchImage() {
    const item=items()[list.selectedIndex]
    image.src='data:image/webp;base64,'+item.src
    image.alt=item.note
    $('archiveReading').textContent=item.note
    $('archiveCredit').replaceChildren(link(item.name,item.url),' · '+item.rights+
      (item.crop?' · Selected detail':' · Reduced scan'))
    $('scanCounter').textContent=(list.selectedIndex+1)+' of '+list.options.length
    $('archiveCaption').textContent=item.date+' · '+item.name
    const y=date.value, study=used.get(site.value)
    aerial.src='data:image/webp;base64,'+study.frames[y].src
    aerial.alt=study.name+' · '+y+' aerial'
    $('archiveArea').textContent=study.name+' · '+y
    $('archiveTiles').replaceChildren(link('NYC OTI'+(y==='1951'?' and NYS DOS':''),block.catalog[y].item),
       ' · ',link('CC BY 4.0','https://creativecommons.org/licenses/by/4.0/'),' · Cropped aerial, north up')
    $('archiveLimit').textContent=site.value==='charlotte_st'?
      'District maps and descriptions can locate an address. The street alignment misses several junctions by more than a lot width. Other sheets give regional context.':
      'Look for the market rows across the basin. The viewing angles and dates differ. Similar roofs cannot establish a lot match.'
    $('toBlock').textContent='Open '+y+' in 3D'
  }
  function refresh() {
    list.replaceChildren(...items().map(r=>new Option(r.name+' · '+r.date,r.name)))
    date.value=site.value==='charlotte_st'?'1951':'1924'
    switchImage()
  }
  $('openSources').hidden=false
  $('openSources').onclick=()=>{
    const code=$('stage').dataset.area
    if(['BK0261','charlotte_st'].includes(code))site.value=code
    refresh()
    deck.showModal()
    deck.scrollTop=0
  }
  site.onchange=refresh
  list.onchange=date.onchange=switchImage
  for(const [id,step] of [['olderRef',-1],['newerRef',1]]){
    $(id).onclick=()=>{
      const n=list.options.length
      list.selectedIndex=(n+list.selectedIndex+step)%n
      switchImage()
    }
  }
  $('toBlock').onclick=()=>{
    deck.close()
    const hash='#'+site.value+'/'+date.value+'/orbit/dated'
    if(location.hash===hash)window.dispatchEvent(new Event('hashchange'))
    else location.hash=hash
    window.scrollTo({top:0,behavior:'instant'})
  }
  $('closeSources').onclick=()=>deck.close()
}

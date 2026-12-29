// The early sheet has no building layer. The divider compares north-up views.
export function earlyMap(study, ctx, $, label, link, refresh) {
  if (!study) return null
  const controls=$('surveyTools'), slider=$('split'), open=$('survey')
  const read=code=>study.cases[code]
  let layer, scene, year, image, context=false
  open.hidden=false
  $('changes').options[0].textContent='14-date studies'
  $('changes').parentElement.classList.add('withSurvey')
  const draw=()=>{
    const w=ctx.canvas.width, cut=Math.round(w*Number(slider.value)/100)
    ctx.setTransform(1,0,0,1,0,0)
    ctx.clearRect(0,0,w,w)
    if(context){
      ctx.drawImage(layer,0,0,w,w)
      ctx.lineWidth=12
      ctx.strokeStyle='#183733'
      ctx.strokeRect(w/4,w/4,w/2,w/2)
      ctx.lineWidth=6
      ctx.strokeStyle='#fffbda'
      ctx.strokeRect(w/4,w/4,w/2,w/2)
    }else{
      if(image)ctx.drawImage(image,0,0,w,w)
      ctx.save()
      ctx.beginPath()
      ctx.rect(0,0,cut,w)
      ctx.clip()
      ctx.drawImage(layer,-w/2,-w/2,2*w,2*w)
      ctx.restore()
      if(cut>0&&cut<w){
        ctx.fillStyle='#14362d'
        ctx.fillRect(cut-6,0,12,w)
        ctx.fillStyle='#fff9ed'
        ctx.fillRect(cut-3,0,6,w)
      }
    }
    const selected=context?'context':slider.value==='100'?'historic':slider.value==='0'?'recent':'divide'
    for(const k of ['context','historic','recent','divide'])$(k).setAttribute('aria-pressed',selected===k)
    slider.disabled=context
    slider.setAttribute('aria-valuetext',context?'Wider map':slider.value+' percent survey map')
    const labels=scene.inside.map(id=>study.sheets[id].year)
    const years=[...new Set(labels)].sort().join(' + ')
    $('epoch').textContent=context?'USGS':cut===0?label(year):years
    $('badge').textContent=context?'Box = aerial extent':!cut?'Aerial only':cut===w?'USGS map':'Aerial · '+label(year)
    $('surveyLabel').textContent=context?'White box marks the comparison area':cut===w?'Map only · '+years:
      cut===0?(image?'Aerial only · ':'No aerial · ')+label(year):
      'Map at left · '+label(year)+(image?' at right':' missing')
    $('stage').dataset.survey=selected
  }
  function choose(value){
    context=value==='context'
    if(!context)slider.value=String(value)
    draw()
  }
  for(const [id,value] of Object.entries({context:'context',historic:100,recent:0,divide:50})){
    $(id).onclick=()=>{if($('stage').dataset.ready==='yes')choose(value)}
  }
  slider.oninput=()=>{context=false;draw()}
  open.onclick=()=>{if($('stage').dataset.ready==='yes'){
    context=false
    slider.value='50'
    refresh()
  }}
  return {
    async load(code){
      const im=new Image()
      im.src='data:image/webp;base64,'+read(code).src
      await im.decode()
      return im
    },
    show(mode,area,date,picture,survey){
      const active=mode==='survey' && area
      controls.hidden=!active
      $('surveyCard').hidden=!active
      open.disabled=!area
      open.setAttribute('aria-pressed',String(Boolean(active)))
      delete $('stage').dataset.survey
      if(!active)return
      layer=survey
      scene=read(area.code)
      image=picture
      year=date
      const refs=$('surveySources')
      refs.replaceChildren()
      for(const key of scene.context){
        const s=study.sheets[key]
        const p=document.createElement('p')
        p.append(link(s.title+' · '+s.year,s.url),' · surveyed '+s.survey+(scene.inside.includes(key)?'':' · context only'))
        refs.append(p)
      }
      $('surveyLimit').textContent=scene.inside.length>1?'Sheet boundary inside the window. Compare each edition separately.':'Map symbols can be tens of metres from their apparent matches.'
      $('surveyNote').textContent=scene.note
      $('help').textContent='Drag the divider below the map. Choose 3D to inspect the selected aerial date.'
      $('pick').textContent='USGS · 1:62,500 · public domain in the US. North up, cropped and reprojected. No building heights are inferred from the map.'
      $('recent').textContent=label(year)
      draw()
    }
  }
}

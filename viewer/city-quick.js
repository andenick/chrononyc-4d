// Keep the first view in 3D and let the map follow the selected window.
import {block, link, navigate} from './city-compare.js'

const $=id=>document.getElementById(id)
const dialog=$('blockSources')
const stage=$('stage')
const open=$('openSources')
$('changes').options[0].textContent='Five boroughs'
$('group').lastElementChild.textContent='Five boroughs'
$('group').setAttribute('aria-label','Borough')
$('wordmark').title='Five boroughs · Private study'
$('survey').after(open)
open.textContent='1950 map'
const close=$('closeSources')
close.onclick=()=>dialog.close()
const title=document.createElement('h2'), image=new Image(), paragraph=document.createElement('p')
const note=document.createElement('p'), credit=document.createElement('div')
const actions=document.createElement('div'), jump=document.createElement('button')
actions.className='bar'
actions.append(jump,close)
credit.className='small'
image.style.cssText='display:block;max-width:100%;width:100%;margin:10px auto'
dialog.replaceChildren(actions,title,image,paragraph,note,credit)
jump.textContent='Compare 1951 aerial'
jump.onclick=()=>{
  dialog.close()
  navigate('#'+stage.dataset.area+'/1951/photo/dated')
}
open.onclick=()=>{
  const r=block.census[$('place').value]
  if(!r || stage.dataset.ready!=='yes')return
  title.textContent=r.title
  image.src='data:image/webp;base64,'+r.src
  image.alt=r.reading
  paragraph.textContent=r.reading
  note.textContent=r.limit
  credit.replaceChildren(link(r.credit,r.url),' · Cropped detail. The census reference year is 1950. Some copies were made later. Compare orientation and scale independently.')
  dialog.showModal()
  dialog.scrollTop=0
}
const hint=document.createElement('p')
hint.className='small'
hint.style.cssText='margin:8px 0 0;line-height:1.45'
$('years').after(hint)
function update(){
  const s=stage.dataset
  if(s.ready!=='yes')return
  hint.textContent=s.picked?$('pick').textContent:
      (s.mode==='orbit'?'Drag to orbit. Pinch to zoom. Tap a building.':'Choose a year or switch to 3D.')+' Model dates need historical review.'
}
new MutationObserver(update).observe(stage,{attributes:true,attributeFilter:['data-ready','data-area','data-year','data-picked','data-mode']})
update()

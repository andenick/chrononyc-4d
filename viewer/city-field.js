// Local collection navigation. A borough assignment never registers an image to a scene.
const el = id => document.getElementById(id)
const node = (type, value, css) => {
  const n = document.createElement(type)
  if (value) n.textContent = value
  if (css) n.className = css
  return n
}
const action = (caption, click) => {
  const btn = node('button', caption)
  btn.onclick = click
  return btn
}
const reference = (text, url) => {
  const a = node('a', text)
  a.href = url
  a.target = '_blank'
  a.rel = 'noopener noreferrer'
  return a
}
const boroughs = {MN:'Manhattan', BX:'Bronx', BK:'Brooklyn', QN:'Queens', SI:'Staten Island', NYC:'Citywide'}
const groups = {survey:'1898 harbor survey', supplement:'Local references', early:'Early maps and views',
  federal:'Early republic', photos:'Illustrated editions', midcentury:'Midcentury', modern:'Later photographs'}
const svg = (tag, attrs) => {
  const v = document.createElementNS('http://www.w3.org/2000/svg', tag)
  for (const [k,val] of Object.entries(attrs)) v.setAttribute(k, val)
  return v
}

export function installField(field, index, go, anomalies) {
  if (!field) return () => {}
  const modal = el('field'), places = new Map(index.map(a => [a.code,a]))
  const input = el('needle'), filter = el('subset'), region = el('where')
  const listing = el('library'), plot = el('boroughPlot'), placeList = el('placeList')
  let current = index[0], view, near = false
  const flagged = r => Object.values(r.frames).some(f => !f.coverage || f.white>=.999 || f.coverage<1)
  // Match the viewer's white-area and line warnings. Missing or blank imagery stays under Image gaps.
  const scans = new Map()
  for (const f of anomalies) {
    if (f.coverage<1 || f.white>=.999 || !(f.white>.08 || f.white_rows || f.white_columns)) continue
    if (!scans.has(f.code)) scans.set(f.code, [])
    scans.get(f.code).push(Number(f.year)===2001?'2001–02':String(f.year))
  }
  const relevant = (x, r) => !!r && (x.code === r.code || (r.code==='SI9591-1' && x.code==='SI9591'))
  const marks = new Map()
  const colors = {'Staten Island':'#96b0a1',Manhattan:'#a0c6a1',Brooklyn:'#e0bc86',Bronx:'#92c8be',Queens:'#e5d7a6'}
  plot.setAttribute('viewBox', '0 0 '+field.w+' '+field.h)
  for (const r of field.shapes) {
    const p = places.get(r.code)
    const path = svg('path', {d:r.path, fill:colors[p.borough], 'fill-rule':'evenodd',
      stroke:'#f7f7ed','stroke-width':4, 'data-code':r.code})
    const title = svg('title',{})
    title.textContent = p.name
    path.append(title)
    path.onclick = () => visit(p.code)
    plot.append(path)
    marks.set(r.code,path)
  }
  const origin = field.shapes[0]
  const first = places.get(origin.code)
  // The atlas uses z13 pixel coordinates. Sample positions refer to the actual tile center.
  const offset = [first.left,first.top].map((t,i) => (t+128)/8-origin.pos[i])
  const point = r => [r.left,r.top].map((v,i) => (v+r.size/2)/2**(r.z-13) - offset[i])
  for (const p of index.filter(r=>r.kind!=='sample')) {
    const [cx,cy] = point(p)
    const m = svg('circle', {cx,cy,r:29,fill:'#9f3e21',stroke:'white','stroke-width':9,'data-code':p.code})
    m.onclick=()=>visit(p.code)
    plot.append(m)
    marks.set(p.code,m)
  }
  const marker = svg('circle',{r:46, stroke:'#122e31', 'stroke-width':14, fill:'none','pointer-events':'none'})
  plot.append(marker)
  function visit(code) {
    modal.close()
    go(code)
  }
  function update(r) {
    current = r
    const matches = field.archive.filter(x=>relevant(x,r))
    const local = el('localSources')
    local.replaceChildren()
    if (matches.length) {
      local.append(action('View '+matches.length+' related '+(matches.length===1?'source':'sources'),()=>open('archive',true)))
      local.append(node('p','These sources cover the wider area. Check each location before matching a building.','small'))
    }
    const pos = r && point(r)
    marker.setAttribute('visibility',pos?'visible':'hidden')
    if (pos) {
      marker.setAttribute('cx',pos[0])
      marker.setAttribute('cy',pos[1])
    }
  }
  function display() {
    const q = input.value.toLocaleLowerCase().trim().split(/\s+/)
    const matches = s => q.every(t=>s.toLocaleLowerCase().includes(t))
    const selected = filter.value, district = region.value
    if (view==='map') {
      const rows = index.filter(p=>(!district || boroughs[district]===p.borough) &&
        matches(p.name+' '+p.borough+' '+p.code) &&
        (selected==='gaps'?flagged(p):selected==='scans'?scans.has(p.code):selected==='empty'?!p.heights&&!p.retired_heights:
         selected==='local'?field.archive.some(x=>relevant(x,p)):selected?selected===p.kind:true))
      const codes=new Set(rows.map(p=>p.code))
      if(district && modal.open){
        const boxes=field.shapes.filter(x=>places.get(x.code).borough===boroughs[district])
          .map(x=>marks.get(x.code).getBBox())
        const left=Math.min(...boxes.map(b=>b.x))-115, top=Math.min(...boxes.map(b=>b.y))-115
        const w=Math.max(...boxes.map(b=>b.x+b.width))+115-left
        const h=Math.max(...boxes.map(b=>b.y+b.height))+115-top
        plot.setAttribute('viewBox',[left,top,w,h].join(' '))
      }else plot.setAttribute('viewBox','0 0 '+field.w+' '+field.h)
      for (const [code,mark] of marks) {
        mark.style.opacity=codes.has(code)?'1':'.17'
        mark.style.pointerEvents=codes.has(code)?'auto':'none'
      }
      placeList.replaceChildren(...rows.map(p=>{
        const btn=action(p.name,()=>visit(p.code))
        btn.dataset.code=p.code
        const warnings = scans.get(p.code)
        btn.append(node('small',p.borough+' · '+(p.kind==='pilot'?'Original area':p.code)+(flagged(p)?' · Image gaps':'')+
          (warnings?' · Scan review '+warnings.join(', '):'')))
        if (p.code===current?.code) btn.setAttribute('aria-current','true')
        return btn
      }))
      placeList.scrollTop=0
      el('found').textContent=rows.length+' of '+index.length+' study windows'
    } else {
      const items = view==='archive' ?
        field.archive.filter(x=>(!district||x.borough===district) &&
          (selected==='near'?relevant(x,current):!selected||selected===x.group) &&
          matches([x.title,x.id,x.code,x.date,x.author,x.observation,x.limit,x.work,boroughs[x.borough]].join(' '))) :
        field.landscape.filter(x=>(!district||x.area.includes(district)) &&
          matches([x.publisher,x.inspected_text,x.time_scope,x.limit].join(' ')))
      el('found').textContent=items.length+(items.length===1?' reference':' references')
      listing.replaceChildren()
      for (const r of items) {
        const item=node('article')
        if(view==='landscape') {
          item.append(node('div',r.area,'over'), node('h3',r.publisher),node('p',r.inspected_text+' · '+r.time_scope),
            node('p',r.limit,'small'),reference('Read source',r.url))
        } else {
          item.dataset.id=r.id
          item.append(node('div',boroughs[r.borough]+' · '+r.date,'over'),node('h3',r.title))
          if (r.src) {
            const im=node('img')
            im.alt=r.title
            im.loading='lazy'
            im.src='data:image/webp;base64,'+r.src
            item.append(im)
          } else item.append(node('p','Preview withheld · Catalog record only','held'))
          item.append(node('p',r.observation),node('p',r.limit,'limit'))
          item.append(node('p',[r.work,r.author,r.contributor].filter(Boolean).join(' · '),'small'))
          item.append(node('p',r.rights+(r.src?' Reduced for private study.':''),'small'))
          item.append(reference('Source',r.url))
          if (r.license_url) item.append('  ·  ',reference('Rights',r.license_url))
          if (r.code) item.append(action('Open related view · '+r.code,()=>visit(r.code)))
        }
        listing.append(item)
      }
    }
    el('noResults').hidden=!!(view==='map'?placeList:listing).childElementCount
  }
  function open(tab, local=false) {
    view=tab
    near=local
    const onMap=view==='map', history=view==='landscape'
    for (const button of modal.querySelectorAll('[data-tab]'))
      button.setAttribute('aria-pressed',String(view===button.dataset.tab))
    input.value=''
    input.placeholder=onMap?'Search places':'Search references'
    el('mapBody').hidden=!onMap
    listing.hidden=onMap
    filter.hidden=history
    const options=onMap?{pilot:'Original areas',island:'Island details',sample:'Planning areas',gaps:'Image gaps',
        scans:'Scan warnings',empty:'No building heights',local:'Local references'}:groups
    filter.replaceChildren(new Option(onMap?'All windows':'All collections',''))
    if (!onMap&&current) filter.add(new Option('Near '+current.name,'near'))
    for (const [key,v] of Object.entries(options))filter.add(new Option(v,key))
    if (near) filter.value='near'
    region.replaceChildren(new Option('All boroughs',''))
    for (const [key,v] of Object.entries(boroughs)) if(!onMap||key!=='NYC') region.add(new Option(v,key))
    el('guide').textContent=onMap?'Choose an area or a list entry. The ring marks the open view. Red dots mark the eight detail windows. Boundaries follow NYC Planning 2020.':
      history?'Regional accounts describe stewardship, landforms and ecology. Specific historical locations require independent dating and community guidance.':
      near?'These records concern the surrounding area. The selected crop may show a different part of it.':
      'Dates can refer to an edition or a capture. A borough credit alone cannot locate an image in the model.'
    display()
    if(!modal.open) modal.showModal()
    modal.scrollTop=0
  }
  for (const button of document.querySelectorAll('[data-tab]'))button.onclick=()=>open(button.dataset.tab)
  input.oninput=display
  filter.onchange=display
  region.onchange=display
  el('closeField').onclick=()=>modal.close()
  el('fieldOpen').hidden=false
  if (field.draft) el('wordmark').append(' · Draft')
  return update
}

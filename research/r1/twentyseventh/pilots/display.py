"""Recheck all the selected single-layer frames with the unsmoothed DEM and normalized crop."""
from r1z_ground import *
base=Path(sys.argv[1])
for kind in ['winter','controls']:
 root=base/kind;full=base/'full'
 r=read(root/'report.json')
 assert r['index']==pin(full/'index.html') and not r['errors']
 for k,e in r['events'].items():assert pin(root/(k+'.jpg'))==e['sha256']
 for k,e in r['events'].items():
  if not e['inspect'] or not e['image']:continue
  area='eastern_pkwy' if k.startswith('BK') else 'charlotte_st'
  g=e['ground']
  prof=read(full/'terrain'/area/'terrain_meta.json')
  u,v=np.meshgrid(*([np.arange(24.5,1000,2)/1024]*2))
  b=prof['enu_rect'];z=height(full,prof['dem_url'],prof['dem_min_rel_m'],prof['dem_max_rel_m'],u,v)*.14
  if g['uDeltaMix']:
   layer,=[r for r in prof['deltas'] if r['edtf_start']<=e['year']<=r['edtf_end']]
   z+=height(full,layer['url'],g['uDeltaMin'],g['uDeltaMax'],u,v)
  pts=np.stack([(u-.5)*(b['east_m']-b['west_m']),z*g['uTerrainExag'],(v-.5)*(b['north_m']-b['south_m']),np.ones_like(v)]).reshape(4,-1)
  for m in ['modelMatrix','viewMatrix','projectionMatrix']:pts=np.array(g[m]).reshape(4,4).T@pts
  X,Y,Z,W=pts;x=.5+.5*X/W;y=.5-.5*Y/W
  keep=(W>0)&(x>.06)&(x<.94)&(y>.30)&(y<.91)
  xx=e['left']+x[keep]*e['width']-.5;yy=e['top']+y[keep]*e['height']-.5
  color=map_coordinates(np.asarray(Image.open(root/(k+'.jpg')).convert('L'),float),(yy,xx),order=1)
  u,v=u.ravel()[keep],v.ravel()[keep]
  layers=read(full/'maps'/area/'maps_manifest.json')['layers']
  def ref(y,flip=False):
   image=np.asarray(Image.open(full/'orthos'/f'{area}_{y}.png').convert('L'),float)
   mat=next(l for l in layers if l['year']==y).get('registration')
   l,t=u*1024-.5,(1-v if flip else v)*1024-.5
   if mat and k!='fallback':
    l,t=np.array(mat['inverse_affine_px'])@np.stack([l,t,np.ones_like(t)])
   return map_coordinates(image,((t+.5)*image.shape[0]/1024-.5,(l+.5)*image.shape[1]/1024-.5),order=1,mode='nearest')
  cor=lambda a: round(np.corrcoef(a,color)[0,1],4)
  print(k,len(u),cor(ref(e['image'])),cor(ref(e['image'],True)),max(cor(ref(year)) for year in YEARS if year!=e['image']))

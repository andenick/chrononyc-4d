"""Distance checks with modern and prior controls. No alignment applied."""
from rails import *


def area_sources(full,folder,tmp):
    results=dict(public=False,accepted=False,pilots={})
    for pilot in read(full/'data/pilots_manifest.json')['pilots']:
        slug=pilot['pilot_slug']
        result=results['pilots'][slug]={}
        data,line,xy,clip,heads=compare(pilot,full,folder,tmp)
        q=read(folder/(slug+'.geojson'))['features']
        projected=lambda g:transform(shape(g),xy)
        roads=union_all([projected(r['geometry']) for r in q if r['properties']['kind']=='roadbed'])
        gap=line.intersection(clip).difference(roads)
        result['gap']=dict(start=line.coords[0],outside=[dict(length=m(seg.length),
            along_track=[m(line.project(Point(x))) for x in [seg.coords[0],seg.coords[-1]]])
            for seg in getattr(gap,'geoms',[gap]) if seg.length>1.e-6])
        # Intersect the existing shader's two bands with endpoint half planes.
        body=heads
        pts=np.asarray(line.coords)
        for start,nxt in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
            along=nxt-start
            along=1500*along/np.linalg.norm(along)
            cross=along[::-1]*[-1,1]
            body=body.intersection(Polygon([start-cross,start+cross,start+along+cross,start+along-cross]))
        result['bounded_core_m2']=dict(removed=m(heads.difference(body).area),area=m(body.area),
                    supported=m(body.intersection(clip).area),roadbed=m(body.intersection(clip).intersection(roads).area))
        result['curb_crossings']=[dict(id=r['properties']['source_id'],kind=r['geometry']['type'],
            intersections=str(projected(r['geometry']).intersection(line)))
            for r in q if r['properties']['kind']=='curb' and projected(r['geometry']).intersects(line)]
        old=HERE.parents[1]/'pilots/input'/(slug+'_curbs.json')
        result['old_curb_sha256']=pin(old)
        result['old_curb_to_axis_m']={k:m(line.distance(projected(g))) for k,g in read(old)['geometry_by_source_id'].items()}
        lamps=full/pilot['streetlights_url']
        def near(entries):
            rank=sorted([(heads.distance(p),name,line.distance(p)) for name,p in entries])
            return dict(n=len(rank),min_gap=m(rank[0][0]),within3m=[dict(id=name,gap=m(d),axis=m(e)) for d,name,e in rank if d<3])
        result['illustrative_lights']=near([(i,Point(o['x'],-o['z'])) for i,o in enumerate(read(lamps))])
        trees=full/pilot['trees_url']
        result['trees']=near([(str(o['properties'].get('tree_id','illustration-'+str(i))),projected(o['geometry'])) for i,o in enumerate(read(trees)['features'])])
        # Read the app's illustrative-tree placement rules separately from WGS84 source XY.
        near_trees=[]
        lon0,lat0=pilot['center_wgs84']
        for i,t in enumerate(read(trees)['features']):
            p=t['properties']
            if p['source'] not in ('olmsted_1874_allee_anchor','parks_historic_anchor','charlotte_gardens_infill_anchor','crotona_park_anchor'):
                continue
            lon,lat=t['geometry']['coordinates']
            tree=Point((lon-lon0)*111320*np.cos(np.deg2rad(lat0)),(lat-lat0)*110540)
            if tree.distance(body)>3:
                continue
            near_trees.append(dict(index=i,source=p['source'],start=p.get('model_start',p['planted_era']),
                         axis=m(line.distance(tree)),head_gap=m(tree.distance(body)),
                         trunk_radius=m(.34*np.clip(p['dbh_cm']/42,.55,1.45))))
        result['near_illustration_render']=near_trees
        gcp=ROOT/'data/curated/aerial_gcps.json'
        result['pins']={p.name:pin(p) for p in (lamps,trees,gcp)}
        points=read(gcp)[slug]
        positions=xy(np.array([p['wgs84'] for p in points]))
        separation=np.array([line.distance(Point(p)) for p in positions])
        nearest=list(dict.fromkeys(points[i]['curb_id'] for i in np.argsort(separation)))[:3]
        result['nearest3']=nearest
        result['nearest3_distance_m']=[m(min(d for p,d in zip(points,separation) if p['curb_id']==key)) for key in nearest]
        hold=np.array([p['curb_id'] in nearest for p in points])
        ortho=read(full/pilot['maps_manifest_url'])
        for year in (1924,1951):
            source=np.array([p['px_'+str(year)] for p in points])
            source=np.column_stack([source,np.ones(len(source))])
            fit,_,rank,_=np.linalg.lstsq(source[~hold],positions[~hold],rcond=None)
            assert rank==3
            delta=source[hold]@fit-positions[hold]
            rms=m(np.sqrt(np.sum(delta**2)/hold.sum()))
            # Compare the inverse provided for sampling, inverting only the existing 2D affine for positioning.
            app=next(r for r in ortho['layers'] if r['year']==year)['registration']
            inv=np.linalg.inv(np.vstack([app['inverse_affine_px'],[0,0,1]]))
            applied=route_xy((source@inv.T)[:,:2],data['rect'])
            dist=np.linalg.norm(applied-positions,axis=1)
            result[str(year)]=dict(n=len(points),held=int(hold.sum()),held_rmse=rms,
                    held_max=m(np.linalg.norm(delta,axis=1).max()),displayed_fit_max=m(max(dist)),
                    displayed_fit_rmse=m(np.sqrt(np.mean(dist**2))),published_loo=app['leave_one_out_rmse_m'])
        scene=read(full/'review'/slug/'scene.json')
        west,south,east,north=scene['box']
        for year in ('1924','2024'):
            img=full/scene['images'][year]['path']
            assert pin(img)==scene['images'][year]['sha256']
            a=Image.open(img).convert('RGB')
            p=(np.array(line.coords)-[west,north])/[east-west,south-north]*a.size
            center=p[5 if slug=='charlotte_st' else 0].round().astype(int)
            crop=tuple(np.tile(center,2)+[-300,-165,300,165])
            original=a.crop(crop)
            d=ImageDraw.Draw(a)
            d.line(list(map(tuple,p)),fill=(247,140,20),width=2)
            montage=Image.new('RGB',(1200,330))
            montage.paste(original)
            montage.paste(a.crop(crop),(600,0))
            montage.save(tmp/(slug+'-'+year+'.jpg'),quality=96)
    return results


if __name__=='__main__':
    print(json.dumps(area_sources(*map(Path,sys.argv[1:])),indent=2))

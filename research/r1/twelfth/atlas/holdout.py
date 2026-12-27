"""Challenge 41 Union Square West on independent elevation returns. No registration fit."""
from fronts import ROOT, get_returns, sha256, dist, json, np, shapely, Path, sys
from shapely.ops import split


def stats(x):
    return dict(n=len(x), mae=round(float(np.abs(x).mean()),3),
                median=round(float(np.median(x)),3),
                p95=round(float(np.sort(abs(x))[int(np.ceil(.95*len(x)))-1]),3),
                within_2m=round(float((abs(x)<=2).mean()),4))


def run(path, evidence, previous):
    scene = json.loads(path.read_bytes())
    assert sha256(path.read_bytes()).hexdigest()==json.loads((ROOT/'results.json').read_bytes())['scene']
    records = {row['bin']:row for row in scene['records'] if row.get('bin')}
    outcomes = {}
    for survey in ('returns.json','check_returns.json'):
        filenames = []
        for row in json.loads((ROOT/survey).read_bytes()):
            f = (previous if row['cache']=='r1h' else evidence)/row['id']
            assert sha256(f.read_bytes()).hexdigest()==row['sha256']
            filenames.append(f)
        x,y,z,cls,ret=get_returns(filenames).T
        x-=scene['extent'][0]-scene['box'][0]
        y-=scene['extent'][1]-scene['box'][1]
        checks={}
        for info in json.loads((ROOT/'results.json').read_bytes())['rows'][-2:]:
            record=records[info['bin']]
            poly=shapely.Polygon(record['parts'][0][0])
            a,b=info['endpoints']
            width=dist(a,b)
            mid=np.mean([a,b],axis=0)
            ux,uy=(np.array(b)-a)/width
            along=ux*(x-mid[0])+uy*(y-mid[1])
            depth=uy*(mid[0]-x)+ux*(y-mid[1])
            ground=z[(cls==2)&(depth<=-2)&(depth>=-12)&(abs(along)<width/2+2)]
            datum=float(np.median(ground))
            z0=z-datum
            first=(ret==1)&((cls==1)|(cls==6))
            inset=shapely.contains_xy(poly.buffer(-1.5),x,y)
            inside=shapely.contains_xy(poly,x,y)
            front=depth<53
            height=record['height']
            study=np.where(front,42.6,height) if info['no']==41 else np.full_like(depth,height)
            result={'ground_n':len(ground),'median_ground':round(datum,3)}
            for name,region in [('entire',inside),('inset',inset),('edge',inside&~inset),
                                ('front',inset&front),('rear',inset&~front)]:
                good=first&region
                if not good.any():continue
                result[name]={'baseline':stats(height-z0[good]),'study':stats(study[good]-z0[good])}
            if survey=='returns.json' and info['no']==41:
                result['depth_bands']=[]
                for lower in range(0,62,2):
                    window=first&inside&(depth>=lower)&(depth<lower+2)&(abs(along)<width/4)
                    if window.any():
                        result['depth_bands'].append([lower,int(window.sum()),*np.round(np.percentile(z0[window],[10,50,90]),2).tolist()])
            checks[info['bin']]=result
        outcomes[survey]=checks
    challenge=outcomes['check_returns.json']['1016089']
    passed=(challenge['front']['study']['n']>=100 and challenge['rear']['study']['n']>=30 and
            challenge['inset']['study']['mae']<.5*challenge['inset']['baseline']['mae'])
    output=dict(public=False,accepted=False,historical=False,study_screen=passed,observations=outcomes)
    if passed:
        normal=np.array([-uy,ux])
        segment=shapely.LineString([mid+53*normal+s*np.array([ux,uy]) for s in [-100,100]])
        parts=sorted(split(poly,segment).geoms,key=lambda p:p.centroid.distance(shapely.Point(mid)))
        assert len(parts)==2 and abs(sum(p.area for p in parts)-poly.area)<1e-6
        output['split']=dict(bin='1016089',uid=record['id'],pieces=[
            dict(parts=[[list(map(list,p.exterior.coords))]],height=h)
            for p,h in zip(parts,[42.6,height])],
            note='41 Union Square West · Modern study only. A lower street front and taller rear fit separate elevation returns. Setback, rooftop details and earlier form remain unverified.')
    return output


if __name__=='__main__':
    print(json.dumps(run(*map(Path,sys.argv[1:])),indent=2,ensure_ascii=False))

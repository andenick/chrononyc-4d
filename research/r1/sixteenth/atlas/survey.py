"""Separate phase screen, no adjustment or geometry generation."""
from screen import *
import laspy


def sample(x):
    return dict(n=len(x),z=np.quantile(x,[.1,.5,.9]).round(3).tolist() if len(x)>=10 else None)


def run(scratch):
    files = read(HERE/'receipts.json')
    pins = {}
    for meta in files:
        path = scratch/meta['cache']/meta['key']
        assert digest(path)==meta.get('local_sha256',meta['sha256']),path
        if meta.get("site")!="queens":
            pins[meta["key"]] = path
    s = read(scratch/'r1o/b/pack/review/union_square/scene.json')
    row, = [r for r in s['records'] if r.get('bin') == BANK]
    off = np.subtract(s['extent'][:2],s['box'][:2])
    polygon = sh.Polygon(row['parts'][0][0])
    corners = np.array(polygon.exterior.coords)
    u = corners[2]-corners[0]
    u /= np.linalg.norm(u)
    start = (corners@u).min()
    result = {}
    for layer,expected in [('4920',18),('9306',23)]:
        points = []
        for k, path in pins.items():
            if k.startswith('L'+layer+'_'):
                cloud = laspy.read(path)
                x,y = cloud.x-off[0],cloud.y-off[1]
                keep = (np.asarray(cloud.withheld)==0) & sh.contains_xy(polygon.buffer(8), x,y)
                points.append(np.column_stack([x,y,cloud.z,cloud.return_number,cloud.classification])[keep])
        assert len(points)==expected
        x,y,z,ret,cls = np.vstack(points).T
        ground = z[(cls==2) & ~sh.contains_xy(polygon,x,y)]
        assert len(ground)>=10
        h = z - np.median(ground)
        ok = np.isin(cls,[1,6]) & (ret==1) & sh.contains_xy(polygon.buffer(-1.5),x,y)
        along = x*u[0]+y*u[1]-start
        step = 125*.3048
        main = sample(h[ok & (along<step-1.5)])
        far = sample(h[ok & (along>step+1.5)])
        result[layer] = dict(grade=sample(ground), all=sample(h[ok]), west=main, east=far,
            difference_m=round(main['z'][1]-far['z'][1],3) if main['z'] and far['z'] else None)
        inland = (x-corners[9,0])*(-u[1])+(y-corners[9,1])*u[0]
        for k,cond in [('front',inland<52*.3048-1.5),('rear',inland>52*.3048+1.5)]:
            hs = h[ok & (along>step+1.5) & cond]
            result[layer][k] = dict(**sample(hs), below10=int(np.sum(hs<10)))
    return result


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2))

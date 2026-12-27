"""Independent survey challenge for the revised ground-plane cameras."""
from survey import *


def challenge(scratch, cameras):
    results = {}
    for slug in (Q, M):
        scene = read(scratch/'r1o/b/pack/review'/slug/'scene.json')
        origin = np.subtract(scene['extent'][:2], scene['box'][:2])
        sites = dict(cameras[slug]['buildings'])
        if slug == M:
            sites['east_15_side'] = cameras['east_15_side']
        for layer in ['4920', '9306']:
            data = []
            for f in read(HERE/'receipts.json'):
                if not f['key'].startswith('L'+layer+'_'):
                    continue
                if f.get('site','bank') not in ('both','queens' if slug==Q else 'bank'):
                    continue
                node = scratch/f['cache']/f['key']
                assert digest(node)==f['sha256']
                cloud = laspy.read(node)
                x,y = cloud.x-origin[0],cloud.y-origin[1]
                keep = (np.asarray(cloud.withheld)==0) & np.isin(cloud.classification, range(1,7))
                keep &= (abs(x-(10 if slug==Q else 60))<60) & (abs(y-(0 if slug==Q else -55))<60)
                data.append(np.column_stack((x,y,cloud.z,cloud.classification))[keep])
            x,y,z,cls = np.vstack(data).T
            for key,r in sites.items():
                camera = (r.get('reframed') or r['alternatives'])[0]
                eye = np.asarray(camera['eye'])
                delta = np.asarray(r['face_mid'])-eye
                length = np.linalg.norm(delta)
                a,b = delta/length
                dx,dy = x-eye[0],y-eye[1]
                ground = z[(cls==2) & (dx*dx+dy*dy<=16)]
                grade = sample(ground)
                assert grade['n']>=10
                t,u = dx*a+dy*b,dy*a-dx*b
                h = z-np.median(ground)
                tube = (t>=0) & (t<=length-1) & (abs(u)<=.75)
                risk = tube & (cls!=2) & (h>=1.05) & (h<=2.25)
                results.setdefault(key,{})[layer] = dict(grade=grade, sampled=int(tube.sum()),
                    near=int((risk & (t<3)).sum()), far=int((risk & (t>=3)).sum()),
                    first_m=round(float(t[risk].min()),2) if risk.any() else None)
    return results


if __name__=='__main__':
    base = Path(sys.argv[1])
    app = {s:measure(base,s) for s in (Q,M)}
    app['east_15_side'] = measure(base,M,True)['buildings'][BANK]
    print(json.dumps(challenge(base,app),indent=2))

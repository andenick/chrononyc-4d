"""Compare declared diagnostic inputs against independent first-hit color and depth."""
from camera import *
import cv2
from collections import Counter
cv2.setNumThreads(1)
K=np.ones((3,3),np.uint8)


def get_rgb(f,pin):
    b=f.read_bytes()
    if sha(b)!=pin:raise ValueError('Changed image')
    image=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_UNCHANGED)
    assert image.dtype==np.uint8 and image.shape[:2]==(H,W)
    if image.shape[2]==4:assert (image[:,:,3]==255).all()
    return unpack(image[:,:,2::-1])


def edge(image):
    f=image.astype(np.float32)
    return cv2.dilate(f,K)-cv2.erode(f,K)


def stats(delta):
    if not len(delta):return None
    return dict(n=int(delta.size),abs_sum=int(delta.sum()),over_2=int((delta>2).sum()),
        over_10=int((delta>10).sum()),over_50=int((delta>50).sum()),over_1000=int((delta>1000).sum()),
        p50=int(np.percentile(delta,50,method='higher')),p95=int(np.percentile(delta,95,method='higher')),
        p99=int(np.percentile(delta,99,method='higher')),maximum=int(delta.max()))


def overlap(a,b):
    either=int((a|b).sum())
    return round(float((a&b).sum()/either),8) if either else 1.


def offset(a):
    out=np.zeros_like(a)
    out[:,4:]=a[:,:-4]
    return out


def reverse(a):
    return (a>>16)|(a&0xff00)|((a&255)<<16)


def neighborhood(ids,depth,mm,common):
    delta=np.abs(depth-mm)
    y,x=np.nonzero(common&(delta>50))
    best=delta[y,x].copy()
    for i in (-1,0,1):
        for j in (-1,0,1):
            yi,xi=np.clip(y+i,0,H-1),np.clip(x+j,0,W-1)
            ok=ids[yi,xi]==ids[y,x]
            best[ok]=np.minimum(best[ok],np.abs(mm[y,x]-depth[yi,xi])[ok])
    large=delta[y,x]>1000
    return dict(no_close=int((best>50).sum()),no_close_large=int(((best>50)&large).sum()),
                max_best=int(best.max(initial=0)),max_best_large=int(best[large].max(initial=0)))


def measurements(ids,depth,got,mm,labels):
    if set(np.unique(got))-{0,*labels}:raise ValueError('Unknown ID')
    if not np.array_equal(mm==0,got==0):raise ValueError('Depth holes')
    mismatch=ids!=got
    rim=edge(ids)!=0
    common=(ids>0)&~mismatch
    core=(ids>0)&~rim&(edge(depth)<=1000)
    inside=core&common
    delta=np.abs(depth-mm)
    error=stats(delta[common])
    interior=stats(delta[inside])
    residual=delta*common
    py,px=np.unravel_index(residual.argmax(),residual.shape)
    worst=[int(px),int(py),int(depth[py,px]),int(mm[py,px])] if residual.max() else None
    left=int(np.count_nonzero(mismatch&~rim))
    subjects={}
    all_ok=left==0
    shift=offset(got)
    for code,bn in labels.items():
        a,b=ids==code,got==code
        iou=overlap(a,b)
        subjects[bn]=dict(expected=int(a.sum()),actual=int(b.sum()),iou=iou,
              shifted=overlap(a,shift==code))
        if a.any()!=b.any() or (max(a.sum(),b.sum())>=256 and iou<.995):all_ok=False
    agreement=round(float(inside.sum()/max(1,core.sum())),8) if core.any() else None
    primary=bool((not ids.any() and not got.any()) or
                 (agreement and agreement>=.99 and error and error['p95']<=50))
    stricter=bool(not ids.any() and not got.any() or
                  (interior and interior['p99']<=2 and interior['maximum']<=10))
    negative=None
    if inside.any():
        negative=dict(shift_errors=int(np.count_nonzero((shift!=ids)&core)),
            reversed_id_errors=int(np.count_nonzero((reverse(got)!=ids)&core)),
            reversed_depth_errors=int(np.count_nonzero((np.abs(reverse(mm)-depth)>50)&inside)),
            added_250_p95=int(np.percentile(np.abs(mm[inside]+250-depth[inside]),95,method='higher')))
    return dict(subjects=subjects,wrong_id=int(mismatch.sum()),wrong_id_interior=left,
        neighbors=neighborhood(ids,depth,mm,common),core=int(core.sum()),core_id_accuracy=agreement,common_mm=error,stable_mm=interior,
        worst_xy_expected_actual=worst,negative=negative,agenda_pass=primary,id_pass=all_ok,
        strict_depth_pass=stricter,whole_foreground=int((ids>0).sum()))


def reject(fn,*args):
    try:fn(*args)
    except ValueError:return True
    return False


def inspect(root,folder,out,version="a"):
    out.mkdir(exist_ok=True,parents=True)
    manifest=folder.parent/'run.json'
    expected=agenda(root,str(version)!="a")
    inputs={k:sha((HERE/(k+'.json')).read_bytes()) for k in ('design','contract','preflight')}
    inputs['sensitivity']=sha((HERE/'sensitivity.json').read_bytes())
    if str(version)!='a':inputs['wide']=sha((HERE/'wide.json').read_bytes())
    report=dict(public=False,accepted=False,inputs=inputs,frames={},negative={})
    if manifest.exists():
        audit=read(manifest)
        assert not audit['errors']
        report['audit']=sha(manifest.read_bytes())
        assert sha((folder.parent/'pack/index.html').read_bytes())==audit['app']
        if 'app' in audit:report['app']=audit['app']
    report['scene_check']={}
    for area in SLUGS:
        rel=Path('review')/area/'scene.json'
        staged=folder.parent/'pack'/rel
        orig=read(root/rel)
        live=read(staged)
        extra=live.pop('surveyRoof',None)
        assert live==orig
        for bn in PLAN['subjects'][area]:
            info,_=load(root,area,bn)
            if info['path']:
                assert sha((folder.parent/'pack'/info['path']).read_bytes())==info['source_hash']
        report['scene_check'][area]=dict(staged=sha(staged.read_bytes()),extra_survey=bool(extra))
    cache={}
    seen=set()
    for f in sorted(folder.glob('*.json')):
        q=read(f)
        assert 'area' in q and not q.get('study')
        if manifest.exists():assert sha(f.read_bytes())==audit['frames'][f.stem]
        name=f.stem
        key=q['area'],q['date'],q['key']
        assert key not in seen
        seen.add(key)
        shapes,labels,missing=objects(root,q)
        delta,matrix,origin_error=camera_check(root,q)
        assert not missing and q['stable']==3 and sum(n>0 for n in q['pixels'].values())<=q['calls']<=len(q['rows'])
        for item in ('id','depth','color'):
            assert sha((folder/(name+'-'+item+'.png')).read_bytes())==q['sha256'][item]
        if shapes and q['area'] not in report['negative']:
            wrong={**q,'rows':[dict(r,code=r['code']^0x010101) for r in q['rows']]}
            report['negative'][q['area']]=dict(early=reject(objects,root,dict(q,date='1874-07-01')),
                wrong_color=reject(camera_check,root,wrong),
                wrong_file=reject(objects,root,dict(q,rows=[dict(q['rows'][0],path='bad.glb')])))
        signature=json.dumps({k:q[k] for k in ('eye','target','width','up','hfov','rows')},sort_keys=True)
        stored=(signature,q['sha256']['id'],q['sha256']['depth'])
        if stored not in cache:
            got=get_rgb(folder/(name+'-id.png'),q['sha256']['id'])
            mm=get_rgb(folder/(name+'-depth.png'),q['sha256']['depth'])
            ids,depth=render(q,shapes,NEAR,FAR)
            calc=measurements(ids,depth,got,mm,labels)
            assert q['pixels']=={k:v['actual'] for k,v in calc['subjects'].items()}
            cache[stored]=calc
        calc=cache[stored]
        report['frames'][name]=dict(frame_hash=sha(f.read_bytes()),eye_target_delta_m=float(delta),
            max_matrix_error=matrix,camera_pass=bool(delta<=.001 and matrix is not None and matrix<1e-8),
            origin_error_m=origin_error,border=q['border'],**calc)
    if manifest.exists():
        report['survey_excluded']=sum('-survey-' in k for k in audit['frames'])
        assert set(report['frames'])=={k for k in audit['frames'] if '-survey-' not in k}
    report['missing']=[list(k) for k in sorted(set(expected)-seen)]
    report['unique_geometry_and_result']=len(cache)
    assert report['frames']
    print('Frames',len(seen),'unique',len(cache),'missing',len(report['missing']))
    summarize(report)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')


def summarize(report):
    frames=list(report['frames'].values())
    a=report['summary']={key:sum(r[key] for r in frames) for key in ('whole_foreground','wrong_id',
         'wrong_id_interior','core','camera_pass','agenda_pass','id_pass','strict_depth_pass')}
    a.update(frames=len(frames),empty=sum(r['whole_foreground']==0 for r in frames),
             clipped=sum(r['border']>0 for r in frames),
             matrix_delta=max(r['max_matrix_error'] for r in frames),pose_delta=max(r['eye_target_delta_m'] for r in frames),
             min_iou=min(s['iou'] for r in frames for s in r['subjects'].values()))
    for label in ('common_mm','stable_mm'):
        dist=[r[label] for r in frames if r[label]]
        a[label]={key:sum(m[key] for m in dist) for key in ('n','abs_sum','over_2','over_10','over_50','over_1000')}
        a[label].update({key:max(m[key] for m in dist) for key in ('p50','p95','p99','maximum')})
    print(json.dumps(a,indent=2))
    for k,r in report['frames'].items():
        if not all(r[t] for t in ('camera_pass','agenda_pass','id_pass')):print(k,r['common_mm'],r['subjects'])


if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))

"""Evaluate saved browser passes against frozen independent R1Q predictions."""
from collections import Counter
from scipy.spatial.transform import Rotation
from context import *

def check(b,why):
    if not b:raise ValueError(why)


def compare_metadata(expected,data,rows):
    for k in ('key','date','area','up','hfov'):
        check(data[k]==expected[k],'Changed camera field '+k)
    err=max(math.dist(data[k],expected[k]) for k in ('eye','target'))
    check(math.isfinite(err) and err<1e-6,'Changed camera')
    a,rotation=basis(expected)
    w=rotation*[1,1,-1]
    matrix=np.eye(4)
    matrix[:3,:3]=w.T
    matrix[:3,-1]=-w.T@a
    n,f=.1,2000
    t=1/math.tan(math.radians(27.5))
    projection=np.array([[t,0,0,0],[0,t*W/H,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
    errors={}
    for k,m in [('matrix',matrix),('projection',projection)]:
        if k in data:errors[k]=float(np.max(np.abs(np.array(data[k]).reshape(4,4).T-m)))
    if 'quaternion' in data:
        errors['quaternion']=float(np.max(np.abs(Rotation.from_quat(data['quaternion']).as_matrix()-w)))
    check(all(np.isfinite(v) and v<1e-8 for v in errors.values()),'Matrix error')
    if 'rows' in data:
        codes=set()
        for item in data['rows']:
            code=item['code']
            check(type(code) is int and code in rows and code not in codes,'Unexpected record')
            check(item['id']==rows[code]['id'] and (item.get('bin') or '')==(rows[code].get('bin') or ''),'Wrong BIN or record')
            codes.add(code)
        check(codes==set(rows),'Skipped record')
    return dict(pose_err=err,matrices=errors,records='rows' in data)


def scores(ids,mm,observed,z,rows,targets):
    check(np.array_equal(observed==0,z==0),'Depth and ID disagree on background')
    check(set(np.unique(observed))<={0,*rows},'Unknown ID')
    check(np.all((z==0)|((z>=100)&(z<=2000000))),'Depth outside range')
    same=(ids==observed)&(ids>0)
    fault=ids!=observed
    edge_id=edge(ids)>0
    interior=(ids!=0)&~edge_id
    stable=interior&(edge(mm)<=1000)
    diff=np.abs(mm-z)
    common=stats(diff[same])
    stable_mm=stats(diff[same&stable])
    accuracy=float((same&interior).sum()/interior.sum()) if interior.any() else None
    both_empty=not ids.any() and not observed.any()
    project=both_empty or bool(accuracy and accuracy>=.99 and common and common['p95']<=50)
    precision=both_empty or bool(stable_mm and stable_mm['p99']<=2 and stable_mm['maximum']<=10)
    summary=dict(common_mm=common,stable_mm=stable_mm,interior_accuracy=accuracy,
        different=int(fault.sum()),interior_errors=int((fault&~edge_id).sum()),
        project=project,precision=precision,items={},tiny=[],big_fail=[],presence_diff=[])
    support=set(int(k) for k in np.unique(ids) if k)|set(int(k) for k in np.unique(observed) if k)|set(map(int,targets))
    for code in sorted(support):
        k=str(code)
        predicted=ids==code
        actual=observed==code
        npred,ngot=int(predicted.sum()),int(actual.sum())
        result=summary['items'][k]=dict(bin=rows[code].get('bin'),expected=npred,browser=ngot,iou=overlap(predicted,actual))
        if max(npred,ngot)>=256:
            if result['iou']<.995:summary['big_fail'].append(code)
        elif max(npred,ngot)>0:summary['tiny'].append(code)
        if bool(npred)!=bool(ngot):summary['presence_diff'].append(code)
        if k in targets:
            local=predicted&interior
            ac=float(np.count_nonzero(local&actual)/local.sum()) if local.any() else None
            delta=stats(diff[predicted&actual])
            result.update(common_mm=delta,accuracy=ac,project=(not npred and not ngot) or
                bool(ac and ac>=.99 and delta and delta['p95']<=50))
    summary['project']=project and all(summary['items'][k]['project'] for k in targets)
    worst=diff*same
    if worst.any():
        y,x=np.unravel_index(worst.argmax(),worst.shape)
        summary['worst_xy_code_expected_actual']=list(map(int,[x,y,ids[y,x],mm[y,x],z[y,x]]))
    summary['center4']=observed[239:241,359:361].ravel().tolist()
    summary['negative']=dict(shift=int((offset(observed)!=ids).sum()),
        bias_p95=int(np.percentile(np.abs(z[same]+250-mm[same]),95,method='higher')) if same.any() else None)
    return summary


def reject(func,*args):
    try:func(*args)
    except ValueError:return True
    return False


def checkframe(folder,cache,name,data,frame):
    q=frame['input']
    rows={k:r for k,r in data.items() if eligible(r,q['date'])}
    f=folder/(name+'.json')
    capture=read(f)
    metadata=compare_metadata(q,capture,rows)
    check(metadata['records'],'No admitted record manifest')
    check(capture['stable']==3,'Unstable frame')
    invalid=[*capture['rows']]
    invalid[0]=dict(invalid[0],bin='not-the-original')
    check(reject(compare_metadata,q,dict(capture,rows=invalid),rows),'Wrong-BIN control')
    check(reject(compare_metadata,q,dict(capture,date='2023-12-31'),rows),'Wrong-date control')
    with np.load(cache/(name+'.npz'),allow_pickle=False) as a:
        ids,mm=a['ids'],a['mm']
    check(sha(ids.tobytes())==frame['ids'] and sha(mm.tobytes())==frame['depth'],'Reference rays changed')
    verify=lambda k:get_rgb(folder/(name+'-'+k+'.png'),capture['sha256'][k])
    observed,z=verify('id'),verify('depth')
    verify('color')
    clean,trace=verify('map'),verify('trace')
    check(np.any(clean!=trace),'No trace overlay')
    eye=np.array(q['eye'][:2])
    aim=np.array(q['target'][:2])
    center=(eye+aim)/2
    width=max(94,math.ceil(3.6*np.linalg.norm(aim-eye)))
    check(np.allclose(capture['box'],[*center,width],atol=1e-7,rtol=0),'Wrong map bounds')
    markers=[]
    for point in [eye,aim]:
        u,v=np.floor((point-center)*[W/width,-W/width]+[W/2,H/2]).astype(int)
        check(0<=u<W and 0<=v<H and trace[v,u]==0xffffff,'Missing map marker')
        markers.append([int(u),int(v)])
    metadata['markers']=markers
    labels,counts=np.unique(observed,return_counts=True)
    check(capture['counts']=={str(k):int(n) for k,n in zip(labels,counts)},'Wrong ID count')
    check(capture['calls']==1,'Unexpected draw count')
    t=frame['prediction']
    result=scores(ids,mm,observed,z,rows,t['targets'])
    check(capture['center']==observed[240,360],'Readback center differs from ID image')
    check([r['code'] for r in capture['inside']]==t['clearance']['inside'],'Inside declaration disagrees')
    if 'bin' in q:
        focus=[k for k,r in rows.items() if r.get('bin')==q['bin']]
        check(len(focus)<=1 and capture['focus']==(focus[0] if focus else 0),'Wrong highlighted record')
    result.update(capture=sha(f.read_bytes()),metadata=metadata,focus=capture['focus'],center=capture['center'],
                  center_depth_mm=int(z[240,360]),predicted_center_depth_mm=int(mm[240,360]))
    # At a 720 x 480 viewport, there is no exactly centered sample.
    result['center4_predicted']=ids[239:241,359:361].ravel().tolist()
    result['axis_code']=t['axis'][0][1] if t['axis'] else 0
    result['axis_bin']=rows.get(result['axis_code'],{}).get('bin')
    result['inside_bins']=[rows[c].get('bin') for c in t['clearance']['inside']]
    return result


def verify(folder,cache,dest):
    source=HERE/'predictions.json'
    predictions=read(source)
    check(predictions['design']==sha((HERE/'design.json').read_bytes()),'Wrong design hash')
    reference=predictions['frames']
    check(len(reference)==52,'Wrong station count')
    check(set(f.stem for f in folder.glob('*.json'))==set(reference),'Wrong frame names')
    run=folder.parent/'run.json'
    app=sha((folder.parent/'pack/index.html').read_bytes())
    audit=read(run)
    check(not audit['errors'] and app==audit['app'],'Failed run')
    frames={}
    for name,v in reference.items():
        data=records(folder.parent/'pack',v['input']['area'])
        item=frames[name]=checkframe(folder,cache,name,data,v)
        check(audit['frames'][name]==item['capture'],'Wrong capture hash')
    report=dict(public=False,accepted=False,reference=sha(source.read_bytes()),app=app,
                manifest=sha(run.read_bytes()),frames=frames)
    report['summary']=summarize(frames)
    print(json.dumps(report['summary'],indent=2))
    dest.write_text(json.dumps(report,indent=2)+'\n')


def summarize(frames):
    result=dict(count=len(frames))
    for label in ('project','precision'):
        result[label+'_failures']=[k for k,r in frames.items() if not r[label]]
    for label in ('big_fail','presence_diff','tiny'):
        result[label]=sum(len(r[label]) for r in frames.values())
    for label in ('different','interior_errors'):
        result[label]=sum(r[label] for r in frames.values())
    result['minimum_interior_accuracy']=min(r['interior_accuracy'] for r in frames.values()
                                   if r['interior_accuracy'] is not None)
    result['center4_misses']=[k for k,r in frames.items() if r['center4']!=r['center4_predicted']]
    result['axis_misses']=[k for k,r in frames.items() if r['axis_code'] not in r['center4']]
    result['negative_no_shift']=[k for k,r in frames.items() if not r['negative']['shift']]
    result['negative_bias_under_200']=[k for k,r in frames.items() if (r['negative']['bias_p95'] or 0)<200]
    for key in ('common_mm','stable_mm'):
        samples=[r[key] for r in frames.values() if r[key]]
        result[key]={k:sum(r[k] for r in samples) for k in ('n','abs_sum','over_2','over_10','over_50','over_1000')}
        result[key].update({k:max(r[k] for r in samples) for k in ('maximum','p95','p99')})
    return result


if __name__=='__main__':verify(*map(Path,sys.argv[1:]))

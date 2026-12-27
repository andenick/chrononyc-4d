"""Native WebGL canvases, offline loopback only. Does not call viewer code or inject scene data."""
from argparse import ArgumentParser
import base64
from models import *
from harness import browser


def projection(raw,q,tilted):
    # World positions on a transverse test grid, specified in the nominal camera basis.
    eye,axes=basis(q,tilted)
    center=np.array(q['target'])
    if tilted:center[2]=q['studyZ']
    distance=np.linalg.norm(center-eye)
    expected=math.tan(math.radians(27.5))
    f=480/expected
    out=np.array([[x,y] for x in (80,480,880) for y in (60,320,580)])
    local=np.column_stack([(out[:,0]-480)/f,(320-out[:,1])/f,np.ones(len(out))])*distance
    control=eye+local@axes.T
    world=np.asarray(raw['world']).reshape(4,4).T
    projection=np.asarray(raw['projection']).reshape(4,4).T
    def error(m):
        points=projection@np.linalg.inv(m)@np.column_stack([control,np.ones(len(control))]).T
        assert (points[3]>0).all()
        uv=np.column_stack([480+480*points[0]/points[3],320-320*points[1]/points[3]])
        return float(np.linalg.norm(uv-out,axis=1).max())
    perturbed=world.copy()
    perturbed[:3,3]+=axes[:,0]*.5
    near=projection[2,3]/(projection[2,2]-1)
    far=projection[2,3]/(projection[2,2]+1)
    assert math.isclose(near,.1) and math.isclose(far,2000,abs_tol=.001)
    assert np.allclose(raw['eye'],eye) and np.allclose(raw['target'],center)
    return dict(max_px=error(world),half_metre_px=error(perturbed))


def compare(mask,truth):
    def iou(m):
        total=(m|truth).sum()
        return float((m&truth).sum()/total) if total else 1.
    # The one-pixel tolerance is diagnostic only. Report the raw overlap.
    kernel=np.ones((3,3),np.uint8)
    def count(x,y):
        return int((x&~cv2.dilate(y.astype(np.uint8),kernel).astype(bool)).sum())
    return dict(predicted=int(truth.sum()),observed=int(mask.sum()),iou=iou(mask),
                disagreement=int((mask^truth).sum()),interior=count(truth,mask)+count(mask,truth),
                shifted_iou=iou(np.roll(mask,4,axis=1)))


def collect(p,info,mode):
    expected=dict(bin=info['bin'],date=info['date'],view=info['view'],mask=mode!='color',solo=mode=='solo')
    p.wait_for_function("""want=>{
      const dialog=document.querySelector('#street'),el=document.querySelector('#street-model');
      if(dialog?.dataset.state!=='ready'||!el?.dataset.pose)return false;
      const got=JSON.parse(el.dataset.pose);
      return Object.keys(want).every(k=>got[k]===want[k]);
    }""",arg=expected,timeout=20000)
    raw,encoded=p.locator('#street-model').evaluate("""c=>[JSON.parse(c.dataset.pose),c.toDataURL()]""")
    assert all(raw[k]==v for k,v in expected.items())
    pixels=cv2.imdecode(np.frombuffer(base64.b64decode(encoded.split(',')[1]),np.uint8),cv2.IMREAD_COLOR)
    assert pixels.shape==(640,960,3)
    return raw,pixels


def check(p,url,root,images,out,receipt,slug,trials,color=False,version='b'):
    src=root/'review'/slug/'scene.json'
    scene=read(src)
    assert not scene['street']['accepted'] and not scene['street']['public']
    result=receipt['areas'][slug]=dict(scene=digest(src),trials={})
    p.goto(url+slug+'&street=1')
    p.wait_for_selector('#street[data-state="ready"]')
    for case,t in trials:
        for sel,val in [('#s-subject',t['bin']),('#s-date',t['date']),('#s-view',t['view'])]:
            if p.input_value(sel)!=val:
                p.select_option(sel,value=val)
        if color:
            p.uncheck('#s-solo')
            p.uncheck('#s-mask')
            raw,color_image=collect(p,t,'color')
            assert raw['present']==t['available']
            assert cv2.imwrite(str(out/(case+'-color.png')),color_image)
        if not p.is_checked('#s-mask'):p.check('#s-mask')
        q=view_pose(slug,t['bin'],t['view'],version)
        stats={}
        for mode in ('all','solo'):
            p.set_checked('#s-solo',mode=='solo')
            raw,pixels=collect(p,t,mode)
            expected=images/(case+'-'+mode+'.png')
            assert digest(expected)==t[mode]['sha256']
            truth=cv2.imread(str(expected),cv2.IMREAD_GRAYSCALE)>127
            observed=pixels[:,:,1]>127
            assert np.array_equal(pixels[:,:,0],pixels[:,:,1]) and np.array_equal(pixels[:,:,0],pixels[:,:,2])
            delta=compare(observed,truth)
            delta.update(projection(raw,q,t['view'] in ('study','recipeTilt')))
            delta['present']=raw['present']
            image=out/expected.name
            assert cv2.imwrite(str(image),pixels[:,:,1])
            delta['digest']=digest(image)
            delta['passed']=bool(delta['iou']>=.99 and delta['max_px']<=1 and delta['half_metre_px']>1
                and raw['present']==t['available'] and (t['available'] or not delta['observed']))
            stats[mode]=delta
            if not delta['passed']:print('FAILED',case,mode,delta,flush=True)
        result['trials'][case]=stats
        (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(slug,len(result['trials']),'pairs done',flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ['app','images','out']:parser.add_argument(name,type=Path)
    parser.add_argument('--version',default='b',choices=['a','b','c'])
    parser.add_argument('--color',action='store_true')
    parser.add_argument('--quick',action='store_true')
    args=parser.parse_args()
    predictions=read(args.images/'predictions.json')
    assert predictions==read(HERE/dict(a='predictions-a.json',b='predictions.json',c='predictions-c.json')[args.version])
    with browser(args.app,args.out) as (p,url,report):
        for slug in C:
            jobs=[(k,t) for k,t in predictions['trials'].items() if t['slug']==slug and
                  (not args.quick or t['date']==NOW and t['view']=='study')]
            check(p,url,args.app,args.images,args.out,report,slug,jobs,args.color,args.version)
    assert all(m['passed'] for a in report['areas'].values() for t in a['trials'].values() for m in t.values())

"""Measure the effect and reversion of the optional geometry variations."""
from validate import *


def capture(p,case,folder,ref,revised):
    p.wait_for_function("""want=>{let el=document.querySelector('#street-model');
      if(!el.dataset.pose)return false;let got=JSON.parse(el.dataset.pose);
      return got.revised===want&&got.mask===false&&got.view==='archive'&&!got.solo}""",arg=revised)
    raw,pixels=collect(p,ref,'color')
    assert raw['revised']==revised
    output=folder/(case+'.png')
    cv2.imwrite(str(output),pixels)
    return pixels,digest(output)


def test(p,url,root,out,slug,bn,date,bad_date,version):
    d=read(root/'review'/slug/'scene.json')
    case=next(c for c in d['street']['cases'] if c['bin']==bn)
    uid0=case['uid']
    base=model(root,d,date,{})
    data={**d,'records':[]}
    for r in d['records']:
        if 'split' in case and r['id']==case['split']['uid']:
            data['records'].extend([{**r,**piece,'id':r['id']+'-'+str(i)} for i,piece in enumerate(case['split']['pieces'])])
        elif 'variant' in case and r['id']==uid0:
            data['records'].append({**r,'studies':[dict(year=1905,**case['variant'])]})
        else:data['records'].append(r)
    changed=model(root,data,date,{})
    pose=view_pose(slug,bn,'archive',version)
    ref={'bin':bn,'date':date,'view':'archive'}
    p.goto(url+slug+'&street=1')
    p.wait_for_selector('#street[data-state="ready"]')
    p.select_option('#s-subject',bn)
    p.select_option('#s-date',date)
    p.select_option('#s-view','archive')
    before,sha0=capture(p,bn+'-before',out,ref,False)
    p.check('#s-revision')
    after,sha1=capture(p,bn+'-after',out,ref,True)
    p.check('#s-mask')
    raw,m=collect(p,ref,'all')
    assert raw['revised'] and p.is_disabled('#s-solo')==('split' in case)
    expected=project(SimpleNamespace(model=changed,d=data),pose,False,960)[1]
    predicted=project(SimpleNamespace(model=base,d=d),pose,False,960)[1]
    check=compare(m[:,:,1]>127,expected)
    p.uncheck('#s-mask')
    p.uncheck('#s-revision')
    reverted,sha2=capture(p,bn+'-reverted',out,ref,False)
    p.check('#s-revision')
    p.select_option('#s-date',bad_date)
    p.wait_for_selector('#street[data-state="ready"]')
    assert not p.is_checked('#s-revision') and not p.is_visible('#s-choice')
    delta=np.max(np.abs(after.astype(int)-before),axis=2)
    result=dict(bin=bn,scene=digest(root/'review'/slug/'scene.json'),date=date,excluded=bad_date,
                color_digests=[sha0,sha1,sha2],change_8=int((delta>8).sum()),change_total=int((delta>0).sum()),
                mask_check=check,predicted_mask_change=int((predicted^expected).sum()),reverted=sha2==sha0)
    print(result,flush=True)
    return result


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    version=sys.argv[3] if len(sys.argv)>3 else 'b'
    with browser(root,out) as (p,url,report):
        for slug,bn,date,bad in [('eastern_pkwy','3347227','1905-06-15','1892-10-21'),
                                  ('union_square','1078701',NOW,'1910-06-15')]:
            report['areas'][slug]=test(p,url,root,out,slug,bn,date,bad,version)
            (out/'variants.json').write_text(json.dumps(report,indent=2)+'\n')

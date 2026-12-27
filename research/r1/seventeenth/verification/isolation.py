"""Compare A to the next baseline and independently test four 2024 Queens isolated subject passes."""
from score import *

BINS={'eye45':'4009053','eye225':'4008898','north31':'4009053','south31':'4008898'}
MODES=('id','depth','color','map','trace')


def load_pair(folder,manifest,key):
    file=folder/(key+'.json')
    check(sha(file.read_bytes())==manifest[key],'Metadata changed')
    frame=read(file)
    for mode in MODES:
        path=folder/(key+'-'+mode+'.png')
        check(sha(path.read_bytes())==frame['sha256'][mode],'Image changed')
    return frame


def values(folder,name,mode,frame):
    return get_rgb(folder/(name+'-'+mode+'.png'),frame['sha256'][mode])


def isolate(reference,folder,dest):
    a,b=map(lambda path:read(path/'run.json'),(reference,folder))
    before=read(HERE/'a.json')
    check(sha((reference/'run.json').read_bytes())==before['manifest'],'Different initial build')
    check(a['app']==before['app'] and not b['errors'],'Wrong input or failed run')
    check(sha((folder/'pack/index.html').read_bytes())==b['app'],'New app mismatch')
    check(set(a['frames'])==set(b['frames']) and len(b['frames'])==52,'Changed baseline membership')
    ref=read(HERE/'predictions.json')['frames']
    changed={k:[] for k in MODES}
    controls={}
    fitted={}
    result=dict(public=False,accepted=False,old_app=a['app'],app=b['app'],
        audit=sha((folder/'run.json').read_bytes()),compared=len(b['frames']),changed=changed,studies=controls,fitted=fitted)
    for name in b['frames']:
        old=load_pair(reference/'frames',a['frames'],name)
        baseline=load_pair(folder/'frames',b['frames'],name)
        check(not baseline['alternative'],'Baseline has alternate study enabled')
        check(baseline['stable']==3,'Unstable image')
        for k in ('area','key','date','center','inside','focus','rows','eye','target','up','hfov','counts'):
            check(old[k]==baseline[k],name+' changed '+k)
        for mode in MODES:
            if old['sha256'][mode]!=baseline['sha256'][mode]:changed[mode].append(name)
        q=ref[name]['input']
        data=records(folder/'pack',q['area'])
        # B can expand its aerial, but must preserve the station, include
        # the entire footprint with 3 m margins, and hold framing over time.
        bn=q.get('bin') or (BINS[q['key']] if q['area']=='astoria_33_31' else SUBJECTS[q['area']][0])
        row,=[r for r in data.values() if r.get('bin')==bn]
        points=np.array([p for poly in row['parts'] for ring in poly for p in ring])
        cx,cy,width=baseline['box']
        margin=np.min([width/2-np.max(np.abs(points[:,0]-cx)),width/3-np.max(np.abs(points[:,1]-cy))])
        check(margin>=3 and baseline['box'][:2]==old['box'][:2] and width>=old['box'][2],'Aerial fit')
        station=SHORT[q['area']]+'-'+q['key']
        fit=dict(before=old['box'][2],after=width,min_margin_m=round(float(margin),6))
        check(fitted.setdefault(station,fit)==fit,'Aerial framing drift')
        trace=values(folder/'frames',name,'trace',baseline)
        for xyz in (q['eye'],q['target']):
            i,j=np.floor((np.array(xyz[:2])-[cx,cy])*[720/width,-720/width]+[360,240]).astype(int)
            check(trace[j,i]==0xffffff,'Absent station marker')
        if not name.startswith('qn-2024-07-01-'):continue
        study=load_pair(folder/'studies',b['studies'],name)
        bn=BINS[q['key']]
        check(study['alternative']==bn and study['stable']==3,'Wrong alternative')
        rows={k:r for k,r in data.items() if r.get('bin')==bn and eligible(r,q['date'])}
        code,=rows
        meta=compare_metadata(q,study,rows)
        check(meta['records'] and study['focus']==code and not study['inside'],'Wrong Queens record')
        solo,mm=render(q,shapes(rows))
        targets=ref[name]['prediction']['targets']
        check(np.count_nonzero(solo)==targets[str(code)]['alone'],'Isolated proxy changed')
        ids=values(folder/'studies',name,'id',study)
        z=values(folder/'studies',name,'depth',study)
        full=values(folder/'frames',name,'id',baseline)
        full_depth=values(folder/'frames',name,'depth',baseline)
        check(np.count_nonzero(ids)==study['counts'][str(code)] and study['center']==ids[240,360],'Study ID mismatch')
        check(np.array_equal(solo>0,solo==code),'Unexpected CPU record')
        check(study['box']==baseline['box'] and study['sha256']['map']==baseline['sha256']['map'],'Study map changed')
        added=(ids==code)&(full!=code)
        same=(ids==code)&(full==code)
        removed=(ids!=code)&(full==code)
        metric=scores(solo,mm,ids,z,rows,{str(code)})
        metric.update(bin=bn,code=code,metadata=meta,full_center=baseline['center'],isolated_center=study['center'],
            center_prediction=int(solo[240,360]),inside_full=[s['bin'] for s in baseline['inside']],
            full_target=int((full==code).sum()),gained=int(added.sum()),lost=int(removed.sum()),
            from_bins=dict(Counter(data[k].get('bin') or data[k]['id'] if k else 'background' for k in full[added])),
            common_depth_differences=int(np.count_nonzero(same&(z!=full_depth))),
            exposed_closer_than_blocker=int(np.count_nonzero(added&(z<full_depth))),
            sha256=study['sha256'])
        controls[name]=metric
    check(len(fitted)==13 and not changed['id'] and not changed['depth'],'Baseline regression')
    check(len(controls)==len(BINS),'Missing isolation controls')
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print('Changed baseline frames by mode',changed)
    for name,r in controls.items():
        print(name,r['project'],r['precision'],r['items'][str(r['code'])],
             {k:r[k] for k in ('full_target','gained','lost','from_bins','common_depth_differences',
                'full_center','isolated_center','center_prediction','exposed_closer_than_blocker')})

if __name__=='__main__':isolate(*map(Path,sys.argv[1:]))

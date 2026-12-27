"""Score selection, held states, damping paths and displaced terrain."""
from r1an_resize import PLAN, read, camera, pin, validate_passes, edges, HELD, Path, sys, np, Image, json


def check_pick(events,baseline):
    picked=events['picked']
    back,clean=events['retained'],events['clean']
    for e in (picked,back,clean):
        expected='bldg_bx_b2966_2010281' if e is not clean else ''
        if (e['selected']!=expected or e['inspector'].partition('Category')[0]!=expected or bool(e['badge'])!=bool(expected)
                or expected not in e['badge'] or e['year']!=2026):
            raise ValueError('Wrong highlight or inspector')
    for e,key in [(back,'click'),(clean,'no-click')]:
        if (e['sha256']!=baseline['checks'][key]['sha256'] or
            e['inventory']['attached']!=events['base']['inventory']['attached'] or
            camera(e)!=camera(events['base'])):
            raise ValueError('Return drift')
    if picked['focus']!='subject-clear' or not clean['visible'] or clean['focus']!='bldg_bx_b2939_2009865':
        raise ValueError('Keyboard path')
    if back['sha256']==clean['sha256']:
        raise ValueError('Missing selection difference')


def ground_check(events):
    base=events['reverse']
    validate_passes([events['reverse'+s] for s in ('','-coded','-isolated','-repeat')])
    if base['sha256']!=events['reverse-repeat']['sha256']:
        raise ValueError('Unstable source pixels')
    for k,h in zip(('low','reverse','high'),(-.25,0,.25)):
        alt=events[k+'-coded']
        if (camera(base)!=camera(alt) or alt['ground']['uOffsetQA']!=h or alt['uid']!=base['uid']
            or not alt['hits'] or alt['inventory']!=base['inventory']):
            raise ValueError('Wrong diagnostic view')


def evaluate(site,folder,baseline):
    doc=read(folder/'report.json')
    if not doc['passed'] or doc['errors'] or doc['index']!=pin(site/'index.html'):
        raise ValueError('Unfinished scene')
    results={}
    remaining=dict(doc['events'])
    for v in PLAN['views']:
        if v['area']!=doc['area']:continue
        code=v['uid'].split('_')[-1]
        names='base reverse reverse-coded reverse-isolated reverse-repeat low-coded high-coded held open explicit fallback phone orbit manual early return'.split()
        if code=='2010282':names+=['picked','retained','clean']
        def file(k,suffix):
            return folder/(code+'-'+k+suffix)
        def rgb(k):
            with Image.open(file(k,'.png')) as im:
                return np.asarray(im.convert('RGB'))
        events={k:remaining.pop(code+'-'+k) for k in names}
        for k,e in events.items():
            if (e['uid']!=v['uid'] or e['image']!=1996 or e['idle']!='yes'
                or e['sha256']!=pin(file(k,'.png')) or len(e['draws'])!=3 or max(e['draws'])>=250
                or ('page' in e and (e['page']!=pin(file(k,'.jpg')) or e['coverage']['failed'] or e['coverage']['rootFailed']))):
                raise ValueError((code,k))
        if code=='2010282':check_pick(events,baseline)
        ground_check(events)
        held,opened,explicit,fallback,early=(events[k] for k in ('held','open','explicit','fallback','early'))
        if (not held['held'] or not held['other'] or held['year']!=HELD[code]
            or v['uid'] in held['inventory']['attached'] or v['uid'] not in opened['inventory']['attached']
            or opened['held'] or opened['other'] or opened['year']!=HELD[code]+1
            or camera(opened)!=camera(explicit) or opened['sha256']!=explicit['sha256']
            or fallback['focus']!=('bldg_bx_b2939_2009865' if code=='2010282' else 'era-slider')
            or early['focus']!='era-slider' or not fallback['visible'] or not early['visible']):
            raise ValueError('Hold or focus '+code)
        path=np.array(events['orbit']['damping'])
        if (path.shape!=(104,16) or not np.isfinite(path).all()
            or camera(events['manual'])==camera(events['phone'])
            or camera(events['return'])!=camera(events['base'])
            or events['base']['sha256']!=events['return']['sha256']):
            raise ValueError('Manual orbit or return '+code)
        isolated=rgb('reverse-isolated')
        raw=rgb('reverse')
        bands=[edges(raw,isolated,rgb(k+'-coded')) for k in ('low','reverse','high')]
        delta=np.abs(np.diff(path,axis=0)).max(axis=1)
        out=results[code]=dict(bands=bands,peak=max(max(e['draws']) for e in events.values()),
            dampingChanges=int((delta>0).sum()),first=float(delta[0]),last=float(delta[-1]),
            baseLoaded=len(events['base']['inventory']['loaded']),returnedLoaded=len(events['return']['inventory']['loaded']),
            fallback=fallback['focus'])
        if code=='2010282':
            out['changed']=int((rgb('retained')!=rgb('clean')).any(axis=2).sum())
            if out['changed']!=baseline['changed']:raise ValueError('Changed highlight area')
    if remaining or not results:
        raise ValueError('Event set')
    return results


if __name__=='__main__':
    site,folder,reference=map(Path,sys.argv[1:])
    print(json.dumps(evaluate(site,folder,read(reference)),indent=2))

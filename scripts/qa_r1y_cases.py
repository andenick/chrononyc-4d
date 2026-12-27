"""Exercise the old date filter and the separate inspection sheet on private local builds."""
from qa_r1j_link import Host, ThreadingHTTPServer, Thread, partial, ready, change, digest, sync_playwright, shutil, Path, json, ROOT
import csv,sys

study=ROOT/'research/r1/twentyfifth'
cohort=json.loads((study/'design.json').read_bytes())['freeze']


class Probe(Host):
    def copyfile(self,src,dst):
        try:
            super().copyfile(src,dst)
        except (BrokenPipeError,ConnectionResetError):
            if not self.path.endswith('.webp') or not self.server.corrupting:raise
            print('Cancelled companion image during corruption test',self.path)


def cases():
    with (study.parent/'twentyfourth/verification/revised.csv').open() as f:
        return [r for r in csv.DictReader(f) if r['route']=='primary' and not r['review']]


def prior(p,slug,rows,out,results,server):
    assert not p.locator('#open-unresolved').count()
    p.select_option('#layer','outline')
    ready(p)
    p.click('[data-year="1996"]')
    change(p,'1996-07-01')
    for i,row in enumerate(rows):
        p.select_option('#choices',row['uid'])
        ready(p)
        selected=p.get_attribute('#review-scene','data-selection')
        assert selected=='withheld' and p.get_attribute('#review-scene','data-selected-id')==row['uid']
        results['items'][row['uid']]=dict(selection=selected,detail=p.inner_text('#record'))
        if i==0:
            p.eval_on_selector('#record','e=>e.scrollIntoView({block:"center"})')
            p.screenshot(path=out/(slug+'.jpg'),quality=90)


def inspect_cases(p,slug,rows,out,results,server):
    pin=json.loads((study/'intersections.json').read_bytes())
    def ready_sheet():
        p.wait_for_selector('#unresolved[open][data-state=ready]')
    def capture(name):
        p.screenshot(path=out/(name+'.jpg'),quality=91)
    p.select_option('#layer','outline')
    ready(p)
    change(p,'1996-07-01')
    p.select_option('#choices',rows[-1]['uid'])
    ready(p)
    p.click('#open-unresolved')
    ready_sheet()
    assert p.input_value('#u-site')==rows[-1]['uid']
    assert p.locator('#u-site option').count()==len(rows)
    p.click('#u-next')
    assert p.input_value('#u-site')==rows[0]['uid']
    for i,row in enumerate(rows):
        uid=row['uid']
        case=pin[uid]
        other=case['overlaps'][0]['id'] if case['overlaps'] else None
        p.select_option('#u-site',uid)
        assert p.get_attribute('#unresolved','data-uid')==uid
        assert bool(other)==p.is_enabled('[data-trace=current]')
        assert uid in p.inner_text('#u-id') and case['reason'] in p.inner_text('#u-why')
        rec=results['items'][uid]=dict(label=p.inner_text('#u-label'),why=p.inner_text('#u-why'),
            entry=p.inner_text('#u-entry'),note=p.inner_text('#u-note'),match=p.inner_text('#u-match'),files={})
        assert bool(rec['entry'])==uid.startswith('ipkp-')
        if other:assert 'combined area' in rec['match'] and 'null' not in rec['match']
        if results['stage'] in ('revised','z'):
            assert ('Outside this frame' in rec['match'])==bool(case['outside'])
            assert ('Next ·' in rec['match'])==(len(case['overlaps'])>1 and case['overlaps'][1]['share']>=.1)
            if 'mckim_columns' in uid:
                assert 'LP-00902' not in p.inner_text('#u-id') and 'Disputed landmark' in p.inner_text('#u-id')
        modes=['clean','held']+(['current'] if other else [])
        alt=None
        if results['stage']=='z':
            if len(case['overlaps'])>1 and case['overlaps'][1]['share']>=.1:
                alt=case['overlaps'][1]['id']
                modes.append('alternate')
            assert p.is_visible('#u-second')==bool(alt)
            if alt:
                assert '2026' in p.inner_text('#u-second')
                assert alt in p.inner_text('#u-id')
        for mode in modes:
            p.click(f'button[data-trace={mode}]')
            assert p.get_attribute('#unresolved','data-trace')==mode
            info=p.eval_on_selector_all('#u-grid canvas',"""async cs=>Promise.all(cs.map(async c=>{
                const ctx=c.getContext('2d'),bytes=ctx.getImageData(0,0,432,432).data;
                const hash=await crypto.subtle.digest('SHA-256',bytes);
                const {left,top,width,height}=c.getBoundingClientRect();
                return {pin:Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join(''),
                   left,top,width,height,frame:JSON.parse(c.dataset.frame)}
            }))""")
            assert len({v['pin'] for v in info})==4
            for year,d in zip([1924,1951,1996,2024],info,strict=True):
                f=d['frame']
                assert f['id']==uid and f['year']==year
                assert f['trace']==dict(clean=None,held=uid,current=other,alternate=alt)[mode]
                x,y,X,Y=case['extent']
                assert max(abs(f['width']-(X-x)),abs(f['cx']-(x+X)/2),abs(f['cy']-(y+Y)/2))<1e-6
                assert 0<=d['top'] and d['top']+d['height']<=1000 and abs(d['width']-d['height'])<1
            name=slug+'-'+str(i+1).zfill(2)+'-'+mode
            rec['files'][mode]=dict(file=name+'.jpg',panels=info)
            capture(name)
        p.click('button[data-trace=clean]')
        assert p.eval_on_selector_all('#u-grid canvas',"""async cs=>Promise.all(cs.map(async c=>{
            const bytes=c.getContext('2d').getImageData(0,0,432,432).data;
            const hash=await crypto.subtle.digest('SHA-256',bytes);
            return Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('')
        }))""")==[v['pin'] for v in rec['files']['clean']['panels']]
    p.keyboard.press('Escape')
    assert not p.is_visible('#unresolved')
    assert p.input_value('#choices')==rows[-1]['uid'] and p.input_value('#study-date')=='1996-07-01'
    assert p.get_attribute('#review-scene','data-selection')=='withheld'
    p.goto(p.url+'&reader=1')
    p.wait_for_selector('#m-map[data-state=ready]')
    p.set_viewport_size(dict(width=390,height=844))
    p.click('#open-unresolved')
    ready_sheet()
    p.click('button[data-trace=held]')
    for w in (390,320,768):
        p.set_viewport_size(dict(width=w,height=844))
        p.eval_on_selector('#unresolved','e=>e.scrollTop=0')
        assert p.eval_on_selector('#unresolved','e=>e.scrollWidth<=e.clientWidth')
        capture(slug+'-mobile-'+str(w))
    p.click('#u-close')
    p.set_viewport_size(dict(width=1376,height=1000))
    server.corrupting=True
    p.route('**/1951.webp',lambda r:r.fulfill(body=b'wrong image',content_type='image/webp'))
    p.click('#open-unresolved')
    p.wait_for_selector('#unresolved[data-state=error]')
    assert p.eval_on_selector_all('#u-grid canvas',"cs=>cs.every(c=>!c.getContext('2d').getImageData(0,0,432,432).data.some(v=>v))")
    capture(slug+'-failure')
    assert p.eval_on_selector_all('#u-grid canvas','cs=>cs.every(c=>!c.dataset.frame)')
    server.corrupting=False
    p.unroute('**/1951.webp')
    p.click('#u-retry')
    ready_sheet()
    p.click('#u-close')



def run(root,out,mode):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Probe,directory=root)) as server,sync_playwright() as pw:
        server.corrupting=False
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        results=dict(index=digest((root/'index.html').read_bytes()),stage=mode,browser=b.version,errors=errors,items={})
        try:
            for slug,n in cohort.items():
                p=b.new_page(viewport=dict(width=1376,height=1000))
                p.set_default_timeout(60000)
                p.on('console',lambda e:errors.append(e.text[:300]) if e.type=='error' else None)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith((url,'data:','blob:')) else None)
                p.goto(url+'?review='+slug)
                ready(p)
                rows=[r for r in cases() if r['area']==slug]
                assert len(rows)==n
                (prior if mode=='before' else inspect_cases)(p,slug,rows,out,results,server)
                assert not errors,errors
                print(slug,n,flush=True)
                p.close()
        finally:
            results['frames']={f.name:digest(f.read_bytes()) for f in out.glob('*.jpg')}
            (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
            b.close()
            server.shutdown()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

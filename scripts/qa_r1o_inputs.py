"""Local R1O replay in Chromium. Explicit 2D and automatic recovery without WebGL 2."""
from contextlib import contextmanager
from statistics import median
from qa_r1j_link import Host, ThreadingHTTPServer, partial
from qa_r1o_reader import (ArgumentParser, Path, Thread, view, digest, json, server, sync_playwright,
                            ORDER, shutil, tap, DESIGN)


@contextmanager
def localhost(coded):
    pin=digest((coded/'manifest.json').read_bytes())
    with server(coded,pin) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        try:
            yield f'http://127.0.0.1:{http.server_port}/'
        finally:
            http.shutdown()


def page(browser,report,width=390):
    p=browser.new_page(viewport={'width':width,'height':844},has_touch=True)
    p.set_default_timeout(12000)
    errors=report['errors']
    p.on('console',lambda e:errors.append(e.text[:150]) if e.type=='error' else None)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith(('http://127.0.0.1:','file:','data:','blob:')) or 'materials_ktx2_2k' in r.url else None)
    return p


def ready(p):
    p.wait_for_selector('#m-map[data-state=ready]')


def layout(p):
    return p.evaluate("""()=>{
        const clipped=[...document.querySelectorAll('#reader :is(button,a,select,input,summary)')].filter(e=>{
            const r=e.getBoundingClientRect();
            return r.width && (r.height<44 || r.width<44 || r.left<0 || r.right>innerWidth+1);
        });
        return [document.documentElement.scrollWidth-innerWidth,clipped.map(e=>e.id||e.textContent.slice(0,20))];
    }""")


def live(p):
    return p.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(performance.now()))))")


def trial(browser,url,area,report,n):
    p=page(browser,report)
    session=p.context.new_cdp_session(p)
    session.send('Network.enable')
    session.send('Network.emulateNetworkConditions',dict(offline=False,latency=80,downloadThroughput=2500000,uploadThroughput=2500000))
    for label in ('cold','warm'):
        p.goto(url+'?review='+area)
        ready(p)
        selectable=live(p)
        p.tap('#m-station')
        elapsed=live(p)
        assert DESIGN['controls'][area][0] in p.inner_text('#m-record')
        entries=p.evaluate("""()=>['navigation','resource'].flatMap(type=>performance.getEntriesByType(type)
            .map(r=>[r.name.split('/').at(-1),r.transferSize,r.encodedBodySize]))""")
        assert len(entries)==3 and not any('Wurts' in e[0] for e in entries),entries
        report['perf'].append(dict(area=area,run=n,mode=label,ms=round(selectable),selection_ms=round(elapsed),
                                   bytes=sum(e[1] for e in entries),resources=entries))
    p.close()


def inspect(browser,url,root,out,report):
    p=page(browser,report)
    p.goto(url+'?review=union_square')
    ready(p)
    p.click('#m-plate summary')
    p.wait_for_selector('#m-plate img:visible')
    assert p.eval_on_selector('#m-plate img','e=>[e.naturalWidth,e.naturalHeight]')==[2820,3808]
    p.screenshot(path=out/'plate-mobile.jpg',full_page=True,quality=94)
    for w,h in [(320,720),(390,844),(768,1024),(1440,920),(844,390)]:
        p.set_viewport_size({'width':w,'height':h})
        live(p)
        p.locator('#m-plate img').scroll_into_view_if_needed()
        report['sizes'][w]=layout(p)
        p.screenshot(path=out/f'size-{w}.jpg',quality=91)
    p.set_viewport_size({'width':1440,'height':920})
    p.click('#m-map')
    p.keyboard.press('Home')
    old=view(p)
    p.keyboard.press('+')
    p.keyboard.press('ArrowLeft')
    assert view(p)['s']>old['s'] and view(p)['x']<old['x']
    p.keyboard.press('Home')
    assert view(p)['x']==old['x']
    p.fill('#m-search','1017788')
    assert p.locator('#m-index option').count()==2
    p.select_option('#m-index',index=1)
    assert not view(p)['visible']
    p.click('#m-years [value="1951"]')
    p.click('#m-years [value="1996"]')
    p.click('#m-years [value="1947"]')
    ready(p)
    assert view(p)['year']==1947
    p.route('**/union_square/2024.webp',lambda route:route.fulfill(path=root/'pack/review/charlotte_st/2024.webp'),times=1)
    p.click('#m-years [value="2024"]')
    p.wait_for_selector('#m-map[data-state=error]')
    assert not view(p)['visible']
    assert p.evaluate("""()=>{const c=document.querySelector('#m-map');
        return !c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(x=>x)}""")
    p.screenshot(path=out/'wrong-image.jpg')
    p.click('#m-retry')
    ready(p)
    assert view(p)['visible']
    p.screenshot(path=out/'recovered.jpg')
    p.close()

    p=page(browser,report)
    p.goto(url+'?reader=1&review=charlotte_st')
    ready(p)
    p.tap('#m-station')
    s=view(p)['s']
    box=p.locator('#m-map').bounding_box()
    cx,cy=box['x']+box['width']/2,box['y']+box['height']/2
    session=p.context.new_cdp_session(p)
    def fingers(action,distance):
        session.send('Input.dispatchTouchEvent',{'type':action,'touchPoints':[
            {'x':cx+i*distance,'y':cy,'id':i+1} for i in (-1,1)] if distance else []})
    fingers('touchStart',40)
    fingers('touchMove',50)
    fingers('touchMove',60)
    fingers('touchEnd',0)
    picked=tap(p,52.53,72.06)
    assert view(p)['s']>s and picked.endswith('2009865'),(s,view(p))
    p.screenshot(path=out/'pinch.jpg')
    p.select_option('#m-area','astoria_33_31')
    p.wait_for_url('**/*review=astoria_33_31')
    ready(p)
    p.tap('#m-station')
    p.tap('#m-years [value="2024"]')
    ready(p)
    p.screenshot(path=out/'queens.jpg',full_page=True)
    p.close()
    # Managed Chromium denies file navigation. Serve only the standalone
    # folder for this run. No external asset path can supply a missing image.
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root/'standalone')) as http,localhost(root/'full') as host:
        Thread(target=http.serve_forever,daemon=True).start()
        try:
            for label,route in [('standalone',f'http://127.0.0.1:{http.server_port}/Explore.html#union_square'),('full',host)]:
                p=page(browser,report)
                p.goto(route)
                ready(p)
                p.tap('#m-station')
                assert p.input_value('#m-area')==('union_square' if label=='standalone' else 'charlotte_st')
                p.screenshot(path=out/(label+'.jpg'),full_page=True)
                p.close()
        finally:
            http.shutdown()


def bench(b,url,report):
    for i in range(5):
        for area in ORDER[:-1]:
            trial(b,url,area,report,i)
            print(i,area,report['perf'][-2]['ms'],flush=True)
    for area in ORDER[:-1]:
        p=page(b,report)
        p.goto(url+'?review='+area)
        ready(p)
        p.tap('#m-years [value="2024"]')
        ready(p)
        p.tap('#m-station')
        uid=view(p)['selected']
        _,x,y=DESIGN['controls'][area]
        v=view(p)
        box=p.locator('#m-map').bounding_box()
        u=box['x']+v['w']/2+(x-v['x'])*v['s']
        t=box['y']+v['h']/2-(y-v['y'])*v['s']
        p.evaluate("""()=>{
          window.readings=[];
          document.addEventListener("pointerup",e=>{
            const start=e.timeStamp;
            requestAnimationFrame(()=>requestAnimationFrame(()=>window.readings.push(performance.now()-start)));
          },true);
        }""")
        for j in range(30):
            p.touchscreen.tap(u,t)
            p.wait_for_function('j=>window.readings.length>j',arg=j)
            assert view(p)['selected']==uid
        times=p.evaluate('window.readings.map(x=>Math.round(x))')
        report.setdefault('repeat_taps',{})[area]={'values_ms':times,'p95_ms':sorted(times)[28]}
        p.close()
        rows=[v for v in report['perf'] if v['area']==area and v['mode']=='cold']
        report['cold'][area]=dict(median_ms=median(row['ms'] for row in rows),
                                  max_bytes=max(row['bytes'] for row in rows))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--measure',action='store_true')
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    report={'sizes':{},'perf':[],'cold':{},'errors':[]}
    with localhost(a.root/'coded') as url,sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        report['browser']=b.version
        try:
            if a.measure:bench(b,url,report)
            else:inspect(b,url,a.root,a.out,report)
            assert not report['errors']
            assert all(v==[0,[]] for v in report['sizes'].values())
        finally:
            print(report['errors'],report['sizes'],report['cold'])
            (a.out/('perf.json' if a.measure else 'checks.json')).write_text(json.dumps(report,indent=2)+'\n')
            b.close()

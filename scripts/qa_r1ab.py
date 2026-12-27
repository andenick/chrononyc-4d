"""Challenge the reviewed pilot server with Playwright routes on loopback only."""
import sys
from qa_r1aa import (Path, ThreadingHTTPServer, partial, Host, sync_playwright,
                      Thread, shutil, PROBE, digest, json, STABLE)
root,out=map(Path,sys.argv[1:3])
out.mkdir(parents=True,exist_ok=True)
with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for plan in sys.argv[3:]:
        p=b.new_page(viewport=dict(width=1160,height=760))
        p.set_default_timeout(120000)
        p.add_init_script(PROBE)
        e={'errors':[],'page':[],'calls':0}
        p.on('console',lambda r:e['errors'].append(r.text) if r.type=='error' else None)
        p.on('pageerror',lambda r:e['page'].append(str(r)))
        uid='bldg_bx_b2966_2010278'
        held=[]
        e.update(events={},outside=[],attempts=[],browser=b.version,index=digest((root/'index.html').read_bytes()))
        dest=out/plan
        dest.mkdir(exist_ok=True)
        def save():
            (dest/'report.json').write_text(json.dumps(e,indent=2)+'\n')
        def intercept(r):
            req=r.request.url
            if not req.startswith((url,'data:','blob:')):
                e['outside'].append(req)
                return r.abort()
            if req!=url+'tilesets/pilot_zone_a_charlotte_st/'+('tileset.json' if plan=='root' else 'meshes/'+uid+'.glb'):
                return r.continue_()
            e['calls']+=1
            e['attempts'].append(action)
            print('request',action,flush=True)
            save()
            if action=='delay':
                held.append(r)
                return
            if action=='good':return r.continue_()
            if action=='503':return r.fulfill(status=503,body='unavailable')
            path=root/req[len(url):]
            data=path.read_bytes()
            if action=='wrong':data=(path.parent/'bldg_bx_b2939_2009865.glb').read_bytes()
            elif action=='truncated':data=data[:18]
            else:data=data[:-1]+bytes([data[-1]^1])
            r.fulfill(body=data,content_type='application/json' if plan=='root' else 'model/gltf-binary')
        p.route('**/*',intercept)
        def capture(name,bad=False,wait=True):
            if wait:
                p.evaluate('window.stable=null')
                p.wait_for_function(STABLE.replace('dataset.idle','dataset.settled') if bad else STABLE)
            p.evaluate('''async()=>{window.ground=null;window.observe=true;
              for(let i=0;i<3;i++)await new Promise(requestAnimationFrame);window.observe=false}''')
            d=p.evaluate("""()=>{
              const c=document.querySelector("#viewport-canvas"), d=c.dataset,
                box=document.querySelector("#retry-mesh").getBoundingClientRect();
              return {idle:d.idle,settled:d.settled,inventory:JSON.parse(d.inventory),coverage:JSON.parse(d.coverage),
                text:document.querySelector('#mesh-counts').textContent,issue:document.querySelector('#mesh-message').textContent,
                retry:box.width>0 && box.x>=0 && box.right<=innerWidth && box.y>=0 && box.bottom<=innerHeight,
                ground:window.ground,year:document.querySelector('#hud-year').textContent,
                focus:document.activeElement.id,top:c.getBoundingClientRect().top,width:c.clientWidth,height:c.clientHeight};
            }""")
            file=dest/(name+'.jpg')
            p.screenshot(path=file,quality=95)
            e['events'][name]=dict(**d,sha256=digest(file.read_bytes()),errors=len(e['errors']),requests=e['calls'])
            save()
            print(name,d['issue'],d['text'],d['idle'],len(e['errors']),e['page'],flush=True)
            assert not e['page'] and not e['outside']
            c=d['coverage']
            assert set(c['drawn'])<=set(d['inventory']['attached'])
            assert 'bldg_bx_charlotte_1565_ruin_1977' not in d['inventory']['eligible']
            assert d['retry']==bad and bool(d['issue'])==bad
            if bad:
                assert d['idle']=='no' and uid not in d['inventory']['loaded']
                assert (c['rootFailed'] and not c['requested']) if plan=='root' else c['failed']==[uid]
            elif wait:
                assert d['idle']=='yes' and not c['failed'] and not c['rootFailed']
            return d
        def wait_request():
            for _ in range(900):
                if held:return
                p.wait_for_timeout(100)
            raise AssertionError('Request did not reach the route')
        def retry():
            p.locator('#retry-mesh').focus()
            p.keyboard.press('Enter')
        action=dict(switch='delay',root='checksum',loss='503',clean='good',away='503')[plan]
        try:
            p.goto(url+'?pilot=charlotte_st&audit=1')
            p.wait_for_selector('#aerial-status[data-state="ready"]')
            if plan=='switch':
                wait_request()
                assert capture('pending',wait=False)['idle']=='no'
                p.click('#btn-pilot-b')
                p.wait_for_function("()=>document.querySelector('#hud-year').textContent==='1941'")
                held[0].continue_()
                p.wait_for_selector('#aerial-status[data-state="ready"]')
                bk=capture('brooklyn')
                assert all(x.startswith('bldg_bk_') for x in bk['coverage']['requested'])
                assert not e['errors']
                continue
            if plan=='root':
                p.wait_for_selector('#retry-mesh')
                capture('index',True,False)
                action='good'
                retry()
            if plan=='away':
                p.wait_for_selector('#retry-mesh')
                capture('failure',True)
                p.mouse.move(410,410)
                p.mouse.wheel(0,-4700)
                p.wait_for_timeout(1800)
                capture('near',True)
                action='good'
                retry()
                p.wait_for_timeout(1500)
                capture('queued',True)
                assert e['attempts']==['503']
                p.mouse.wheel(0,4700)
                p.wait_for_timeout(900)
            if plan=='loss':
                for i,action in enumerate(['503','truncated','wrong','checksum']):
                    if i:retry()
                    p.wait_for_selector('#retry-mesh')
                    p.wait_for_timeout(700)
                    capture(action,True)
                    assert e['attempts'][-1]==action
                p.set_viewport_size(dict(width=320,height=568))
                capture('phone',True)
                action='delay'
                retry()
                wait_request()
                p.keyboard.press('Enter')
                p.keyboard.press('Enter')
                queued=capture('retrying',True,False)
                assert e['attempts'].count('delay')==1 and queued['idle']=='no'
                held[0].continue_()
                action='good'
                phone=capture('phone-restored')
                assert uid in phone['coverage']['drawn'] and phone['focus']=='btn-pilot-a'
                p.set_viewport_size(dict(width=1160,height=760))
            fixed=capture('restored')
            assert uid in fixed['coverage']['drawn']
            if plan=='clean':
                p.click('#mesh-panel summary')
                capture('details')
                p.click('#refresh-mesh')
                p.wait_for_timeout(1600)
                after=capture('refetched')
                assert e['calls']==2 and fixed['inventory']==after['inventory'] and fixed['coverage']==after['coverage']
                p.locator('#inspect-aerial').set_checked(True)
                assert not capture('isolated')['coverage']['drawn']
                p.locator('#inspect-aerial').set_checked(False)
                assert fixed['coverage']==capture('back')['coverage']
                assert not e['errors']
        finally:
            save()
            p.close()

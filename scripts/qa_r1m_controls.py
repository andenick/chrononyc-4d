"""Repeat the pointer obstruction and check isolation/recovery on local builds."""
from argparse import ArgumentParser
from qa_r1m_sections import Host,ThreadingHTTPServer,Thread,partial,Path,shutil,sync_playwright,require,SLUGS,json,digest


def test(browser,root,label,out,errors):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root))
    Thread(target=server.serve_forever,daemon=True).start()
    results={}
    def new():
        p=browser.new_page(viewport=dict(width=390,height=844),has_touch=True)
        p.set_default_timeout(18000)
        p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:45]) if not r.url.startswith(('http://127.0.0.1:','data:','blob:')) else None)
        return p
    p=new()
    def ready(state='ready'):
        p.wait_for_selector('#sections[data-state="'+state+'"]')
    def get(k):
        return p.locator('#m-'+k)
    def snap(name):
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
        raw=p.screenshot(type='jpeg',quality=88,path=out/(label+'-'+name+'.jpg'))
        results[name]=digest(raw)
    url=f'http://127.0.0.1:{server.server_port}/'
    try:
        for i,slug in enumerate(SLUGS):
            if not i:
                p.goto(url+('Explore.html?section=1#' if label=='standalone' else '?section=1&review=')+slug)
            else:
                link=get('area').locator('option').evaluate_all('(xs,k)=>xs.find(o=>o.value.includes(k)).value',slug)
                get('area').select_option(link)
                p.wait_for_url(link)
            ready()
            initial=['2010282','1078701','4008898','3347227'][i]
            p.wait_for_function("b=>document.querySelector('#m-case')?.value===b",arg=initial)
            ready()
            for w,h in [(320,660),(390,844),(1440,900)]:
                p.set_viewport_size(dict(width=w,height=h))
                d=p.locator('#sections')
                require(d.evaluate('e=>e.scrollWidth<=e.clientWidth && e.clientWidth<=innerWidth'),'Horizontal loss')
                d.evaluate("e=>{e.scrollTop=0}")
                if label=='compact' or w==390:
                    snap(slug+'-'+str(w)+'-top')
                for k in ['photo','plan','profile','cloud','epoch','close']:
                    item=get(k)
                    item.evaluate("el=>el.scrollIntoView({block:'center'})")
                    require(item.evaluate('''e=>{const r=e.getBoundingClientRect();
                        return r.width>0&&r.height>0&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e}'''),
                            'Obstructed '+k)
                    if label=='compact' and k in ('plan','profile') and w<400:
                        snap(slug+'-'+str(w)+'-'+k)
                get('cloud').tap()
                require(not get('cloud').is_checked(),'Blocked input')
                get('cloud').tap()
                ready()
                if w==390 and i in [1,2]:
                    xy=[-79,129] if i==1 else [25.55,16.01]
                    u,v,scale=(-57,116,92) if i==1 else (0,2,116)
                    plan=get('plan')
                    plan.evaluate("e=>e.scrollIntoView({block:'center'})")
                    r=plan.bounding_box()
                    p.touchscreen.tap(r['x']+r['width']*(.5+(xy[0]-u)/scale),r['y']+r['height']*(.5+(v-xy[1])/scale))
                    ready()
                    require(get('case').input_value()==('1078690' if i==1 else '4009053'),'Wrong picked roof')
                    snap(slug+'-pick')
                    get('case').select_option(initial)
                    ready()
            p.set_viewport_size(dict(width=390,height=844))
            print(label,slug,len(results),flush=True)
        p.close()
        if label=='compact':
            for slug,pattern in [('charlotte_st','**/Bromley-n140.jpg'),('eastern_pkwy','**/*arch*1901.glb')]:
                p=new()
                p.route(pattern,lambda route:route.fulfill(status=200,body=b'tampered'))
                p.goto(url+'?section=1&review='+slug)
                ready('error')
                require(p.locator('#sections canvas').evaluate_all("""xs=>xs.length===3&&xs.every(e=>
                    !e.getContext('2d').getImageData(0,0,800,800).data.some(x=>x))"""),'Stale canvas')
                p.unroute(pattern)
                get('retry').tap()
                ready()
                p.close()
    finally:
        server.shutdown()
    return results


def run(compact,out,standalone,site):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    results={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                                   args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for label,root in [('compact',compact),('standalone',standalone),('site',site)]:
            results[label]=test(browser,root,label,out,errors)
        browser.close()
    (out/'navigation.json').write_text(json.dumps(dict(results=results,errors=errors),indent=2)+'\n')
    require(not errors,str(errors))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ['compact','out','standalone','site']:
        cli.add_argument(k,type=Path)
    run(**vars(cli.parse_args()))

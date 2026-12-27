"""Check private app navigation and narrow layout. Emulation only."""
from qa_r1l_street import Path, Host, partial, ThreadingHTTPServer, Thread, shutil, sync_playwright, require, ArgumentParser, json, digest


def check(path,out,portable):
    out.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=path))
    Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    data={}
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            p=b.new_page(has_touch=True,viewport=dict(width=390,height=844))
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
            p.on('request',lambda r:errors.append(r.url[:80]) if not r.url.startswith(('http://127.0.0.1:', 'data:', 'blob:')) else None)
            file='Explore.html' if portable else ''
            prefix=f'http://127.0.0.1:{server.server_port}/{file}?street=1'+('#' if portable else '&review=')
            for i,slug in enumerate(['charlotte_st','union_square','astoria_33_31','eastern_pkwy']):
                if not i:
                    p.goto(prefix+slug)
                else:
                    value=p.locator('#s-area option').evaluate_all('(xs,k)=>xs.find(x=>x.value.includes(k)).value',slug)
                    p.locator('#s-area').select_option(value)
                    p.wait_for_url(value)
                    p.wait_for_selector('#street[data-state=ready]')
                p.wait_for_selector('#street[data-state=ready][data-image=ready]')
                p.wait_for_function("(slug)=>document.getElementById('s-area').value.includes(slug)",arg=slug)
                for w,h in [(390,844),(320,660),(1360,1070)]:
                    p.set_viewport_size(dict(width=w,height=h))
                    for pos in ['top','bottom'] if w<400 else ['top']:
                        metrics=p.locator('#street').evaluate('''(d,pos)=>{
                            d.scrollTop=pos==='top'?0:d.scrollHeight;
                            return [d.scrollWidth,d.clientWidth,d.scrollHeight,d.clientHeight,d.scrollTop]}''',pos)
                        require(metrics[0]==metrics[1] and metrics[0]<=w,'Horizontal overflow')
                        name=f'{slug}-{w}-{pos}.jpg'
                        if pos=='bottom':
                            require(p.locator('#s-credit').evaluate('(e)=>e.getBoundingClientRect().bottom<=innerHeight'),'Credit outside viewport')
                        # A fast scroll can expose a partly painted layer even at the correct scrollTop.
                        for attempt in range(5):
                            p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
                            raw=p.screenshot(type='jpeg',quality=92,path=out/name)
                            if attempt and raw==previous:
                                break
                            previous=raw
                        else:
                            raise ValueError('Unstable capture '+name)
                        data[name]=dict(metrics=metrics,sha256=digest(raw),bin=p.locator('#s-subject').input_value())
                print(slug,len(data),flush=True)
            b.close()
    finally:
        server.shutdown()
    (out/'sizes.json').write_text(json.dumps(dict(files=data,errors=errors),indent=2)+'\n')
    require(not errors,str(errors))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ['path','out']:
        cli.add_argument(k,type=Path)
    cli.add_argument('--portable',action='store_true')
    check(**vars(cli.parse_args()))

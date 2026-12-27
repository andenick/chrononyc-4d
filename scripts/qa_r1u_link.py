"""Check the offline pair on a temporary loopback origin."""
from qa_r1t_ui import Host, Thread, ThreadingHTTPServer, partial, shutil, sync_playwright, Path, ArgumentParser, json, AREAS
from r1u_sheets import digest


def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    results=dict(errors=[],areas={},files={s:digest(root/s) for s in ['Explore.html','Surveys.html']})
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        p=b.new_page(viewport=dict(width=1360,height=960))
        p.set_default_timeout(90000)
        p.on('pageerror',lambda e:results['errors'].append(str(e)))
        p.on('console',lambda e:results['errors'].append(e.text[:100]) if e.type=='error' else None)
        p.on('request',lambda r:results['errors'].append(r.url[:60]) if not r.url.startswith((base,'blob:','data:')) else None)
        try:
            for code,slug in AREAS.items():
                p.goto(base+'Explore.html#'+slug)
                p.click('#surveys')
                p.wait_for_selector('#early[src]')
                assert p.url==base+'Surveys.html?paired=1#'+slug
                assert p.locator('nav [aria-pressed=true]').get_attribute('value')==slug
                r=p.locator('#frame').bounding_box()
                assert r['y']+r['height']*.45<960
                x,y=r['x'],r['y']+.45*r['height']
                p.mouse.move(x+5,y)
                p.mouse.down()
                p.mouse.move(x+.73*r['width'],y,steps=5)
                p.mouse.up()
                assert p.input_value('#cut')=='73'
                p.click('#viewer')
                p.wait_for_selector('#surveys')
                assert p.url==base+'Explore.html#'+slug
                p.click('#open-context')
                p.wait_for_selector('#street-context[data-state=ready]')
                p.click('#q-section')
                p.click('#g-shared')
                for _ in range(2):
                    p.keyboard.press('Escape')
                    p.wait_for_selector('#street-context',state='hidden')
                    p.click('#open-context')
                    p.wait_for_selector('#street-context[data-state=ready]')
                    if p.is_hidden('#g-shared'):
                        p.click('#q-section')
                    if p.get_attribute('#g-shared','aria-pressed')=='false':
                        p.click('#g-shared')
                p.wait_for_function("()=>JSON.parse(document.querySelector('#q-model').dataset.frame).terrain>0")
                record=p.eval_on_selector('#q-model','e=>JSON.parse(e.dataset.frame)')
                assert record['area']==slug
                results['areas'][slug]=record['terrain']
                p.screenshot(path=out/(code+'.jpg'),quality=88)
                print(code,record['terrain'],flush=True)
            assert not results['errors'],results['errors']
        finally:
            (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    run(args.root,args.out)

"""Exercise offline note links and the live 3D archive including rejected catalogs."""
import sys
from qa_r1ac_areas import (Path,json,Host,ThreadingHTTPServer,Thread,partial,ready,
                            sync_playwright,shutil)
from r1ae_field import SITES, sha


def run(site,file,out):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    result=dict(index=sha(site/'index.html'),atlas=sha(file),frames={},errors=errors,links={},passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                             args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        def page(width):
            p=b.new_page(viewport=dict(width=width,height=840),reduced_motion='reduce')
            p.on('console',lambda e:errors.append(e.text[:150]) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:','blob:')) else None)
            return p
        def snap(key):
            path=out/(key+'.jpg')
            p.screenshot(path=path,quality=91)
            result['frames'][key]=dict(sha256=sha(path))
            assert p.evaluate('innerWidth>=document.documentElement.scrollWidth') and not errors,errors
        try:
            rows=[q for slug in SITES for q in json.loads((site/'review/archive'/(slug+'.json')).read_bytes())['rows']]
            notes=[n for q in rows for n in q['notes']]
            for width in [1280,320]:
                p=page(width)
                p.route(url+'atlas.html',lambda r:r.fulfill(path=file,content_type='text/html'))
                p.goto(url+'atlas.html')
                p.context.set_offline(True)
                p.click('#findAll')
                assert p.locator('#questions details').count()==480
                assert p.locator('#questions .entry').count()==len(notes)
                assert p.locator('#questions .locator').count()==sum(len(n.get('trace',[])) for n in notes)
                p.select_option('#filter','empty')
                assert p.locator('#questions details').count()==sum(not q['notes'] for q in rows)
                p.select_option('#filter','locator')
                assert p.locator('#questions .entry').count()==sum(bool(n.get('trace')) for n in notes)
                p.click('#reset')
                for i,slug in enumerate(SITES):
                    p.locator('nav button').nth(i).click()
                    data=json.loads((site/'review/archive'/(slug+'.json')).read_bytes())
                    for card in data['cards']:
                        key=card['key']
                        print(width,key,flush=True)
                        p.select_option('#reference',key)
                        p.click('#witness')
                        expected=[n['observation'] for q in data['rows'] for n in q['notes']
                                  if any(t['sha256'] in card['witnesses'] for t in n.get('trace',[]))]
                        assert expected and p.locator('.entry .observation').all_text_contents()==expected
                        result['links'][str(width)+'-'+key]=len(expected)
                        p.locator('.locator button').first.click()
                        p.wait_for_selector('#dialog[open]')
                        assert p.input_value('#reference')==key
                        assert p.evaluate('document.querySelector("#large").src===document.querySelector("#figure").src')
                        if key=='parks169':
                            p.click('#zoom')
                            assert p.evaluate("""()=>{
                                const el=document.querySelector('#large').getBoundingClientRect();
                                const box=document.querySelector('#scroll').getBoundingClientRect();
                                return el.x+232*el.width/2083>=box.left-1 && el.x+1970*el.width/2083<=box.right+1;
                            }""")
                            p.click('#lines')
                            snap('trolley-'+str(width))
                            p.click('#lines')
                        p.keyboard.press('Escape')
                p.close()
            for slug in SITES:
                p=page(1280)
                print('3D',slug,flush=True)
                p.goto(url+'?review='+slug)
                ready(p)
                p.click('#orbit')
                ready(p)
                def state():
                    assert p.get_attribute('#orbit','aria-pressed')=='true'
                    return p.get_attribute('#review-scene','data-camera')
                old=state()
                assert old
                pattern=url+'review/archive/'+slug+'.json'
                p.route(pattern,lambda r:r.fulfill(status=200,body='{}',content_type='application/json'),times=1)
                p.click('.archive-toggle')
                p.wait_for_selector('.archive-retry')
                assert state()==old
                p.click('.archive-retry')
                p.wait_for_selector('#archive article[data-state=ready]')
                assert state()==old
                snap(slug+'-orbit')
                p.click('.archive-toggle')
                assert state()==old
                p.close()
            result['passed']=True
        finally:
            b.close()
            (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

"""Offline source jumps, keyboard search and score tables at narrow and wide widths."""
from qa_r1ae_field import Path, json, digest, sync_playwright, shutil, Host, ThreadingHTTPServer, partial, Thread
import sys


def check(file,out):
    out.mkdir(exist_ok=False,parents=True)
    errors=[]
    report={'index':digest(file.read_bytes()),'errors':errors,'frames':{},'passed':False}
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=file.parent)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/{file.name}'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        page=b.new_page(reduced_motion='reduce')
        page.set_default_timeout(12000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda e:errors.append(e.text[:120]) if e.type=='error' else None)
        page.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:')) else None)
        def snap(name):
            assert not errors,errors
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            path=out/(str(width)+'-'+name+'.jpg')
            report['frames'][path.stem]=dict(sha256=digest(page.screenshot(path=path,quality=91)))
        try:
            page.goto(url)
            page.context.set_offline(True)
            for width in [320,1280]:
                page.set_viewport_size(dict(width=width,height=810))
                page.click('#findAll')
                assert page.locator('#search:focus').count()
                assert page.locator('#questions details').count()==480
                page.select_option('#filter','locator')
                assert page.locator('.locator').count()==37
                trace=page.evaluate("""()=>{
                  const entries=Array.from(document.querySelectorAll('.locator'));
                  return entries.map(e=>[e.closest('details').dataset.id,e.parentNode.querySelector('.observation').textContent,
                     e.querySelector('strong').textContent,...Array.from(e.querySelectorAll('code'),c=>c.textContent)]);
                }""")
                report[str(width)]=trace
                page.click('#reset')
                page.click('#scope')
                page.fill('#search','1510')
                assert page.locator('[data-id="BX/E06/T03"]').count()==1
                page.locator('[data-id="BX/E06/T03"] summary').focus()
                page.keyboard.press('Enter')
                page.locator('[data-id="BX/E06/T03"] a').focus()
                page.keyboard.press('Enter')
                page.wait_for_url('**#BX/E06/T03')
                page.wait_for_selector('#questions details[open] summary:focus')
                assert page.locator('#questions details').count()==1
                page.context.set_offline(False)
                page.reload()
                page.context.set_offline(True)
                page.wait_for_selector('#questions details[open] summary:focus')
                assert page.locator('nav button[aria-pressed=true]').inner_text()=='Charlotte Street'
                page.fill('#search','NORESULTxxxx')
                assert not page.locator('#questions details').count()
                page.click('#reset')
                assert page.locator('#questions details').count()==120
                for i,key in enumerate(('BK','BX','MN','QN')):
                    page.locator('nav button').nth(i).click()
                    page.evaluate('window.scrollTo(0,0)')
                    page.wait_for_function("document.getElementById('figure').naturalWidth>0")
                    snap(key+'-top')
                    page.click('#witness')
                    page.wait_for_selector('#questions details[open] summary:focus')
                    expected=[2,3,2,1][i]
                    assert page.locator('.locator button').count()==page.locator('.entry').count()==expected
                    assert page.inner_text('#counts').startswith('Only this page')
                    assert all(page.input_value('#search') in x for x in page.locator('.locator').all_text_contents())
                    page.locator('.locator').first.evaluate("el=>el.scrollIntoView({block:'center'})")
                    snap(key+'-trace')
                    page.locator('.locator button').first.click()
                    page.wait_for_selector('dialog[open]')
                    page.click('#zoom')
                    snap(key+'-page')
                    page.keyboard.press('Escape')
                    page.click('#reset')
                if page.evaluate('Boolean(snow)'):
                    page.locator('nav button').first.click()
                    page.select_option('#view','BK-deep')
                    page.click('#snow-info summary')
                    for mode in ('deep','light','reserve'):
                        page.select_option('#view','BK-'+mode)
                        for effect in ('all','none','ground','up','other','models','groundUp','groundOther'):
                            page.select_option('#effect',effect)
                            assert page.locator('#snow-info tr').count()==10
                            page.locator('#snow-info').evaluate("el=>el.scrollIntoView({block:'center'})")
                            if effect=='all':
                                snap(mode+'-scores')
                    page.select_option('#view','BK-feb')
                    assert page.input_value('#effect')=='normal' and page.is_hidden('#snow-info')
            assert not errors
            report['passed']=True
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))

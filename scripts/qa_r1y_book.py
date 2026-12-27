"""Check all contact pages and narrow-width source disclosures against the shipped viewer."""
from qa_r1y_cases import *


def run(pack,book,out):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=pack)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        page=b.new_page(viewport=dict(width=1200,height=1080))
        page.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith(('data:','blob:',base)) else None)
        page.set_content(book.read_text())
        z=page.locator('.epoch').count()>0
        assert page.locator('section').count()==44 and page.locator('img').count()==(157 if z else 121)
        assert page.evaluate('Array.from(document.images).every(i=>i.complete && (i.classList.contains("epoch")?i.naturalWidth>=200:i.naturalWidth===560))')
        assert page.evaluate('Array.from(document.links).every(a=>a.hash && document.querySelector(a.hash))')
        for section in page.locator('section').all():
            code=section.get_attribute('id')
            section.locator('.deck').evaluate('e=>e.scrollIntoView({block:"center"})')
            page.screenshot(path=out/(code+'.jpg'),quality=82)
            if section.locator('.epoch').count():
                section.locator('aside').screenshot(path=out/(code+'-row.jpg'),quality=90)
        page.set_viewport_size(dict(width=320,height=740))
        assert page.evaluate('document.documentElement.scrollWidth<=320')
        page.click('header a[href="#QN01"]')
        assert page.url.endswith('#QN01')
        page.screenshot(path=out/'narrow.jpg')
        checks=0
        for area,n in cohort.items():
            page.goto(base+'?review='+area+'&reader=1')
            page.wait_for_selector('#m-map[data-state=ready]')
            page.click('#open-unresolved')
            page.wait_for_selector('#unresolved[data-state=ready]')
            for i in range(n):
                page.select_option('#u-site',index=i)
                page.eval_on_selector('#u-match','e=>e.scrollIntoView({block:"center"})')
                assert page.eval_on_selector('#u-match',"""e=>{
                   const r=e.getBoundingClientRect(),p=e.closest("dialog").getBoundingClientRect();
                   return r.left>=p.left && r.right<=p.right && r.top>=p.top && r.bottom<=p.bottom
                      && e.closest("dialog").scrollWidth<=e.closest("dialog").clientWidth
                }""")
                if z and page.is_visible('#u-second'):
                    page.click('#u-second')
                    assert '2026' in page.inner_text('#u-status')
                    assert page.get_attribute('#unresolved','data-trace')=='alternate'
                    page.eval_on_selector('#u-grid','e=>e.scrollIntoView({block:"center"})')
                    page.screenshot(path=out/(area+'-'+str(i+1)+'-alt.jpg'))
                    page.eval_on_selector('#u-id','e=>e.scrollIntoView({block:"center"})')
                    assert page.eval_on_selector('#u-id','e=>e.getBoundingClientRect().bottom<=740')
                    page.screenshot(path=out/(area+'-'+str(i+1)+'-foot.jpg'))
                checks+=1
                if i==n-1:page.screenshot(path=out/(area+'-scrolled.jpg'))
        report=dict(html=digest(book.read_bytes()),index=digest((pack/'index.html').read_bytes()),checked=checks,
                    browser=b.version,errors=errors,frames={p.name:digest(p.read_bytes()) for p in sorted(out.glob('*.jpg'))})
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        assert not errors and checks==44,errors
        print(checks,len(report['frames']),errors)
        b.close()
        server.shutdown()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

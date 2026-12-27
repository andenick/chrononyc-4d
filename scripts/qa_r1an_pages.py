"""Challenge the final local file with missing and same-book page swaps, offline."""
from pathlib import Path
import json
import sys
from qa_r1ac_areas import Host, ThreadingHTTPServer, Thread, partial
from qa_r1al_retry import sha,sync_playwright,shutil


def run(html,out):
    out.mkdir(parents=True)
    errors=[]
    result=dict(index=sha(html),errors=errors,frames={},passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=html.parent)) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{host.server_port}/{html.name}'
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        try:
            for w in (390,1280):
                p=browser.new_page(viewport=dict(width=w,height=840))
                p.set_default_timeout(90000)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
                p.on('request',lambda r:errors.append(r.url[:100]) if r.url!=url else None)
                p.goto(url,timeout=120000)
                p.context.set_offline(True)
                p.evaluate("""()=>{
                  enter('eastern_pkwy');
                  window.record=current.notes.find(n=>n.trace.some(t=>t.sha256===horizontal));
                  window.number=current.notes.indexOf(record);
                  window.j=record.trace.findIndex(t=>t.sha256===horizontal);
                  window.raw=images[horizontal];
                  window.other=Object.values(areas).flatMap(a=>a.notes.flatMap(n=>n.trace))
                    .find(t=>t.url.includes('/annualreportofde1895broo/page/12_')).sha256;
                  show(number);
                  source(record,j);
                }""")
                def verified():
                    p.wait_for_function("()=>!sheet.hidden && sheet.naturalWidth>0 && sheet.src===raw")
                    assert p.is_visible('#zoom') and p.is_visible('#rotate')
                    assert p.get_attribute('#sheet','data-rotation')=='270'
                def save(stage):
                    name=str(w)+'-'+stage
                    path=out/(name+'.jpg')
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    p.screenshot(path=path,full_page=True,quality=90)
                    result['frames'][name]=dict(sha256=sha(path),message=p.inner_text('#text') if p.is_visible('#text') else '')
                verified()
                save('upright')
                p.focus('#rotate')
                p.keyboard.press('Enter')
                assert p.get_attribute('#sheet','data-rotation')=='0'
                p.click('#zoom')
                assert p.evaluate('well.scrollWidth>well.clientWidth')
                save('rotate')
                for step,test in [('wrong','images[other]'),('invalid',"'data:image/jpeg;base64,AA=='"),('missing','undefined')]:
                    p.evaluate(f"()=>{{images[horizontal]={test};source(record,j)}}")
                    p.wait_for_function("""()=>$("text").textContent.includes('unavailable')""")
                    assert p.is_hidden('#sheet') and not p.locator('#zoom').count() and not p.locator('#rotate').count()
                    assert p.text_content('#digest')==p.evaluate('horizontal')
                    save(step)
                p.evaluate("""()=>{
                    images[horizontal]=raw;
                    source(record,j);
                    source(record,j===0?1:0);
                    source(record,j);
                }""")
                verified()
                p.evaluate("""()=>{
                    window.mapCopy=current.shot;
                    current.shot=images[horizontal];
                    showMap(current);
                }""")
                p.wait_for_function("()=>document.getElementById('map-warning')?.textContent.includes('unavailable')")
                assert p.is_disabled('#open') and not p.get_attribute('#map','src')
                assert p.is_visible('#map-warning') and p.is_hidden('#open')
                assert p.eval_on_selector('#map-warning',"""e=>getComputedStyle(e).color==='rgb(255, 255, 255)' &&
                  getComputedStyle(e).backgroundColor==='rgb(23, 57, 58)' && e.getBoundingClientRect().height>32""")
                save('wrong-map')
                p.evaluate("()=>{current.shot=mapCopy;showMap(current)}")
                p.wait_for_function("()=>document.getElementById('map').src===mapCopy")
                verified()
                assert p.is_hidden('#map-warning') and p.is_visible('#open')
                save('restored')
                p.close()
            result['passed']=not errors
            assert not errors,errors
        finally:
            (out/'report.json').write_text(json.dumps(result,indent=1)+'\n')
            browser.close()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

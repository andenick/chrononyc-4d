"""Inspect all hypotheses and clock pairs on a local, disconnected browser."""
import sys
from qa_r1ac_areas import Path,json,Host,ThreadingHTTPServer,Thread,partial,sync_playwright,shutil
from r1ah_catalog import sha as digest


def run(page,out):
    out.mkdir(parents=True)
    errors=[]
    report=dict(index=digest(page),frames={},errors=errors,passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=page.parent)) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{host.server_port}/{page.name}'
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        try:
            for width in [1280,320]:
                p=browser.new_page(viewport=dict(width=width,height=920))
                p.set_default_timeout(90000)
                p.on('request',lambda r:errors.append(r.url[:100]) if r.url!=url else None)
                p.on('console',lambda e:errors.append(e.text[:160]) if e.type=='error' else None)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.goto(url)
                p.context.set_offline(True)
                def shot(label):
                    name=f'{width}-{key}-{label}'
                    rec=p.evaluate("""async()=>{
                      const el=id=>document.getElementById(id);
                      const src=Array.from(document.querySelectorAll('svg image'),im=>im.href.baseVal);
                      const expected=[key==='mn'?data.page:data.qn.frames['1924-1924'],data[key].frames[el('epoch').value]];
                      const images=await Promise.all(src.map(async(s,i)=>{
                        if(s!==expected[i])throw Error('Source mismatch');
                        const pic=new Image();pic.src=s;await pic.decode();
                        return [pic.naturalWidth,pic.naturalHeight];
                      }));
                      return {images,epoch:el('epoch').value,score:el('score').textContent,
                        detail:el('closer').ariaPressed,guides:el('lines').ariaPressed,
                        fit:document.documentElement.scrollWidth<=innerWidth,
                        markers:document.querySelectorAll('svg polyline').length};
                    }""")
                    assert rec['fit'] and rec['images'][1]==[1280,840] and rec['images'][0]==([2400,2800] if key=='mn' else [1280,840])
                    assert bool(rec['markers'])==(rec['guides']=='true')
                    path=out/(name+'.jpg')
                    p.screenshot(path=path,quality=88,full_page=True)
                    report['frames'][name]=dict(sha256=digest(path),**rec)
                for key,expected in [('mn',['6.56','6.07','0.22']),('qn',['0.0','41.9','78.6','112.9','100.5'])]:
                    p.click('#'+key)
                    p.select_option('#epoch','1924-2026')
                    shot('open')
                    p.click('#closer')
                    for i,number in enumerate(expected):
                        p.locator('#choices button').nth(i).focus()
                        p.keyboard.press('Enter')
                        assert p.inner_text('#score').startswith(number)
                        shot('detail'+str(i))
                    p.click('#lines')
                    shot('bare')
                    p.click('#closer')
                    p.click('#lines')
                    for value in ('1924-1924','1951-2026','1996-2026','2024-2026'):
                        p.select_option('#epoch',value)
                        if value=='1924-1924':assert not p.locator('#right polyline').count()
                        shot(value)
                p.close()
            assert not errors and len(report['frames'])==40
            report['passed']=True
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=1)+'\n')
            browser.close()


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

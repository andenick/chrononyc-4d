"""Compare every displayed data URL to its original screenshot digest."""
import sys,json
from pathlib import Path
from qa_r1j_link import digest, sync_playwright, shutil


def run(file,old,new,out):
    out.mkdir(parents=True,exist_ok=True)
    a,b=[json.loads((p/'report.json').read_bytes()) for p in (old,new)]
    book=dict(html=digest(file.read_bytes()),checks=0,errors=[],images={})
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        p=browser.new_page()
        p.on('request',lambda r:book['errors'].append(r.url[:80]) if not r.url.startswith('data:') else None)
        p.on('pageerror',lambda e:book['errors'].append(str(e)))
        p.on('console',lambda e:book['errors'].append(e.text) if e.type=='error' else None)
        p.set_content(file.read_text(),timeout=90000)
        keys=p.eval_on_selector_all('#site option','list=>list.map(o=>o.value)')
        assert len(set(keys))==len(keys)==14
        for w,h in [(320,700),(390,844),(1350,980)]:
            p.set_viewport_size(dict(width=w,height=h))
            for i,key in enumerate(keys):
                p.select_option('#site',key)
                for j in [0,2,1]:
                    p.locator('nav button').nth(j).click()
                    pin=p.eval_on_selector('#image',"""async el=>{
                        await el.decode()
                        if(el.naturalWidth!==1380||el.naturalHeight!==1060)throw Error("source size")
                        const decoded=Uint8Array.from(atob(el.src.split(',')[1]),c=>c.charCodeAt(0))
                        return Array.from(await crypto.subtle.digest('SHA-256',decoded),v=>v.toString(16).padStart(2,'0')).join('')
                    }""") if p.evaluate('!!crypto.subtle') else p.eval_on_selector('#image','async el=>{await el.decode();return el.src.split(",")[1]}')
                    if len(pin)>64:
                        import base64
                        pin=digest(base64.b64decode(pin))
                    assert pin==(a if j==0 else b)['shots'][key+('-late' if j==2 else '-early')]
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    assert p.input_value('#site')==key
                    book['checks']+=1
                if i in (0,5,10,11):
                    path=out/f'{w}-{key}.jpg'
                    p.evaluate('window.scrollTo(0,0)')
                    p.screenshot(path=path,quality=90,full_page=True)
                    book['images'][path.name]=digest(path.read_bytes())
            p.click('#next')
            assert p.input_value('#site')==keys[0]
            p.click('#size')
            assert p.eval_on_selector('#photo','e=>Math.abs(e.scrollLeft+e.clientWidth/2-516)<2 && Math.abs(e.scrollTop+e.clientHeight/2-564)<2')
            path=out/f'{w}-zoom.jpg'
            p.screenshot(path=path,quality=90,full_page=True)
            book['images'][path.name]=digest(path.read_bytes())
            p.click('#size')
            p.click('#prev')
            assert p.input_value('#site')==keys[-1]
            print(w,book['checks'],flush=True)
        browser.close()
        assert not book['errors']
        (out/'report.json').write_text(json.dumps(book,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

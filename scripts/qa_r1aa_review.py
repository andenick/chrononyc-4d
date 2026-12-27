"""Exercise every section of the private review locally and check narrow layout."""
from qa_r1j_link import sync_playwright,shutil,digest,json,Path
import sys

def test(book,out):
    out.mkdir(exist_ok=True,parents=True)
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        p=b.new_page(viewport=dict(width=1420,height=900))
        p.on('console',lambda e:errors.append(e.text[:250]) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:80]) if not r.url.startswith('data:') else None)
        p.set_content(book.read_text())
        assert p.locator('section').count()==4 and p.locator('.trip').count()==15
        assert p.evaluate('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>200&&i.alt)')
        assert p.evaluate('Array.from(document.links).every(a=>a.hash&&document.querySelector(a.hash))')
        for section in p.locator('section,article').all():
            section.screenshot(path=out/(section.get_attribute('id')+'.jpg'),quality=87)
        for w in [320,390,768,1024]:
            p.set_viewport_size(dict(width=w,height=750))
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.click('nav a[href="#ground"]')
            p.screenshot(path=out/('width'+str(w)+'.jpg'),quality=92)
        assert not errors,errors
        meta=dict(html=digest(book.read_bytes()),images=p.locator('img').count(),errors=errors,browser=b.version,
                  frames={f.name:digest(f.read_bytes()) for f in sorted(out.glob('*.jpg'))})
        (out/'report.json').write_text(json.dumps(meta,indent=2)+'\n')
        print(meta['images'],len(meta['frames']),errors)
        b.close()

if __name__=='__main__':test(*map(Path,sys.argv[1:]))

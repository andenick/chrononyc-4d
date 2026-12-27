"""Check the offline 3D comparison pairs in real Chromium."""
from qa_r1j_link import sync_playwright,shutil,digest,json,Path
import sys


def run(book,out):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        page=b.new_page(viewport=dict(width=1240,height=800))
        page.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url[:90]) if not r.url.startswith('data:') else None)
        page.set_content(book.read_text())
        assert page.locator('section').count()==15 and page.locator('img').count()==30
        assert page.evaluate('Array.from(document.images).every(i=>i.complete && i.naturalWidth>700)')
        assert page.evaluate('Array.from(document.links).every(a=>a.hash && document.querySelector(a.hash))')
        for section in page.locator('section').all():
            code=section.get_attribute('id')
            section.screenshot(path=out/(code+'.jpg'),quality=88)
        page.set_viewport_size(dict(width=320,height=740))
        assert page.evaluate('document.documentElement.scrollWidth<=320')
        page.click('header a[href="#BK2026"]')
        page.screenshot(path=out/'phone.jpg')
        assert not errors,errors
        (out/'report.json').write_text(json.dumps(dict(html=digest(book.read_bytes()),errors=errors,browser=b.version,
                frames={p.name:digest(p.read_bytes()) for p in sorted(out.glob('*.jpg'))}),indent=2)+'\n')
        b.close()


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

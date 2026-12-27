"""Exercise all 28 source comparisons from a portable, disconnected browser."""
from pathlib import Path
import argparse
import shutil

from playwright.sync_api import sync_playwright


def run(file,out):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for w,h in [(390,844),(1440,900)]:
            p=b.new_page(offline=True,viewport=dict(width=w,height=h),is_mobile=w==390,has_touch=w==390)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            p.set_content(file.read_text(),timeout=60000)
            p.select_option('#size',str(w))
            places=p.locator('#place option')
            assert places.count()==7
            for i in range(7):
                p.select_option('#place',index=i)
                days=p.locator('nav button')
                assert days.count()==2
                for day in days.all():
                    day.click()
                    assert day.get_attribute('aria-pressed')=='true'
                    p.evaluate("Promise.all([...document.images].map(el=>el.decode()))")
                    assert p.evaluate("""()=>{
                      const [source,frame]=document.images;
                      return source.naturalWidth===frame.naturalWidth &&
                        source.naturalHeight===frame.naturalHeight &&
                        document.documentElement.scrollWidth<=innerWidth;
                    }""")
                    name=p.text_content('#file')
                    assert name.startswith(str(w)+'-') and p.input_value('#place') in name,(name,w,p.input_value('#place'),errors)
                    for choice,val in [('original','0'),('app','100')]:
                        p.click('#'+choice)
                        assert p.input_value('#split')==val and p.is_hidden('#cut')
                    p.locator('#split').fill('50')
                    assert p.is_visible('#cut')
                    p.evaluate('window.scrollTo(0,0)')
                    p.screenshot(path=out/name.replace('.png','.jpg'),quality=84,full_page=True)
            assert not errors,errors
            print(w,'14 pairs, 28 endpoints, no console or page errors',flush=True)
            p.close()
        b.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))

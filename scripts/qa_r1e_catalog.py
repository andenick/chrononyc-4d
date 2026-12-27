"""Check the inventory ledger's thumbnails and filter controls in a disconnected browser."""
from pathlib import Path
import argparse
import shutil
from playwright.sync_api import sync_playwright


def run(file,out):
    out.mkdir(exist_ok=True,parents=True)
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for width,height in [(390,844),(1440,900)]:
            p=b.new_page(offline=True,viewport=dict(width=width,height=height),is_mobile=width==390,has_touch=width==390)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            p.set_content(file.read_text(),timeout=90000)
            p.select_option('#width',str(width))
            assert p.locator('img').count()==306
            p.evaluate("""async()=>{for(const im of document.images){im.loading='eager';await im.decode()}}""")
            assert p.evaluate("Array.from(document.images).every(im=>im.naturalWidth===400&&im.naturalHeight===160)")
            for name,count in [('charlotte_st',38),('eastern_pkwy',85),('union_square',142),('astoria_33_31',41)]:
                p.select_option('#area',name)
                assert p.locator('article').count()==count
                p.evaluate("Promise.all(Array.from(document.images,im=>im.decode()))")
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                p.screenshot(path=out/f'{name}-{width}.jpg',quality=90)
            p.click('#clear')
            p.select_option('#kind','')
            assert p.locator('article').count()==698
            p.select_option('#kind','Record only')
            assert p.locator('article').count()==392 and p.locator('img').count()==0
            p.click('#clear')
            for key in ('3024467','2010525','enfh-gkve-M089-0','uiay-nctu-214-0'):
                p.fill('#find',key)
                assert p.locator('article').count()==1
            p.fill('#find','i9wp-a4ja')
            assert p.locator('article').count()==0
            assert not errors,errors
            print(width,'306 images, 698 records, filters, 0 errors',flush=True)
            p.close()
        b.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))

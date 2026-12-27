"""Review every dated pair and every assignment in the disconnected viewer."""
import argparse
from pathlib import Path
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
            p.select_option('#size',str(width))
            seen=set()
            for area in range(4):
                p.select_option('#area',index=area)
                assert p.locator('#family option').count()==12
                for family in range(12):
                    p.select_option('#family',index=family)
                    assert 'Required evidence' in p.inner_text('#family-info')
                for mode in ('plan','inventory','date'):
                    p.click(f'nav button[value="{mode}"]')
                    total=int(p.inner_text('#counter').split()[-1])
                    for n in range(total):
                        p.evaluate("Promise.all([...document.images].map(i=>i.decode()))")
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                        name=p.text_content('#capture')
                        assert name.startswith(str(width)+'-') and name not in seen
                        seen.add(name)
                        assert p.is_visible('#slide')==(mode!='date')
                        for target,pos in [('left','0'),('right','100')]:
                            p.evaluate("id=>document.getElementById(id).click()",target)
                            assert p.input_value('#slide')==pos and p.is_hidden('#edge')
                        if not n:
                            if mode!='date':
                                p.locator('#slide').fill('50')
                            p.evaluate('scrollTo(0,0)')
                            p.screenshot(path=out/f'{width}-{area}-{mode}.jpg',quality=86,full_page=True)
                        p.evaluate("document.querySelector('#next').click()")
                    p.click('#prev')
                    assert p.inner_text('#counter')==f'{total} of {total}'
            assert not errors and len(seen)==43,errors
            print(width,len(seen),'pairs, 48 family checks, 0 errors',flush=True)
            p.close()
        b.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))

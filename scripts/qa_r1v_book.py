"""Review split controls, diagnostics and area resets in the standalone study."""
from qa_r1u_book import (sync_playwright, shutil, json, PLACES, Path, ArgumentParser,
                           exercise, digest)


def run(src,out):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(file=digest(src),errors=[],layouts={},splits={},views={})
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        p=b.new_page(offline=True,has_touch=True)
        p.on('pageerror',lambda e:report['errors'].append(str(e)))
        p.on('console',lambda e:report['errors'].append(e.text[:120]) if e.type=='error' else None)
        p.on('request',lambda r:report['errors'].append(r.url[:100]) if not r.url.startswith(("file:","data:","about:")) else None)
        try:
            exercise(p,src,out,True,report)
            assert len(report['layouts'])==80 and len(report['splits'])==20
            for w in [390,1320]:
                p.set_viewport_size(dict(width=w,height=1000))
                for code,key in PLACES.items():
                    p.locator(f'nav [value="{key}"]').click()
                    p.wait_for_function('s=>slug===s',arg=key)
                    assert p.locator('#probe').is_visible()==(code in ('bx','bk'))
                    assert p.locator('#base').get_attribute('aria-pressed')=='true'
                    target={'mn':'1951','qn':'1996'}.get(code,'1924')
                    p.click('#reveal')
                    p.evaluate("()=>el('late').decode()")
                    assert p.evaluate("y=>year===y && el('cut').value==='0' && el('early').style.visibility==='hidden' && el('late').src===book[slug][y]",target)
                    p.locator('#frame').screenshot(path=out/f'{w}-{code}-revealed.png')
                    p.click('#reset')
                    assert p.input_value('#cut')=='50'
                    if code in ('bx','bk'):
                        for mode in ('base','diff','rails'):
                            p.click('#'+mode)
                            p.evaluate("()=>el('probe').decode()")
                            assert p.evaluate("k=>el('probe').src===book[slug].diagnostic[k] && el('probe').naturalWidth===640",mode)
                            p.locator('#probe').screenshot(path=out/f'{w}-{code}-{mode}.png')
                    else:
                        assert p.locator('#probe').get_attribute('src') is None
                    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    p.locator('#study').screenshot(path=out/f'{w}-{code}.jpg',quality=94)
                    report['views'][f'{w}-{code}']=p.locator('#topic').inner_text()
                    if w==1320:
                        p.evaluate('window.scrollTo(0,0)')
                        p.screenshot(path=out/f'{code}.jpg',quality=92)
            assert not report['errors'],report['errors']
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('src','out'):
        parser.add_argument(name,type=Path)
    run(**vars(parser.parse_args()))

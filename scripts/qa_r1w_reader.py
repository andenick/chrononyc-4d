"""Offline checks of the private shadow reader. No navigation or external assets."""
from qa_r1v_rails import sync_playwright, shutil, Path, ArgumentParser, json, sha256


def run(src,out):
    out.mkdir(exist_ok=True,parents=True)
    result=dict(file=sha256(src.read_bytes()).hexdigest(),errors=[],cases={})
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        p=browser.new_page(offline=True,has_touch=True)
        errors=result['errors']
        p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith(('data:','about:')) else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
        def check(name,cue=False):
            row=p.evaluate("""async()=>{const im=el('image');
              await im.decode();if(!el('locator').hidden)await el('wide').decode();
              const r=im.getBoundingClientRect(), v=el('cue').getBoundingClientRect();
              return [document.documentElement.scrollWidth-innerWidth,im.naturalWidth,im.naturalHeight,v.width>0,
                Math.abs(v.width-r.width)+Math.abs(v.height-r.height),el('mode').textContent,el('fact').textContent]}""")
            result['cases'][str(w)+'/'+name]=row
            assert row[0]<=0 and min(row[1:3])>50 and row[3]==cue,(name,row)
            if cue:
                assert row[4]<.5,row
            if w==390:
                p.locator('#detail').screenshot(path=out/(name+'.jpg'),quality=94)
            if name in ('BK1-cue','MN1-1924','BX1-1924','QN3-1924','print-0','80-12-arch'):
                p.evaluate("window.scrollTo(0,0)")
                p.screenshot(path=out/(str(w)+'-'+name+'.jpg'),quality=88,full_page=True)
        try:
            p.set_content(src.read_text(),timeout=80000)
            for w in [390,320,768,1360]:
                p.set_viewport_size({'width':w,'height':960})
                for code,n in [('BK',2),('BX',4),('MN',5),('QN',5)]:
                    p.locator(f'#nav button[value="{code}"]').click()
                    assert p.locator('#object option').count()==n
                    for i in range(n):
                        p.select_option('#object',index=i)
                        key=code+str(i+1)
                        for year in ('1924','1951','2024'):
                            p.locator('#years button',has_text=year).click()
                            assert p.evaluate("([k,y])=>el('image').src===book.areas[mode].cases[select.selectedIndex].images[y] && select.value===k",[key,year])
                            assert p.locator('#marks').is_disabled()==(year!='1924')
                            check(key+'-'+year)
                            if year=='1924':
                                p.click('#marks')
                                check(key+'-cue',True)
                        p.locator('#years button',has_text='1924').click()
                p.click('button[value="LAB"]')
                for key in ['80-9','80-12','80-15','80-0','32-12','167-12']:
                    p.select_option('#object',key)
                    for k in ['arch','box']:
                        p.click(f'button[value="{k}"]')
                        assert p.evaluate("([s,k])=>el('image').src===book.times[s][k]",[key,k])
                        check(key+'-'+k)
                p.click('button[value="PAGES"]')
                for j in range(6):
                    p.select_option('#object',index=j)
                    check('print-'+str(j))
                print(w,len(result['cases']),len(errors),flush=True)
            assert not errors and len(result['cases'])==328,errors
        finally:
            (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
            browser.close()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('src','out'):
        parser.add_argument(name,type=Path)
    run(**vars(parser.parse_args()))

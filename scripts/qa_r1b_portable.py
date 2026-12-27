"""Desktop and emulated-phone checks for the four self-contained inspection tools."""
import argparse
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

from qa_r1_offline import AREAS, inspect_gallery

TOOLS=('ChronoNYC-R1B','Review','Sites','Footprints')


def gallery(p,width):
    inspect_gallery(p,width)
    assert p.evaluate("data.todo.filter(row=>row.review).length") == 32
    assert p.evaluate("data.todo.filter(row=>row.review).every(r=>r.priority==='P0')")


def history(p,width):
    for slug in AREAS:
        p.click(f'nav button[value="{slug}"]')
        assert p.locator('.strip button').count()==14
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        p.evaluate("Promise.all([...document.querySelectorAll('.strip img')].map(i=>i.decode()))")
        p.check('#shape')
        assert p.locator('#line').is_visible()
        for i in range(14):
            b=p.locator('.strip button').nth(i)
            b.click()
            assert p.input_value('#right')==b.get_attribute('value')
            p.evaluate("document.getElementById('second').decode()")
        p.select_option('#left','2018')
        p.select_option('#right','2020')
        for v in ('0','100','50'):
            p.fill('#share',v)
            assert p.locator('#rule').evaluate('r=>r.style.left')==v+'%'
        p.uncheck('#shape')


def comparisons(p,width):
    assert p.locator('#record option').count()==252
    for mode,count in [('outside',31),('edge',161),('seam',70),('',252)]:
        p.select_option('#task',mode)
        assert p.locator('#record option').count()==count
    p.fill('#query','2117970')
    assert 'outdoor courts' in p.locator('#warning').inner_text()
    p.fill('#query','nothing_matches_this')
    assert p.locator('#next').is_disabled()
    p.fill('#query','')
    for slug in [*AREAS,'separate_3029669']:
        p.select_option('#area',slug)
        if slug=='separate_3029669':
            assert p.locator('#record option').count()==1
            assert p.locator('#next').is_disabled() and p.locator('#prev').is_disabled()
        else:
            p.click('#prev')
            p.click('#next')
        p.locator('figure img').first.click()
        p.locator('dialog button').click()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    # Decode every embedded pair in small batches without using a network.
    assert p.evaluate("""async()=>{
      let n=0;
      for(const row of records) {
        const pics=row.images.map(v=>{const i=new Image();i.src=v.url;return i});
        await Promise.all(pics.map(i=>i.decode()));
        for(const i of pics)if(i.naturalWidth===448 && i.naturalHeight===224)n++;
      }
      return n;
    }""")==838


def app(p,width):
    for area in AREAS:
        if area!=AREAS[0]:
            p.click('nav a[href="#'+area+'"]')
        p.wait_for_selector(f'canvas[data-area="{area}"]')
        p.select_option('#layer','audit')
        p.click('#cycle')
        assert p.input_value('#choices')
        if area=='union_square':
            p.click('[data-year="1951"]')
            if p.locator('canvas').first.get_attribute('data-state'):
                p.wait_for_selector('canvas[data-state="ready"]')
            assert '21' in p.locator('#audit-note').inner_text()
            p.click('#damaged')
            assert 'damaged' in p.locator('#record').inner_text()
        p.select_option('#layer','outline')
        if area=='charlotte_st':
            for key in ('2117970','2088011'):
                p.fill('#find',key)
                p.select_option('#choices',index=1)
                assert 'withheld' in p.inner_text('#record')
        if area=='union_square':
            p.fill('#find','31 Union Square West')
            assert p.locator('#choices option').count()==2
            assert '1078701' in p.locator('#choices option').last.inner_text()
        if area=='astoria_33_31':
            p.fill('#find','30-98')
            p.select_option('#choices',index=1)
            assert 'status 4' in p.inner_text('#record')
        p.click('#orbit')
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if area=='eastern_pkwy':
            p.click('a.subarea')
            p.wait_for_selector('canvas[data-area="separate_3029669"]')
            assert p.is_hidden('#orbit')
            p.click('a.subarea')
            p.wait_for_selector('canvas[data-area="eastern_pkwy"]')


def run(folder,selected):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for name in selected:
            for width,height in [(390,844),(1440,900)]:
                p=browser.new_page(offline=True,viewport=dict(width=width,height=height),
                                   is_mobile=width==390,has_touch=width==390)
                errors=[]
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda c:errors.append(c.text) if c.type=='error' else None)
                url='https://private.invalid/'+name+'.html'
                def route(request):
                    if request.request.url.split('#')[0]==url and request.request.resource_type=='document':
                        request.fulfill(path=folder/(name+'.html'))
                    else:
                        errors.append(request.request.url)
                        request.abort()
                p.route('**/*',route)
                p.set_default_timeout(120000)
                p.goto(url)
                p.wait_for_selector('canvas[data-area]' if name==TOOLS[0] else 'main')
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                p.screenshot(path=folder/f'QA/{name}-{width}.png')
                [app,gallery,history,comparisons][TOOLS.index(name)](p,width)
                assert not errors, errors
                print(name,width,len(errors),'errors',flush=True)
                p.close()
        browser.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--only',nargs='+',choices=TOOLS,default=TOOLS)
    args=parser.parse_args()
    run(args.folder,args.only)

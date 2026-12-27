"""Replay municipal contradictions in the built app, with old and corrected witnesses."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

# Independent expected visible years. No inference about actual occupancy.
CASES={
    'charlotte_st':{
        'bldg_bx_b2965_2010271':([2004,2005,2006,2024],[2006,2024],2005),
        'bldg_bx_b2965_2010272':([2004,2005,2006,2024],[2006,2024],2005)},
    'eastern_pkwy':{
        'bldg_bk_b1179_3029639':([1927,1928,1951,1996,2016,2019,2020,2024],[2020,2024],1996)},
    'union_square':{
        '5zhs-2jue-962095-0':([1999,2000,2003,2004,2024],[2004,2024],2000),
        'ipkp-snf6-0-0bad78b66bbcd156-0':([1999,2000,2003,2004,2024],[],2003)},
    'astoria_33_31':{
        '5zhs-2jue-922813-0':([1910,1911,1924,1941,1951,1996,2002,2003,2004,2005,2024],[2005,2024],1951),
        'ipkp-snf6-0-975a5b2b9db70176-0':([1910,1911,1924,1951,1996,2002,2003,2004,2005],[1911,1924,1951,1996,2002],1951),
        '5zhs-2jue-1255478-0':([2010,2011,2012,2013],[2013],2011),
        'ipkp-snf6-265307-1e4b1e3eac2dcf38-0':([2010,2011,2012,2013],[],2012),
        '5zhs-2jue-999004-0':([1999,2000,2007,2008],[2008],2000),
        'ipkp-snf6-595801-c099d3ff00f4ebc8-0':([1899,1900,1999,2000,2007,2008],[1900,1999],2007),
        '5zhs-2jue-989383-0':([2003,2004,2006,2007],[2007],2004)}
}


def run(root,out,before=False):
    root=root.resolve()
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    log=[]
    def route(r):
        url=urlparse(r.request.url)
        path=(root/(url.path.lstrip('/') or 'index.html')).resolve()
        if url.netloc!='review.invalid' or not path.is_relative_to(root) or not path.is_file():
            errors.append(str(url))
            r.abort()
            return
        r.fulfill(path=path)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for w,h in [(1440,900),(390,844)]:
            p=b.new_page(offline=True,viewport=dict(width=w,height=h),is_mobile=w==390,
                         has_touch=w==390,device_scale_factor=2 if w==390 else 1)
            p.route('**/*',route)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            p.set_default_timeout(30000)
            for area,tests in CASES.items():
                print(w,area,flush=True)
                p.goto('https://review.invalid/?review='+area)
                canvas=p.locator('canvas')
                p.wait_for_selector(f'canvas[data-area="{area}"][data-state="ready"]')
                p.select_option('#layer','outline')
                for uid,(years,visible,witness) in tests.items():
                    source=1951 if witness==1951 else 1996
                    p.click(f'[data-year="{source}"]')
                    p.wait_for_selector('canvas[data-state="ready"]')
                    p.select_option('#choices',value=uid)
                    for y in years:
                        p.eval_on_selector('#study-date',"""(el,y)=>{
                           el.value=y+'-07-01'; el.dispatchEvent(new Event('change'))
                        }""",y)
                        text=p.inner_text('#record')
                        shown='Outside current filter or withheld' not in text
                        assert uid in text and p.input_value('#choices')==uid
                        if not before:
                            assert (canvas.get_attribute('data-selection')=='visible')==shown
                            assert shown==(y in visible),(uid,y,text)
                        entry=dict(area=area,width=w,record=uid,source=source,year=y,
                                   visible=shown,expected=y in visible,accepted=False)
                        if y==witness:
                            p.evaluate("async()=>{for(let i=0;i<3;i++)await new Promise(requestAnimationFrame)}")
                            name=f'{w}-{area}-{uid}-{y}.png'
                            frame=p.screenshot(path=out/name)
                            entry.update(frame=name,sha256=hashlib.sha256(frame).hexdigest(),text=text)
                        log.append(entry)
                assert not errors,errors
            p.close()
        b.close()
    diff=sum(r['expected']!=r['visible'] for r in log)
    assert bool(diff)==before
    (out/'timing.json').write_text(json.dumps(log,indent=2)+'\n')
    print(len(log),'checks',diff,'mismatches',sum('frame' in r for r in log),'frames, 0 browser errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--before',action='store_true')
    run(**vars(cli.parse_args()))

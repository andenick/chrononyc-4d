"""Replay actual private Vite pages and save review frames. Never signs off history."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

CASES = {'charlotte_st':'1565','eastern_pkwy':'3347227','union_square':'1017788','astoria_33_31':'4008898'}


def run(root, out, quick=False):
    root=root.resolve()
    out.mkdir(exist_ok=True,parents=True)
    # Check the exact bytes that will be sampled, including non-deployable images.
    for slug in CASES:
        doc=json.loads((root/'review'/slug/'scene.json').read_text())
        assert set(doc['images'])=={'1924','1947','1951','1996','2024'}
        for image in doc['images'].values():
            assert hashlib.sha256((root/image['path']).read_bytes()).hexdigest()==image['sha256']
    log=[]
    errors=[]

    def route(r):
        url=urlparse(r.request.url)
        path=(root/(url.path.lstrip('/') or 'index.html')).resolve()
        if url.netloc!='review.invalid' or not path.is_relative_to(root) or not path.is_file():
            errors.append(str(url))
            r.abort()
            return
        r.fulfill(path=path)

    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for width,height in [(1440,900),(390,844)]:
            p=browser.new_page(offline=True,viewport={'width':width,'height':height},
                               is_mobile=width==390,has_touch=width==390,device_scale_factor=1 if width==1440 else 2)
            p.route('**/*',route)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            p.set_default_timeout(25000)
            for area,needle in CASES.items():
                print(width,area,flush=True)
                p.goto('https://review.invalid/?review='+area)
                p.wait_for_selector('canvas[data-area="'+area+'"]')
                canvas=p.locator('#review-scene')

                def save(label):
                    if canvas.get_attribute('data-state'):
                        p.wait_for_selector('canvas[data-state="ready"]')
                        assert canvas.get_attribute('data-displayed-year') == p.inner_text('#vintage').split()[0]
                    p.evaluate('''async n=>{for(let i=0;i<n;i++)await new Promise(requestAnimationFrame)}''',2 if quick else 32)
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    draws=int(canvas.get_attribute('data-draws'))
                    assert 0<draws<250
                    file=out/f'{width}-{area}-{label}.png'
                    data=p.screenshot(path=file)
                    assert not errors,errors
                    log.append(dict(area=area,width=width,label=label,sha256=hashlib.sha256(data).hexdigest(),
                                    draws=draws,frame=file.name,accepted=False))

                for year in ([1924] if quick else [1924,1947,1951,1996,2024]):
                    p.click(f'[data-year="{year}"]')
                    assert str(year)==p.locator('#vintage').inner_text()
                    save(str(year))
                    if not quick:
                        p.select_option('#layer','outline')
                        p.click('#match-year')
                        if year==1947:
                            assert p.locator('#study-date').input_value()[:4]==('1941' if area in ('charlotte_st','astoria_33_31') else '1940')
                        if area=='union_square' and year==1924:
                            assert 'scan gaps' in p.locator('#source-note').inner_text()
                        save(f'{year}-outline')
                        p.select_option('#layer','photo')
                p.click('[data-year="1924"]')
                p.select_option('#layer','swipe')
                if canvas.get_attribute('data-state'):
                    p.wait_for_selector('canvas[data-state="ready"]')
                p.locator('#split').fill('41')
                left,cut,right=map(int,canvas.get_attribute("data-wipe").split(","))
                assert right>left and abs(cut-left-(right-left)*.41)<=1.1
                if not quick: save('swipe')
                p.select_option('#layer','mass')
                p.click('#latest')
                save('mass')
                p.fill('#find',needle)
                opts=p.locator('#choices option')
                assert opts.count()>1
                p.select_option('#choices',index=1)
                assert needle in p.locator('#record').inner_text()
                save('selected')
                if not quick:
                    p.select_option('#layer','outline')
                    p.click('#reset')
                    p.fill('#find','')
                    p.select_option('#choices',index=0)
                    if area=='charlotte_st':
                        p.fill('#find','charlotte_1565_ranch')
                        p.select_option('#choices',index=1)
                        assert "withheld" in p.locator('#record').inner_text()
                        p.check('#held')
                        assert "Outside" not in p.locator('#record').inner_text()
                        p.fill('#study-date','1983-06-15')
                        p.dispatch_event('#study-date','change')
                        assert "Outside" in p.locator('#record').inner_text()
                    if area=='astoria_33_31':
                        p.fill('#find','4006160072')
                        assert opts.count()==3
                        p.fill('#find','31-05 33 Street')
                        assert opts.count()==2 and '4008898' in opts.nth(1).inner_text()
            p.close()
        browser.close()
    (out/'frames.json').write_text(json.dumps(log,indent=2))
    print(len(log),'frames',len(errors),'errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--quick',action='store_true')
    args=cli.parse_args()
    run(args.root,args.out,args.quick)

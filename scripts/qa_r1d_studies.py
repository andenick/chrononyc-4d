"""Record the dated questions and milestone models in the actual private app."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright
from qa_r1_review import CASES


def run(root, out, sample=False):
    root=root.resolve()
    out.mkdir(parents=True,exist_ok=True)
    errors, log=[], []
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
            p.set_default_timeout(16000)
            for area in (['eastern_pkwy'] if sample else CASES):
                print(area,width,flush=True)
                p.goto('https://review.invalid/?review='+area)
                canvas=p.locator('#review-scene')
                p.wait_for_selector('canvas[data-area="'+area+'"]')
                data=json.loads((root/'review'/area/'scene.json').read_bytes())

                def save(bin, year, phase=None):
                    p.wait_for_selector('canvas[data-state="ready"]')
                    assert canvas.get_attribute('data-displayed-year')==year
                    selected=p.input_value('#choices')
                    assert next(r for r in data['records'] if r['id']==selected)['bin']==bin
                    assert not p.is_checked('#held')
                    assert p.is_checked('#phase')==bool(phase)
                    assert p.input_value('#study-date')[:4]==(phase or ('1941' if year=='1947' else year))
                    if phase:
                        assert phase in p.inner_text('#phase-note')
                        span={'1892':'23.6','1941':'29.3'}.get(phase,'29.6')
                        assert span+' m · rendered vertical span' in p.inner_text('#record')
                        assert 'tile metadata height' in p.inner_text('#record')
                        assert 'schematic study' in p.inner_text('#view-label')
                        assert ('Library portal width' in p.inner_text('#phase-note')) == (phase=='1941')
                        assert p.evaluate("document.querySelector('.caption').getBoundingClientRect().right < document.querySelector('#north').getBoundingClientRect().left")
                        assert int(canvas.get_attribute('data-mesh-count'))>=1
                    p.evaluate('async()=>{for(let i=0;i<5;i++)await new Promise(requestAnimationFrame)}')
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    draws=int(canvas.get_attribute('data-draws'))
                    assert 0<draws<250
                    tag=phase or year
                    name=f'{width}-{area}-{bin}-{tag}.png'
                    frame=p.screenshot(path=out/name)
                    assert not errors,errors
                    log.append(dict(frame=name,width=width,area=area,bin=bin,record=selected,
                                    model_date=p.input_value('#study-date'),year=year,
                                    reference=data['images'][year]['sha256'],phase=phase,draws=draws,
                                    note=p.inner_text('#record'),accepted=False,
                                    sha256=hashlib.sha256(frame).hexdigest()))

                for b in p.locator('[data-case]').all():
                    b.click()
                    save(b.get_attribute('data-case'),b.get_attribute('value'))
                if area=='eastern_pkwy':
                    p.select_option('#layer','mass')
                    for b in p.locator('.milestones button').all():
                        phase=b.get_attribute('value')
                        year='1951' if phase=='1941' else '1924'
                        p.click(f'[data-year="{year}"]')
                        b.click()
                        save('3029665' if phase=='1941' else '3347227',year,phase)
            p.close()
        browser.close()
    assert not errors and len(log)==(18 if sample else 38),errors
    (out/'studies.json').write_text(json.dumps(log,indent=2)+'\n')
    print(len(log),'views, max draws',max(r['draws'] for r in log),'no console/page errors')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--sample',action='store_true')
    run(**vars(parser.parse_args()))

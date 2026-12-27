"""Capture both fixed plan cameras and the separate inventory in the actual app."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from qa_r1_review import CASES


def run(root,out,paired_plans=False):
    root=root.resolve()
    out.mkdir(parents=True,exist_ok=True)
    frames=[]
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
        for w,h in [(1440,900),(390,844)]:
            p=browser.new_page(offline=True,viewport=dict(width=w,height=h),is_mobile=w==390,
                               has_touch=w==390,device_scale_factor=2 if w==390 else 1)
            p.route('**/*',route)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            p.set_default_timeout(22000)
            for area in CASES:
                print(w,area,flush=True)
                data=json.loads((root/'review'/area/'scene.json').read_bytes())
                inventory=data['inventory']
                p.goto('https://review.invalid/?review='+area)
                p.wait_for_selector(f'canvas[data-area="{area}"]')
                canvas=p.locator('canvas')
                def capture(kind,key,year):
                    p.wait_for_selector('canvas[data-state="ready"]')
                    assert canvas.get_attribute('data-displayed-year')==str(year)
                    p.evaluate("async()=>{for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}")
                    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    pose=json.loads(canvas.get_attribute('data-pose') or 'null')
                    if kind=='plan':
                        assert pose['width']==key and p.input_value('#layer')=='photo'
                        assert abs(2/pose['projection'][0]-pose['span'])<.0001
                        assert p.get_attribute('#plan-list [aria-pressed=true]','title').startswith(pose['family'])
                    else:
                        assert pose is None and p.input_value('#extra-list')==key
                        assert 'Modern record' in p.inner_text('#view-label')
                    name=f'{w}-{area}-{kind}-{key}-{year}.png'
                    image=p.screenshot(path=out/name)
                    assert not errors,errors
                    draws=int(canvas.get_attribute('data-draws'))
                    assert 0<draws<250
                    frames.append(dict(area=area,width=w,kind=kind,key=key,year=year,pose=pose,
                        canvas=canvas.bounding_box(),reference=data['images'][str(year)]['sha256'],
                        draws=draws,frame=name,sha256=hashlib.sha256(image).hexdigest(),accepted=False))
                    (out/'captures.json').write_text(json.dumps(frames,indent=2)+'\n')
                for plan,button in zip(inventory['plans'],p.locator('#plan-list button').all(),strict=True):
                    button.click()
                    for year in ([1924] if not paired_plans and plan['width']==85 else [1924,1951]):
                        p.click(f'[data-year="{year}"]')
                        capture('plan',plan['width'],year)
                if paired_plans:
                    continue
                p.click('#closer')
                assert not canvas.get_attribute('data-pose')
                p.select_option('#layer','inventory')
                for year in (2024,1924,1951):
                    if year!=2024:
                        p.click(f'[data-year="{year}"]')
                    capture('inventory',inventory['featured'],year)
                held=next((i for i in inventory['other'] if not i['paths']),None)
                if held:
                    p.fill('#extra-search',held['id'])
                    p.select_option('#extra-list',held['id'])
                    capture('inventory',held['id'],1951)
                    assert 'No geometry' in p.inner_text('#view-label')
                    assert int(canvas.get_attribute('data-draws'))==1
                p.select_option('#layer','photo')
                assert p.is_hidden('#extra') and int(canvas.get_attribute('data-draws'))==1
            p.close()
        browser.close()
    assert len(frames)==(36 if paired_plans else 62) and not errors,errors
    print(len(frames),'captures, max draws',max(f['draws'] for f in frames),'0 errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--paired-plans',action='store_true',help='All nine widths in both years at both sizes, without inventory')
    run(**vars(cli.parse_args()))

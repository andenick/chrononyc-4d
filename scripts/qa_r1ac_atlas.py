"""Check the combined offline review with an isolated browser and no remote requests."""
from pathlib import Path
from hashlib import sha256
from playwright.sync_api import sync_playwright
import sys,json,shutil


def check(file,out):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(errors=[],screens={},viewer=sha256(file.read_bytes()).hexdigest())
    errors=report['errors']
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                             args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page()
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.on('console',lambda r:errors.append(r.text) if r.type=='error' else None)
        def reject(route):
            errors.append(route.request.url[:100])
            route.abort()
        p.route('**/*',reject)
        p.set_content(file.read_text())
        def capture(id,full=True):
            f=out/(id+'.jpg')
            p.screenshot(path=f,quality=90,full_page=full)
            report['screens'][id]=sha256(f.read_bytes()).hexdigest()
            print(id,flush=True)
            assert not errors and p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth')
        try:
            for width in (1370,320,390):
                p.set_viewport_size(dict(width=width,height=850 if width>320 else 568))
                for i in range(4):
                    p.locator('nav button').nth(i).click()
                    for j in range(5):
                        p.locator('.dates button').nth(j).click()
                        p.evaluate("async()=>{for(const id of ['frame','figure'])await document.getElementById(id).decode()}")
                        assert p.locator('nav [aria-pressed=true]').count()==p.locator('.dates [aria-pressed=true]').count()==1
                        assert p.inner_text('#selection').endswith('visible' if i in (0,3) and j else 'withheld')
                        if j==0 or (j==1 and width==1370):
                            capture(f'{width}-{i}-{j}')
                    for trigger in ['#expand','#inspect']:
                        p.click(trigger)
                        p.wait_for_selector('#large')
                        p.eval_on_selector('#large','e=>e.decode()')
                        p.click('#zoom')
                        assert p.eval_on_selector('#scroll','v=>v.scrollWidth>=2*v.clientWidth')
                        if i==3 and trigger=='#inspect':capture(f'{width}-zoom',False)
                        p.click('#zoom')
                        assert p.eval_on_selector('#scroll','v=>v.scrollWidth===v.clientWidth')
                        p.keyboard.press('Escape')
                        assert not p.is_visible('#panel')
                p.click('#study')
                study=p.frame_locator('#roof')
                study.locator('body[data-ready="3d"]').wait_for()
                study.locator('#examples button').first.click()
                study.locator('#mesh').click()
                assert '2.18 m' in study.locator('#values').inner_text()
                study.locator('h1').evaluate('e=>e.ownerDocument.defaultView.scrollTo(0,0)')
                capture(f'{width}-roof',False)
                p.click('#back')
                assert not p.is_visible('#panel')
            report['passed']=True
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            print(errors)
            b.close()


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))

"""Audit the self-contained comparison and its two complementary halves."""
import sys,json,io,base64
from pathlib import Path
import numpy as np
from PIL import Image
from qa_r1af_pairs import sync_playwright,shutil,digest


def run(page,out):
    out.mkdir(parents=True)
    url='http://127.0.0.1/compare.html'
    data=json.JSONDecoder().raw_decode(page.read_text().split('const entries=',1)[1])[0]
    errors=[]
    report=dict(index=digest(page.read_bytes()),errors=errors,frames={},passed=False)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        try:
            for w in [320,1280]:
                p=b.new_page(viewport=dict(width=w,height=820))
                p.route(url,lambda r:r.fulfill(path=page,content_type='text/html'))
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
                p.on('request',lambda r:errors.append(r.url[:100]) if r.url!=url else None)
                p.context.set_offline(True)
                p.goto(url)
                for i,row in enumerate(data):
                    p.locator('nav button').nth(i).click()
                    assert p.inner_text('h1')==row['title'] and p.evaluate('innerWidth>=document.documentElement.scrollWidth')
                    def check(id,key):
                        src=p.eval_on_selector('#'+id,'async e=>{await e.decode();return e.src.split(",")[1]}')
                        assert digest(base64.b64decode(src))==row['views'][key]['sha']
                    def snap(key):
                        name=f'{w}-{i}-{key}'
                        p.evaluate('scrollTo(0,0)')
                        report['frames'][name]={'sha256':digest(p.screenshot(path=out/(name+'.jpg'),full_page=True,quality=82))}
                    check('photo','aerial')
                    check('front','scene')
                    check('preview','near')
                    snap('split')
                    images=[]
                    for cmd in ['model','air','split']:
                        p.click('#'+cmd)
                        image=p.locator('#pair').screenshot()
                        images.append(np.asarray(Image.open(io.BytesIO(image))).astype(int))
                    left,right,split=images
                    mid=left.shape[1]//2
                    assert np.array_equal(split[:,:mid-4],right[:,:mid-4])
                    assert np.array_equal(split[:,mid+4:],left[:,mid+4:])
                    assert abs(right-left).mean()>1
                    p.focus('#share')
                    p.keyboard.press('End')
                    assert p.input_value('#share')=='100'
                    p.keyboard.press('Home')
                    p.click('#earlier')
                    check('front','older')
                    snap('withheld')
                    p.click('#later')
                    check('front','scene')
                    for k in ['high','side']:
                        p.click('#'+k)
                        check('preview',k)
                        p.focus('#context')
                        p.keyboard.press('Enter')
                        check('zoom',k)
                        p.keyboard.press('Escape')
                        assert p.evaluate("document.activeElement.id=='context'")
                    snap('side')
                p.close()
            report['passed']=not errors
            assert not errors
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=1)+'\n')
            b.close()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

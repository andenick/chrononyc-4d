"""Replay all 80 research links and the four-area gallery in offline Chromium."""
import argparse
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
from qa_r1_offline import inspect_gallery


def run(file, out):
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
        for width, height in [(390,844),(1440,900)]:
            p = browser.new_page(offline=True, viewport=dict(width=width,height=height),
                                 is_mobile=width == 390,has_touch=width == 390)
            errors = []
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda c:errors.append(c.text) if c.type=='error' else None)
            url = 'https://private.invalid/Review.html'

            def route(r):
                if r.request.url != url:
                    errors.append(r.request.url)
                    r.abort()
                else:
                    r.fulfill(path=file)
            p.route('**/*',route)
            p.goto(url)
            inspect_gallery(p,width)
            p.fill('#query','xyzzy_no_hits')
            assert p.is_disabled('#goto')
            p.fill('#query','')
            assert p.locator('#jump option').count() == 80
            checks=p.evaluate("""()=>{
              let n=0,s=0;
              for(const row of data.todo){
                get('jump').value=row.id;get('goto').click();
                const li=get(row.id);
                if(!li || document.activeElement!==li || get('area').value!==row.area ||
                  get('shot').value!==row.camera_ids.split(' ')[0] ||
                  !li.textContent.includes(row.review.finding)) throw Error(row.id);
                const b=li.querySelector('button');
                if(b){
                  b.click(); if(b.getAttribute('aria-expanded')!=='true')throw Error(row.id);
                  s++;
                }
                if(document.documentElement.scrollWidth>innerWidth) throw Error('Overflow '+row.id);
                n++;
              }
              return [n,s]
            }""")
            assert checks == [80,48]
            for area in ['BX','BK','MN','QN']:
                p.fill('#query','F-'+area)
                p.click('#goto')
                p.evaluate("document.querySelector('#requirements li:focus').scrollIntoView({block:'center'})")
                p.screenshot(path=out/f'finding-{area}-{width}.png')
            assert not errors,errors
            print(width,checks,'0 browser errors',flush=True)
            p.close()
        browser.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    run(args.file,args.out)

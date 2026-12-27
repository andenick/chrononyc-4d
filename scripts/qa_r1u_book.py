"""Verify the visible split using actual Chromium reference frames, with no outside requests."""
from io import BytesIO
import shutil
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
from r1u_book import YEARS, PRINTS, Path, json, digest, ArgumentParser

PLACES = dict(bx='charlotte_st',bk='eastern_pkwy',mn='union_square',qn='astoria_33_31')


def diff(early, late, mix):
    if early.shape != late.shape or early.shape != mix.shape:
        raise ValueError('Frame sizes changed')
    center = early.shape[1]//2
    left, right = slice(0,center-5),slice(center+5,None)
    errors = [int(np.any(mix[:,side]!=ref[:,side],axis=-1).sum()) for side,ref in [(left,early),(right,late)]]
    wrong = [int(np.any(mix[:,side]!=ref[:,side],axis=-1).sum()) for side,ref in [(left,late),(right,early)]]
    return errors,wrong


def frame(page,x):
    page.locator('#cut').evaluate('(v,n)=>{v.value=n;v.dispatchEvent(new Event("input"))}',x)
    raw=page.locator('#frame').screenshot()
    return np.array(Image.open(BytesIO(raw)).convert('RGB'))


def exercise(page,src,out,light,report):
    page.goto("about:blank")
    page.set_content(src.read_text(),timeout=90000)
    page.wait_for_selector('#early[src]')
    order=[(320,760),(390,844),(768,1000),(1440,1100)]
    prefix='light' if light else 'full'
    for w,h in order:
        page.set_viewport_size(dict(width=w,height=h))
        for code,slug in PLACES.items():
            page.locator('nav button[value="'+slug+'"]').click()
            page.wait_for_function('s=>slug===s',arg=slug)
            page.evaluate("async()=>Promise.all(['wide','early'].map(k=>el(k).decode()))")
            assert page.locator('#archive').is_visible()==(slug in PRINTS)
            if slug in PRINTS:
                page.locator('summary').click()
                page.locator('#plate').evaluate('i=>i.decode()')
            if w in (390,1440):
                page.screenshot(path=out/f'{prefix}-{w}-{code}.jpg',quality=92,full_page=True)
            for yr in YEARS:
                page.get_by_role('button',name=yr,exact=True).click()
                page.locator('#late').evaluate('i=>i.decode()')
                info=page.evaluate("""()=>{let r=el('frame').getBoundingClientRect(),s=el('surround').getBoundingClientRect(),m=el('mark').getBoundingClientRect();
                 return [document.documentElement.scrollWidth-innerWidth,Math.abs(r.width-r.height*book[slug].ratio),
                    Math.abs(s.width*4/9-m.width),Math.abs(s.height*4/9-m.height),year,el('late').src===book[slug][year]]}""")
                assert max(info[:4])<1 and info[4:]==[yr,True],info
                key=f'{prefix}-{w}-{code}-{yr}'
                report['layouts'][key]=info
                if w!=(390 if light else 1440):
                    continue
                if yr==YEARS[0]:
                    first=frame(page,100)
                    Image.fromarray(first).save(out/f'{prefix}-{code}-early.png')
                last=frame(page,0)
                mid=frame(page,50)
                errors,wrong=diff(first,last,mid)
                report['splits'][key]=dict(errors=errors,wrong=wrong)
                assert errors==[0,0] and min(wrong)>1000,(key,errors,wrong)
                for name,img in [('late',last),('split',mid)]:
                    Image.fromarray(img).save(out/f'{prefix}-{code}-{yr}-{name}.jpg',quality=93)
            page.locator('#cut').focus()
            page.keyboard.press('End')
            assert page.input_value('#cut')=='100'
            page.click('#reset')
            assert page.input_value('#cut')=='50'
            page.get_by_role('button',name='1924',exact=True).click()
            if slug in PRINTS:
                page.locator('summary').click()
    page.evaluate("location.hash='missing'")
    page.wait_for_function("slug==='charlotte_st'")


def run(full,light,out):
    out.mkdir(parents=True,exist_ok=True)
    report={'files':[digest(f) for f in [full,light]],'errors':[],'layouts':{},'splits':{}}
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        page=b.new_page(offline=True,has_touch=True)
        page.on('pageerror',lambda e:report['errors'].append(str(e)))
        page.on('console',lambda e:report['errors'].append(e.text[:120]) if e.type=='error' else None)
        page.on('request',lambda r:report['errors'].append(r.url[:100]) if not r.url.startswith(("file:","data:","about:")) else None)
        try:
            for path in (light,full):
                exercise(page,path,out,path==light,report)
            assert len(report['layouts'])==160 and len(report['splits'])==40 and not report['errors'],report['errors']
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for k in ('full','light','out'):
        parser.add_argument(k,type=Path)
    args=parser.parse_args()
    run(args.full,args.light,args.out)

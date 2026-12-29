"""Verify the survey comparison at handset and monitor sizes."""
from pathlib import Path
import argparse
import json
import shutil
from playwright.sync_api import sync_playwright
from city_frames import private_root, digest
from qa_city_compare import serve


def test(page,touch,width,out):
    page.set_default_timeout(60000)
    find=page.locator
    stage=find('#stage')
    def click(key):
        (find('#'+key).tap if touch else find('#'+key).click)()
    def ready(key,y,mode):
        page.wait_for_selector(f'#stage[data-area="{key}"][data-year="{y}"][data-mode="{mode}"][data-ready=yes]')
    def shot(label):
        page.screenshot(path=out/f'{width}-{label}.png')
        if page.evaluate('document.documentElement.scrollWidth>innerWidth+1'):
            raise ValueError('Overflow')
    def show():
        stage.evaluate("el=>el.scrollIntoView({block:'center'})")
    ready('union_square',2024,'plan')
    shot('home')
    click('survey')
    ready('union_square',1924,'survey')
    shot('divide')
    if stage.get_attribute('data-survey')!='divide':
        raise ValueError('Expected split')
    track=find('#split')
    track.focus()
    track.press('End')
    if stage.get_attribute('data-survey')!='historic':
        raise ValueError('Keyboard')
    click('context')
    if not track.is_disabled():
        raise ValueError('Context slider enabled')
    shot('context')
    click('divide')
    if touch:
        box=track.bounding_box()
        track.tap(position=dict(x=round(box['width']*.72),y=16))
        if int(track.input_value())<=50:
            raise ValueError('Touch slider')
    else:
        track.press('ArrowLeft')
        if track.input_value()!='49':
            raise ValueError('Arrow key')
    click('next')
    ready('astoria_33_31',1924,'survey')
    click('y2024')
    ready('astoria_33_31',2024,'survey')
    click('historic')
    show()
    shot('astoria')
    click('orbit')
    ready('astoria_33_31',2024,'orbit')
    if stage.get_attribute('data-volumes')!='506' or find('#surveyTools').is_visible():
        raise ValueError('3D')
    show()
    shot('orbit')
    for k in ['charlotte_st','eastern_pkwy','MN0401','QN1301','QN8492','SI9591-2']:
        page.evaluate("key=>location.hash=key+'/1924/survey/dated'",k)
        ready(k,1924,'survey')
        click('divide')
        show()
        shot(k)
        if k=='MN0401':
            if find('#surveySources a').count()!=4:
                raise ValueError('Expect two contributors and two context sheets')
            find('#surveyCard').scroll_into_view_if_needed()
            shot('sources')
        if k=='QN8492' and 'missing' not in find('#message').inner_text():
            raise ValueError('Missing scan')
    page.fill('#search','zz-no-record')
    if find('#surveyCard').is_visible() or not find('#survey').is_disabled():
        raise ValueError('Stale panel')
    page.fill('#search','')
    ready('union_square',1924,'survey')


def run(reader,folder,widths):
    out=private_root(folder)
    out.mkdir(parents=True,exist_ok=True)
    raw=reader.read_bytes()
    errors=[]
    http=serve(raw)
    url=f'http://127.0.0.1:{http.server_port}/'
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                     args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            for width in widths:
                touch=width<600
                p=b.new_page(viewport=dict(width=width,height=812 if touch else 960),service_workers='block',has_touch=touch,is_mobile=touch)
                p.on('pageerror',lambda e:errors.append(str(e)[:200]))
                p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
                p.on('request',lambda r:errors.append(r.url[:120]) if r.url.startswith('http') and not r.url.startswith(url) else None)
                p.goto(url,timeout=90000)
                test(p,touch,width,out)
                p.close()
                print(width,flush=True)
            b.close()
        if errors:
            raise ValueError(errors)
        report=dict(html=digest(raw),passed=True,widths=widths,errors=errors,
                    screens={path.name:digest(path.read_bytes()) for path in sorted(out.glob('*.png'))})
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    finally:
        http.shutdown()


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('reader',type=Path)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--widths',type=int,nargs='+',default=[360,390,1360])
    run(**vars(cli.parse_args()))

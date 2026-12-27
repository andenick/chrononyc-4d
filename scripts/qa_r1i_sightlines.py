"""Local browser exercise of fixed, revised and blocked study cameras."""
from argparse import ArgumentParser
from base64 import b64decode
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
from threading import Thread

from playwright.sync_api import sync_playwright
from r1i_sightlines import ROOT,RUN,YEARS,digest,require

CONTROL="""([control,value])=>{
  const el=document.getElementById(control);
  if(control==='mode'||control==='years')el.querySelector('button[value="'+value+'"]').click();
  else if(el.type==='checkbox'){if(el.checked!==value)el.click()}
  else if(el.tagName==='BUTTON')el.click();
  else {
    el.value=String(value);
    el.dispatchEvent(new Event(control==='angle'?'input':'change'));
  }
  return JSON.parse(document.getElementById('scene').dataset.sample);
}"""
CAPTURE="""key=>{
  const c=document.getElementById(key);
  return [JSON.parse(document.getElementById('scene').dataset.sample),c.toDataURL().split(',')[1]];
}"""


def check(page,url,slug,folder):
    page.set_default_timeout(60000)
    page.goto(url+'?verify=1#'+slug)
    page.wait_for_selector('#scene[data-state=ready]')
    spec=RUN['areas'][slug]
    rows=[]
    def setval(key,val=None):
        return page.evaluate(CONTROL,[key,val])
    def capture(role,canvas='scene'):
        r,encoded=page.evaluate(CAPTURE,canvas)
        require(r['slug']==slug and not r['accepted'] and 0<r['calls']<250,'Invalid screen')
        frame=f"{len(rows):03d}-{role}-{r['view']}-{r['mode']}-{r['id']}-{r['year']}.png"
        buf=b64decode(encoded)
        (folder/frame).write_bytes(buf)
        rows.append(dict(**r,role=role,canvas=canvas,frame=frame,sha256=digest(buf)))
        return rows[-1]
    def screen(name,w,h):
        page.set_viewport_size(dict(width=w,height=h))
        require(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Overflow')
        page.screenshot(path=folder/(name+'.jpg'),full_page=True,quality=93)
    for key in ('old','study','context'):
        data=b64decode(page.locator('#mesh-'+key).text_content())
        require(len(data)%36==0 and data,'Mesh buffer')
        (folder/(key+'.f32')).write_bytes(data)
        if key!='context':
            png=b64decode(page.locator('#surface-'+key).text_content())
            (folder/(key+'.png')).write_bytes(png)
    screen('opening',1380,915)
    for angle in range(0,360,30):
        setval('angle',angle)
        for mode in ['study','old','points','both','section']:
            setval('mode',mode)
            row=capture('orbit')
            require(row['view']=='o'+str(angle) and mode==row['mode'],'Orbit control')
    for angle in range(330,-1,-30):
        setval('angle',angle)
        setval('survey','4920')
        for mode in ['section','points','both']:
            setval('mode',mode)
            capture('earlier')
    print(slug,len(rows),'orbit frames',flush=True)
    for key in spec['poses']:
        setval('pose',key)
        for layer in ('9306','4920'):
            setval('survey',layer)
            for mode in (['study','old','points','both'] if layer=='9306' else ['points','both']):
                setval('mode',mode)
                r=capture('pose')
                require((r['view'],r['mode'],r['id'])==(key,mode,layer),'Wrong site')
            if not page.is_disabled('#grade'):
                setval('grade',True)
                capture('raised')
                setval('grade',False)
        setval('mode','study')
        setval('context',False)
        capture('isolated')
    if slug=='eastern_pkwy':
        setval('angle',45)
        setval('mode','section')
        for layer in ('9306','4920'):
            setval('survey',layer)
            capture('stair')
    setval('survey','9306')
    setval('pose','study')
    setval('mode','study')
    setval('ray',False)
    setval('outline',False)
    for year in YEARS:
        setval('years',year)
        a=capture('source','plan')
        setval('streets',True)
        setval('outline',True)
        b=capture('map','plan')
        require(a['sha256']!=b['sha256'],'Plan unchanged')
        setval('outline',False)
        setval('streets',False)
    for k in ['levels','ray','streets','outline']:
        setval(k,True)
    n=int(page.locator('#spotCount').text_content().split()[-1])
    for i in range(n):
        r=capture('spot','plan')
        require(r['spot'],'Missing selected control')
        setval('nextSpot')
    require(len(set(r['spot'] for r in rows if r['role']=='spot'))==n,'Duplicate spot')
    first=page.locator('#spot').text_content()
    page.locator('#prevSpot').press('Enter')
    page.locator('#nextSpot').press('Space')
    require(page.locator('#spot').text_content()==first,'Spot wrap')
    for w,h in ((320,650),(390,844),(844,390),(1024,760),(1440,900)):
        screen('layout-'+str(w),w,h)
    page.locator('#plan').click(position={'x':80,'y':80})
    capture('tap','plan')
    setval('levels',False)
    page.locator('#angle').press('ArrowRight')
    require(page.input_value('#pose')=='orbit','Keyboard')
    setval('mode','both')
    prior=capture('prior')
    page.evaluate("""()=>{window.lost=document.getElementById('scene').getContext('webgl2')
        .getExtension('WEBGL_lose_context');window.lost.loseContext()}""")
    page.wait_for_selector('[data-state=paused]',state='attached')
    require(not page.is_visible('#scene') and page.is_visible('#interrupt'),'Lost context')
    screen('paused',1440,900)
    page.evaluate('window.lost.restoreContext()')
    page.wait_for_selector('[data-state=ready]')
    after=capture('recovered')
    require(after['sha256']==prior['sha256'],'Recovery changed output')
    print(slug,len(rows),'frames,',n,'spots. Keyboard and recovery passed.',flush=True)
    (folder/'frames.json').write_text(json.dumps(rows,indent=1)+'\n')


def touch(browser,url,out):
    """Navigate the shipped route with instrumentation disabled."""
    page=browser.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True)
    errors=[]
    page.on('request',lambda r:errors.append(r.url[:140]) if not r.url.startswith(url) else None)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text[:300]) if m.type=='error' else None)
    page.goto(url)
    for i,slug in enumerate(['union_square','charlotte_st','eastern_pkwy','astoria_33_31','union_square']):
        if i:
            page.locator(f'#areas button[value="{slug}"]').tap()
        page.wait_for_function("""s=>JSON.parse(document.getElementById('scene')?.dataset.sample||'{}').slug===s""",arg=slug)
        require(page.locator('#mesh-old').count()==0 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Debug or overflow')
        r,data=page.evaluate(CAPTURE,'scene')
        path=next((out/slug).glob('*-orbit-'+r['view']+'-both-9306-2024.png'))
        require(b64decode(data)==path.read_bytes(),'Uninstrumented scene drift')
        page.locator('#mode button[value=points]').tap()
        page.locator('#mode button[value=both]').tap()
        require(page.evaluate(CAPTURE,'scene')[1]==data,'Opaque state leaked into overlay')
        page.locator('#mode button[value=section]').tap()
        require(page.evaluate(CAPTURE,'scene')[0]['mode']=='section','Section tap')
        page.locator('#years button[value="1924"]').tap()
        require(page.evaluate(CAPTURE,'plan')[0]['year']=='1924','Year tap')
        print(slug,path.name,'touch pass',flush=True)
    page.close()
    require(not errors,str(errors))


def run(web,out,slugs,touch_only=False):
    require(not out.resolve().is_relative_to(ROOT),'Keep captures outside repo')
    class Host(SimpleHTTPRequestHandler):
        def log_message(self,*_):
            pass
        def do_GET(self):
            if self.path.split('?')[0]=='/Sightlines.html':
                super().do_GET()
            else:
                self.send_error(404)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=web))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/Sightlines.html'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                                   args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        if touch_only:
            touch(browser,url,out)
        for slug in ([] if touch_only else slugs or RUN['areas']):
            require(slug in RUN['areas'],'Bad area')
            folder=out/slug
            folder.mkdir(parents=True,exist_ok=True)
            page=browser.new_page()
            errors=[]
            page.on('request',lambda r:errors.append(r.url[:140]) if not r.url.startswith(url) else None)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('console',lambda m:errors.append(m.text[:300]) if m.type=='error' else None)
            check(page,url,slug,folder)
            page.close()
            require(not errors,str(errors))
            files={f.name:digest(f.read_bytes()) for f in sorted(folder.iterdir()) if f.name!='browser.json'}
            (folder/'browser.json').write_text(json.dumps(dict(browser=browser.version,errors=errors,
                app=digest((web/'Sightlines.html').read_bytes()),files=files,accepted=False),indent=1)+'\n')
        browser.close()
    server.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('web',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('slugs',nargs='*')
    cli.add_argument('--touch-only',action='store_true')
    run(**vars(cli.parse_args()))

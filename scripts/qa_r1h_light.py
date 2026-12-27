"""Read the private daylight WebGL buffers, including the blocked cameras."""
import argparse
import base64
import json
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import shutil
from threading import Thread
from playwright.sync_api import sync_playwright
from r1h_light import DESIGN,ROOT,digest,require

SELECT="""([mode,value])=>{
  const c=document.getElementById('frame');
  const button=document.getElementById(mode);
  if(mode==='hours')document.querySelector('[data-h="'+value+'"]').click();
  else if(button.tagName==='BUTTON'||button.type==='checkbox')button.click();
  else{button.value=value;button.dispatchEvent(new Event("change"))}
  return JSON.parse(c.dataset.sample);
}"""


def exercise(p,host,slug,out,design):
    area=design['areas'][slug]
    p.goto("about:blank")
    p.set_viewport_size(dict(width=1320,height=835))
    p.goto(host+'/Light.html?paired=1#'+slug)
    p.wait_for_selector('#frame[data-state="ready"]')
    def choose(key,value=None):
        return p.evaluate(SELECT,[key,value])
    rows=[]
    watch={}
    def take(role):
        meta,content=p.evaluate('''()=>{const c=document.getElementById("frame");
            return [JSON.parse(c.dataset.sample),c.toDataURL().split(",")[1]]}''')
        img=base64.b64decode(content)
        require(meta['slug']==slug and not meta['accepted'],'Unexpected site')
        pose=meta['view']
        key='plan' if pose=='photo' else pose
        fixed=[meta[x] for x in ('position','aim','projection')]
        require(watch.setdefault(key,fixed)==fixed,'Pose changed')
        tag='-'.join(str(meta[x]) for x in ['iso','view','hour','condition','photo'])
        name=f'{len(rows):03d}-{role}-{tag}.png'
        (out/name).write_bytes(img)
        rows.append(dict(**meta,role=role,frame=name,sha256=digest(img)))
        return rows[-1]
    def shot(name):
        p.screenshot(path=out/(name+'.jpg'),full_page=True,quality=93)
    shot('open')
    if slug in ('charlotte_st','union_square'):
        take('hip' if slug=='union_square' else 'footprint')
        choose('roof')
        old=take('flat' if slug=='union_square' else 'old')
        choose('roof')
        again=take('returned')
        require(again['sha256']==rows[0]['sha256']!=old['sha256'],'Roof change')
    for width,height in ((320,568),(390,844),(844,390)):
        p.set_viewport_size(dict(width=width,height=height))
        require(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Overflow')
        shot('layout-'+str(width))
    p.set_viewport_size(dict(width=1320,height=835))
    choose('photo')
    choose('source','1924')
    probe=choose('date',area['extra'][-1] if area['extra'] else design['dates'][0])
    require(probe['photo']=='1924' and probe['view']=='photo','Study date substituted an aerial')
    choose('source','2024')
    choose('detail')
    for iso in design['dates']+area['extra']:
        choose('source','1951' if iso.startswith('1941') else '2024')
        choose('date',iso)
        if iso.startswith('2026') and not p.is_checked('#trees'):
            choose('trees')
        require(p.is_disabled('#trees')==iso.startswith('1941'),'Date gate')
        for pose in ['high']+(['eye'] if 'eye' in area else []):
            choose(pose)
            for hour in design['hours']:
                choose('hours',hour)
                for condition in design['conditions']:
                    choose('condition',condition)
                    sample=take('matrix')
                    require((sample['view'],sample['iso'],sample['hour'],sample['condition'])==
                            (pose,iso,hour,condition),'Stale state')
                    if condition=='dry':
                        before=sample['sha256']
                choose('condition','dry')
                require(take('repeat')['sha256']==before,'Dry did not return')
        choose('detail')
        choose('condition','station')
        for hour in design['hours']:
            choose('hours',hour)
            take('detail')
        choose('hours',12)
        choose('isolate')
        take('isolated')
        choose('isolate')
        print(slug,iso,len(rows),'states',flush=True)
    choose('date','2026-07-15')
    choose('condition','dry')
    if p.is_checked('#trees'):
        choose('trees')
    for epoch in ('1924','1951','1996','2024'):
        choose('source',epoch)
        choose('photo')
        raw=take('photo')
        require(raw['photo']==epoch and raw['buildings']==0 and raw['trees']==0,'Extra data on photo')
        choose('plan')
        take('overlay')
        if slug in ('charlotte_st','union_square'):
            choose('roof')
            take('baseline')
            choose('roof')
    choose('detail')
    choose('trees')
    before=take('loss')
    p.evaluate('''()=>{window.ext=document.querySelector("canvas").getContext("webgl2").getExtension("WEBGL_lose_context");
        window.ext.loseContext()}''')
    p.wait_for_selector('[data-state=paused]',state='attached')
    require(p.is_disabled('#high') and not p.is_visible('#frame'),'Stale view during loss')
    shot('paused')
    p.evaluate("window.ext.restoreContext()")
    p.wait_for_selector('[data-state=ready]')
    after=take('restored')
    require(after['sha256']==before['sha256'],'Recovery changed pixels')
    (out/'frames.json').write_text(json.dumps(rows,indent=1)+'\n')
    p.click('#back')
    p.wait_for_selector(f'canvas[data-area="{slug}"][data-state="ready"]')
    p.click('#light')
    p.wait_for_selector('#frame[data-state=ready]')
    require(p.input_value('#area')==slug,'Navigation changed area')
    print(slug,len(rows),'recovery and paired navigation passed',flush=True)


def run(web,out,areas):
    require(not out.resolve().is_relative_to(ROOT),'Private folder only')
    out.mkdir(parents=True,exist_ok=True)
    design=json.loads((DESIGN/'design.json').read_bytes())
    class Host(SimpleHTTPRequestHandler):
        def log_message(self,*_):
            pass
        def do_GET(self):
            if self.path.split('?')[0] in ('/index.html','/Light.html'):
                super().do_GET()
            else:
                self.send_error(404)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=web))
    Thread(target=server.serve_forever,daemon=True).start()
    host='http://127.0.0.1:'+str(server.server_port)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=[
            '--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for slug in areas or design['areas']:
            errors=[]
            page=browser.new_page()
            page.set_default_timeout(120000)
            page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:errors.append(r.url) if not r.url.startswith((host+'/','blob:'+host+'/')) else None)
            dest=out/slug
            dest.mkdir(exist_ok=True)
            exercise(page,host,slug,dest,design)
            page.close()
            require(not errors,str(errors))
            (dest/'browser.json').write_text(json.dumps(dict(errors=errors,browser=browser.version,
                light=digest((web/'Light.html').read_bytes()),scene=digest((web/'index.html').read_bytes()),
                frames=digest((dest/'frames.json').read_bytes()),accepted=False),indent=2)+'\n')
        browser.close()
    server.shutdown()
    print('No external requests, console or page errors')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('web',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('areas',nargs='*')
    run(**vars(cli.parse_args()))

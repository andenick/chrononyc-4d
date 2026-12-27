"""Compare a live split to separate native, normal and forced-ground renders."""
from qa_r1af_pairs import (clock,setup,ThreadingHTTPServer,Thread,partial,Host,sync_playwright,
                           shutil,digest,PROBE,Path,json,b64decode,sys)
from r1af_surface import split
import numpy as np
from PIL import Image

# No shader recompilation. Only force the existing uniform on one control frame.
PROBE = PROBE[:PROBE.index(' gl.shaderSource=function')]+PROBE[PROBE.index(' const programs='):]
PROBE = PROBE.replace("if(loc.uR1Test){","if(loc.uInspectAerial){")
VIEW={'phone':('BX',320,640,1),'dense':('BK',390,844,2),'desktop':('BK',1160,760,1),'hold':('reserve',1160,760,1)}
SHOT="""async mode=>{
    window.testMode=mode;
    for(let i=0;i<3;i++)await new Promise(requestAnimationFrame);
    const e=id=>document.getElementById(id), c=e('viewport-canvas'),g=e('source-grip');
    return {buf:c.toDataURL('image/png').split(',')[1], ground:window.ground,
      overflow:document.documentElement.scrollWidth-innerWidth,ratio:devicePixelRatio,
      label:e('aerial-status').textContent,mode:e('models-on-aerial').checked,
      option:!!e('models-on-aerial').getClientRects().length,focus:document.activeElement.id,
      status:e('hud-tiles-stats').textContent,text:g.getAttribute('aria-valuetext'),
      inventory:c.dataset.inventory, idle:c.dataset.idle};
}"""


def run(root,out,groups):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    result=dict(index=digest((root/'index.html').read_bytes()),errors=errors,frames={},scores={},passed=False)
    def save():
        (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as srv,sync_playwright() as pw:
        Thread(target=srv.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{srv.server_port}/'
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        result['browser']=browser.version
        try:
            for group in groups:
                site,w,h,ratio=VIEW[group]
                p=browser.new_page(viewport=dict(width=w,height=h),device_scale_factor=ratio,reduced_motion='reduce')
                p.add_init_script(PROBE)
                p.set_default_timeout(180000)
                p.on('pageerror',lambda r:errors.append(str(r)))
                p.on('console',lambda r:errors.append(r.text[:450]) if r.type=='error' else None)
                p.on('request',lambda r:errors.append(r.url[:150]) if not r.url.startswith((url,'data:','blob:')) else None)
                setup(p,url,site)
                clock(p,'feb')
                toggle=p.locator('#compare-source')
                overlay=p.locator('#models-on-aerial')
                grip=p.locator('#source-grip')
                inspect=p.locator('#inspect-aerial')

                def shot(label,forced=False,screen=False):
                    key=group+'-'+label
                    rec=p.evaluate(SHOT,'photoWithModels' if forced else 'normal')
                    path=out/(key+'.png')
                    data=b64decode(rec.pop('buf'))
                    path.write_bytes(data)
                    rec['sha256']=digest(data)
                    if screen:
                        rec['page']=digest(p.screenshot(path=out/(key+'.jpg'),quality=94))
                    result['frames'][key]=rec
                    print(key,rec['idle'],rec['label'],rec['status'],flush=True)
                    save()
                    assert not errors and rec['idle']=='yes' and not rec['overflow']
                    ref=result['frames'][group+'-normal']
                    assert rec['inventory']==ref['inventory']
                    for k in ['projectionMatrix','viewMatrix','modelMatrix']:
                        assert rec['ground'][k]==ref['ground'][k]
                    if label=='models':
                        assert rec['mode'] and rec['option'] and 'Models right' in rec['label']
                        assert 'models on aerial' in rec['text']
                    with Image.open(path) as im:
                        return np.asarray(im.convert('RGB'))

                def check(label,actual,left,right):
                    score=split(actual,left,right,ratio,w<=390)
                    result['scores'][group+'-'+label]=score
                    save()
                    assert all(s['passed'] for s in score.values()),score

                assert not overlay.is_visible()
                base=shot('normal')
                control=shot('control',True)
                inspect.check()
                aerial=shot('image')
                inspect.uncheck()
                toggle.check()
                assert grip.is_visible() and p.evaluate('document.activeElement.id')=='source-grip'
                check('split',shot('split',screen=True),aerial,base)
                overlay.focus()
                p.keyboard.press('Space')
                assert overlay.is_checked() and p.is_disabled('#ortho-opacity') and p.is_disabled('#streetscape-slider')
                check('models',shot('models',screen=True),aerial,control)
                grip.press('Escape')
                assert not overlay.is_visible() and not overlay.is_checked() and not p.is_disabled('#ortho-opacity')
                assert p.evaluate('document.activeElement.id')=='compare-source'
                check('return',shot('return'),base,base)
                if group=='phone':
                    for other in ('#toggle-loupe','#inspect-aerial','#shadow-study'):
                        toggle.check()
                        overlay.check()
                        p.locator(other).check()
                        assert not overlay.is_visible() and not overlay.is_checked() and not grip.is_visible()
                        p.locator(other).uncheck()
                        assert not p.is_disabled('#streetscape-slider')
                if group=='phone':
                    p.click('[data-ortho="1924"]')
                    p.wait_for_selector('#aerial-status[data-state=ready][data-image="1924"]')
                    inspect.check()
                    old=shot('early')
                    inspect.uncheck()
                    toggle.check()
                    overlay.check()
                    assert 'grayscale' in p.inner_text('#aerial-status')
                    for v in (100,0):
                        p.eval_on_selector('#colorize-slider',"(x,v)=>{x.value=v;x.dispatchEvent(new Event('input'))}",v)
                        compare=shot('gray'+str(v),screen=True)
                        check('gray'+str(v),compare,old,None)
                    p.click('[data-ortho="0"]')
                    assert not overlay.is_checked() and not grip.is_visible()
                p.close()
            result['passed']=True
        except Exception as exc:
            errors.append(repr(exc))
            p.screenshot(path=out/'failure.jpg',quality=94)
            raise
        finally:
            save()
            browser.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:] or list(VIEW))

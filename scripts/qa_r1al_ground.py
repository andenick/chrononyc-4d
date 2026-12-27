"""Read production pilot canvases. Deliberately repeat clock, viewport and orbit changes."""
from pathlib import Path
from base64 import b64decode
import json,sys
from qa_r1af_pairs import (Host,ThreadingHTTPServer,partial,Thread,digest,
                            sync_playwright,shutil,STABLE)
from qa_r1ak_ground import PROBE,SHOT

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtyeighth'
PLAN=json.loads((DATA/'design.json').read_bytes())


# Count only submissions targeting the displayed canvas. Three complete frames per reading.
COUNT=PROBE.replace("const program=this.getParameter(this.CURRENT_PROGRAM)", """
     if(window.sampleDraws!==undefined)window.sampleDraws++;
     const program=this.getParameter(this.CURRENT_PROGRAM)""")
assert COUNT!=PROBE
METER=SHOT.replace('window.skips=0;', 'window.sampleDraws=0;window.skips=0;').replace(
    'stats:el(', 'mainDraws:window.sampleDraws,stats:el(')


def run(site,root,slug,legacy=False,meter=False,count=False):
    root.mkdir(parents=True,exist_ok=False)
    errors=[]
    result=dict(index=digest((site/'index.html').read_bytes()),errors=errors,area=slug,
                controls={},events={},pages={},passed=False)
    def save():
        (root/'report.json').write_text(json.dumps(result,indent=1)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
            args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        result['browser']=b.version
        def size(key):
            w,h=PLAN[key]
            return dict(width=w,height=h)
        try:
            p=b.new_page(viewport=size('viewport'))
            p.set_default_timeout(180000)
            p.add_init_script(COUNT if meter or count else PROBE)
            p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:','blob:')) else None)
            p.goto(url+'?pilot='+slug+'&audit=1')
            p.wait_for_selector('#aerial-status[data-state=ready]')
            p.locator('#era-presets button').filter(has_text='2026').first.click()
            def settle():
                p.evaluate('()=>{window.stable=null;window.testMode="all"}')
                p.wait_for_function(STABLE)
            def page(key):
                result['pages'][key]=digest(p.screenshot(path=root/(key+'.jpg'),quality=90))
            def clock(hour):
                p.evaluate("""([day,hour])=>{
                  for(const [id,v] of [['doy-slider',day],['hour-slider',hour]]){
                    const i=document.getElementById(id);i.value=v;
                    i.dispatchEvent(new Event('input',{bubbles:true}));
                  }
                }""",[PLAN['day'],hour])
                settle()
            def check(key,fresh=True):
                if fresh:p.click('#check-ground')
                r=p.locator('#ground-reading').evaluate('e=>({...e.dataset,text:e.textContent})')
                result['controls'][key]=r
                page(key)
                print(key,r,flush=True)
                save()
            def frame(key,mode):
                rec=p.evaluate(METER if meter or count else SHOT,mode)
                png=b64decode(rec.pop('buffer'))
                (root/(key+'.png')).write_bytes(png)
                rec.update(area=slug,sha256=digest(png))
                result['events'][key]=rec
                if mode in ('all','image'):page(key)
                print(key,rec['stats'],rec['image'],flush=True)
                save()
                assert rec['idle']=='yes' and rec['clock']==PLAN['clock'] and rec['year']==PLAN['year'] and not errors
            if meter:
                clock(13)
                def click(selector):
                    p.eval_on_selector(selector,"e=>{if(e.disabled)throw Error('Unavailable'); e.click()}")
                click('#above-ground')
                settle()
                for year in PLAN['years']:
                    click(f'[data-ortho="{year}"]')
                    p.wait_for_selector(f'#aerial-status[data-state=ready][data-image="{year}"]')
                    settle()
                    frame(f'{year}-all','all')
                    click('#inspect-aerial')
                    frame(f'{year}-image','image')
                    click('#inspect-aerial')
                for key in ('low','high'):
                    click('#above-ground')
                    settle()
                    frame(key,'all')
            else:
                clock(12)
                check('initial')
                clock(13)
                check('after-clock',False)
                check('before-resize')
                p.set_viewport_size(size('resize'))
                settle()
                check('after-resize',False)
                if not legacy:
                    p.set_viewport_size(size('viewport'))
                    settle()
                    p.click('#above-ground')
                    settle()
                    for year in PLAN['years']:
                        p.click(f'[data-ortho="{year}"]')
                        p.wait_for_selector(f'#aerial-status[data-state=ready][data-image="{year}"]')
                        settle()
                        key=str(year)
                        check(key+'-check')
                        for mode in ['all','tag','repeat','image']:
                            if mode=='image':
                                p.locator('#inspect-aerial').check()
                                assert not p.inner_text('#ground-reading') and p.is_disabled('#check-ground')
                            frame(key+'-'+mode,mode)
                        p.locator('#inspect-aerial').uncheck()
                    settle()
                    p.click('#above-ground')
                    settle()
                    frame('low','all')
                    p.evaluate("""()=>{const b=document.querySelector('#above-ground');b.click();b.click()}""")
                    settle()
                    frame('rapid','all')
                    clock(13)
                    frame('redraw','all')
                    p.click('#above-ground')
                    settle()
                    frame('high','all')
            assert not errors
            result['passed']=True
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],'--legacy' in sys.argv,'--meter' in sys.argv,'--count' in sys.argv)

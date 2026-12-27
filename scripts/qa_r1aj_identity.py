"""Inject valid, misdated local assets on loopback only."""
import json, sys
from pathlib import Path
from qa_r1af_pairs import (Host,ThreadingHTTPServer,Thread,partial,digest,
                           sync_playwright,shutil,STABLE,b64decode)


def run(root,out,before):
    out.mkdir(parents=True)
    errors=[]
    report=dict(index=digest((root/'index.html').read_bytes()),errors=errors,cases={})
    def save():
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as srv,sync_playwright() as pw:
        Thread(target=srv.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{srv.server_port}/'
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        report['browser']=browser.version
        for area in ('eastern_pkwy','charlotte_st'):
            for mode in (['both'] if before else ['both','texture','channel','manifest']):
                key=area+'-'+mode
                case=report['cases'][key]=dict(injected=[],states={})
                p=browser.new_page(viewport=dict(width=1160,height=760),reduced_motion='reduce')
                p.set_default_timeout(90000)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda e:errors.append(e.text[:500]) if e.type=='error' else None)
                p.on('request',lambda r:errors.append(r.url[:150]) if not r.url.startswith((url,'data:','blob:')) else None)
                def swap(path):
                    def intercept(route):
                        case['injected'].append(path)
                        if mode=='manifest':
                            doc=json.loads((root/path).read_bytes())
                            layer=next(l for l in doc['layers'] if l['year']==1996)
                            layer['bw_url']=layer['color_url']=f'./maps/{area}/ortho_2024_native.ktx2'
                            route.fulfill(json=doc)
                        else:
                            wrong=path.replace('1996','2024').replace('1924','1951')
                            route.fulfill(path=root/wrong)
                    p.route(url+path,intercept,times=1)
                if mode=='manifest':
                    swap(f'maps/{area}/maps_manifest.json')
                elif mode=='channel':
                    swap(f'maps/{area}/ortho_1924_color.ktx2')
                else:
                    swap(f'maps/{area}/ortho_1996_native.ktx2')
                    if mode=='both':
                        swap(f'orthos/{area}_1996.png')
                p.goto(url+'?pilot='+area+'&audit=1')
                p.wait_for_selector('#aerial-status[data-state=ready]')
                p.wait_for_function(STABLE)
                p.locator('#inspect-aerial').check()
                def select(year,name):
                    p.click(f'[data-ortho="{year}"]')
                    p.wait_for_function("""y=>{const d=document.getElementById('aerial-status').dataset;
                      return d.state==='error'||(d.state==='ready'&&Number(d.image)===y)}""",arg=year)
                    if p.get_attribute('#aerial-status','data-state')=='ready' and not p.is_checked('#inspect-aerial'):
                        p.check('#inspect-aerial')
                    p.wait_for_function(STABLE)
                    s=p.evaluate("""async()=>{
                       for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
                       const c=document.getElementById('viewport-canvas'), a=document.getElementById('aerial-status');
                       return {state:a.dataset.state,image:+a.dataset.image,text:a.textContent,
                         inspect:document.getElementById('inspect-aerial').checked,
                         pixels:c.toDataURL('image/png').split(',')[1]};
                    }""")
                    data=b64decode(s.pop('pixels'))
                    s['hash']=digest(data)
                    (out/(key+'-'+name+'.png')).write_bytes(data)
                    p.screenshot(path=out/(key+'-'+name+'.jpg'),quality=91)
                    case['states'][name]=s
                    save()
                    return s
                year=1924 if mode=='channel' else 1996
                bad=select(year,'swap')
                if mode=='both':
                    if not before:
                        retry=select(year,'retry')
                    real=select(2024,'actual')
                    ok=(bad['image']==1996 and bad['hash']==real['hash']) if before else (
                        bad['state']=='error' and bad['image']==0 and retry['image']==1996
                        and retry['inspect'] and 'PNG' not in retry['text'] and retry['hash']!=real['hash'])
                    ok=ok and real['image']==2024 and real['inspect']
                else:
                    ok=bad['image']==year and 'PNG' in bad['text'] and bad['inspect']
                case['expected']=ok and len(case['injected'])==(2 if mode=='both' and not before else 1)
                print(key,case,flush=True)
                save()
                p.close()
        browser.close()
        srv.shutdown()
    report['reproduced' if before else 'passed']=not errors and all(c['expected'] for c in report['cases'].values())
    save()
    assert report['reproduced' if before else 'passed']


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]=='before')

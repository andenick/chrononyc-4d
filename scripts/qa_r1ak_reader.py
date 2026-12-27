"""Read the smallest controls and exercise both dimensions of note filtering."""
import sys
from qa_r1ac_areas import (Path,json,Host,ThreadingHTTPServer,Thread,partial,sync_playwright,shutil)
from r1ae_field import SITES,sha

CHECKS="""({live,scopes})=>{
  const q=s=>document.querySelector(s);
  const primary=q(live?'#archive-filter':'#filter'), secondary=q(live?'#archive-scope':'#observation-scope');
  const choose=(el,v)=>{
    el.value=v;
    if(el.value!==v)throw Error('Missing filter '+v);
    el.dispatchEvent(new Event('change',{bubbles:true}));
  };
  const results={};
  for(const filter of ['all','report',live?'trace':'locator']){
    choose(primary,filter);
    for(const kind of ['',...scopes]){
      choose(secondary,kind);
      results[filter+'-'+kind]=[...document.querySelectorAll(live?'.archive-entry > strong':'#questions .observation')].map(n=>n.textContent);
    }
  }
  choose(primary,'empty');
  if(!secondary.disabled||secondary.value!=='')throw Error('Impossible empty state');
  choose(primary,'all');
  if(secondary.disabled)throw Error('Scope stuck');
  return results;
}"""


def run(site,atlas,out):
    out.mkdir(parents=True)
    errors=[]
    frames={}
    result=dict(index=sha(site/'index.html'),atlas=sha(atlas),errors=errors,checks={},frames=frames,passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as srv,sync_playwright() as pw:
        Thread(target=srv.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{srv.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        def save():
            (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
        def snap(label):
            path=out/(label+'.jpg')
            p.screenshot(path=path,quality=93)
            assert not errors and p.evaluate("innerWidth>=document.documentElement.scrollWidth"),errors
            frames[label]=dict(sha256=sha(path))
            save()
        try:
            for live in (False,True):
                for i,area in enumerate(SITES):
                    key=('live-' if live else 'offline-')+area
                    print(key,flush=True)
                    catalog=json.loads((site/'review/archive'/(area+'.json')).read_bytes())
                    notes=[n for q in catalog['rows'] for n in q['notes']]
                    p=b.new_page(viewport=dict(width=320,height=740),reduced_motion='reduce')
                    p.set_default_timeout(60000)
                    p.on('pageerror',lambda e:errors.append(str(e)))
                    p.on('console',lambda e:errors.append(e.text[:180]) if e.type=='error' else None)
                    p.on('request',lambda r:errors.append(r.url[:150]) if not r.url.startswith((url,'data:','blob:')) else None)
                    if live:
                        p.goto(url+'?review='+area+'&reader=1')
                        p.wait_for_selector('#m-map[data-state=ready]')
                        p.click('.archive-toggle')
                    else:
                        p.route(url+'atlas.html',lambda r:r.fulfill(path=atlas,content_type='text/html'))
                        p.goto(url+'atlas.html')
                        p.context.set_offline(True)
                        p.locator('nav button').nth(i).click()
                    for j,c in enumerate(catalog['cards']):
                        n=4 if c['key']=='bronx213' else 3
                        if c['key'] not in ('eagle1893.jpg','v107','bronx213','lease895','cross.png','Street.png'):
                            continue
                        if live:
                            p.select_option('#archive-select',str(j))
                            p.wait_for_selector('#archive article[data-state=ready]')
                        else:
                            p.select_option('#reference',c['key'])
                        trigger='.archive-enlarge' if live else '#open'
                        p.focus(trigger)
                        p.keyboard.press('Enter')
                        button='.scan-stop' if live else '#stop'
                        panel='.scan-reader section' if live else '#scroll'
                        p.wait_for_function("()=>document.querySelector('dialog[open] img')?.naturalWidth>0")
                        for step in range(n):
                            target=p.inner_text(button)
                            p.focus(button)
                            p.keyboard.press('Enter')
                            assert p.locator(panel).evaluate("e=>e===document.activeElement&&e.getAttribute('aria-label').startsWith("+json.dumps(target)+")")
                            label=key+'-'+c['key']+'-'+str(step)
                            snap(label)
                            rec=p.locator(panel).evaluate("""e=>{
                               const img=e.querySelector('img'), a=img.getBoundingClientRect(),r=e.getBoundingClientRect();
                               if(r.right>innerWidth||r.left<0||r.bottom>innerHeight)throw Error('Overflow');
                               const k=img.naturalWidth/a.width;
                               return [r.left,r.top,r.right,r.bottom,a.x,a.y,a.width,a.height,
                                 (r.left-a.left)*k,(r.top-a.top)*k,(r.right-a.left)*k,(r.bottom-a.top)*k]
                            }""")
                            frames[label].update(label=target,bounds=rec,source=c['sha256'])
                            if target=='Whole entry':
                                _,x,y,w,h=c['box']
                                left,top,right,bottom=rec[-4:]
                                assert left<=x+1 and top<=y+1 and right>=x+w-1 and bottom>=y+h-1,rec
                        p.keyboard.press('Escape')
                        p.wait_for_selector(trigger+':focus')
                    if live:
                        p.click('.archive-tabs button:last-child')
                    else:
                        p.locator('#ledger').evaluate("e=>e.open=true")
                        p.click('#reset')
                    checks=p.evaluate(CHECKS,dict(live=live,scopes=list(catalog['scopes'])))
                    assert len(checks)==18
                    for pair,actual in checks.items():
                        availability,scope=pair.split('-')
                        expected=[n['observation'] for n in notes if (not scope or n['scope']==scope) and
                            (availability=='all' or bool(n.get('trace'))==(availability!='report'))]
                        assert expected==actual,(key,pair,len(expected),len(actual))
                    result['checks'][key]={k:len(v) for k,v in checks.items()}
                    if area=='union_square':
                        p.fill('#archive-search' if live else '#search','1974 shopper survey')
                        p.locator('#archive details summary' if live else '#questions details summary').first.click()
                        p.wait_for_timeout(350)
                        fix=p.locator('.archive-correction' if live else '.correction')
                        assert 'spring 1975' in fix.inner_text()
                        fix.evaluate("e=>e.scrollIntoView({block:'center'})")
                        snap(key+'-correction')
                    p.close()
            result['passed']=not errors
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

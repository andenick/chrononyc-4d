"""Verify the offline coverage grid against source catalogs and inspect the narrow reader."""
import sys
from qa_r1ac_areas import (Path,json,Host,ThreadingHTTPServer,Thread,partial,
                            sync_playwright,shutil)
from r1ae_field import SITES,sha

FIND="""buttons=>buttons.map(b=>{
  const {area,group}=b.dataset;
  const n=+b.textContent;
  if(b.disabled)return [area,group,n,null];
  b.click();
  const rows=[...document.querySelectorAll('#questions details')];
  const entries=rows.map(row=>[row.dataset.id,[...row.querySelectorAll('.observation')].map(x=>x.textContent)]);
  document.querySelector('#back-grid').click();
  if(document.activeElement!==b)throw Error("Lost return focus");
  return [area,group,n,entries];
})"""


def expected(data,field,kind):
    result=[]
    for value in dict.fromkeys(q[field] for q in data[SITES[0]]):
        for area in SITES:
            found=[]
            for q in data[area]:
                if q[field]!=value:
                    continue
                notes=[n['observation'] for n in q['notes'] if
                       (bool(n.get('trace'))==(kind=='locator') if kind in ('locator','report') else n.get('scope')==kind)]
                if notes or (not q['notes'] and kind=='empty'):
                    found.append([q['id'],notes])
            result.append([area,value,len(found),found or None])
    return result


def run(site,atlas,out):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    data={k:json.loads((site/f'review/archive/{k}.json').read_bytes())['rows'] for k in SITES}
    scopes=json.loads((site/f'review/archive/{SITES[0]}.json').read_bytes()).get('scopes',{})
    result=dict(index=sha(site/'index.html'),atlas=sha(atlas),frames={},errors=errors,checks={},passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        def page(width):
            p=b.new_page(viewport=dict(width=width,height=850),reduced_motion='reduce')
            p.on('console',lambda e:errors.append(e.text[:150]) if e.type=='error' else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:','blob:')) else None)
            p.set_default_timeout(30000)
            return p
        def snap(key):
            path=out/(key+'.jpg')
            p.screenshot(path=path,quality=92)
            result['frames'][key]=dict(sha256=sha(path))
            assert p.evaluate('innerWidth>=document.documentElement.scrollWidth') and not errors,errors
        def row(key):
            p.click('.paving-row summary')
            el=p.locator('.paving-row')
            el.evaluate("""async e=>{
              await Promise.all([...e.querySelectorAll('img')].map(i=>i.decode()));
              e.scrollIntoView({block:'center'});
            }""")
            bounds=el.evaluate("""e=>[...e.querySelectorAll('img')].map(i=>{
              const f=i.parentElement.getBoundingClientRect(),r=i.getBoundingClientRect();
              return {crop:[f.left,f.top,f.right,f.bottom],bounds:[r.x,r.y,r.width,r.height]};
            })""")
            assert len(bounds)==4
            for entry in bounds:
                x,y,r,b=entry['crop']
                assert min(x,y)>=0 and r<=width and b<=850 and b-y>=18,entry
            snap(key)
            result['frames'][key]['strips']=bounds
        try:
            for width in [320,1280]:
                p=page(width)
                p.route(url+'atlas.html',lambda r:r.fulfill(path=atlas,content_type='text/html'))
                p.goto(url+'atlas.html')
                p.context.set_offline(True)
                p.click('#show-grid')
                for field in ('period','question'):
                    for kind in ('empty','report','locator',*scopes):
                        key=f'{width}-{field}-{kind}'
                        print(key,flush=True)
                        p.select_option('#axis',field)
                        p.select_option('#availability',kind)
                        p.locator('#coverage').evaluate("e=>e.scrollIntoView({block:'start'})")
                        snap(key)
                        actual=p.locator('#coverage-grid button').evaluate_all(FIND)
                        assert actual==expected(data,field,kind),key
                        result['checks'][key]=dict(cells=len(actual),active=sum(r[2]>0 for r in actual),
                            questions=sum(r[2] for r in actual),observations=sum(len(n) for r in actual for _,n in r[3] or []))
                p.locator('nav button').nth(3).click()
                row(str(width)+'-offline')
                p.close()
                p=page(width)
                p.goto(url+'?review=astoria_33_31&reader=1')
                p.wait_for_selector('#m-map[data-state=ready]')
                p.click('.archive-toggle')
                p.wait_for_selector('#archive article[data-state=ready]')
                row(str(width)+'-live')
                p.close()
            p=page(320)
            for area in SITES:
                p.goto(url+'?review='+area+'&reader=1')
                p.wait_for_selector('#m-map[data-state=ready]')
                p.click('.archive-toggle')
                p.click('.archive-tabs button:last-child')
                for option in ('empty','report','trace',*scopes):
                    if option in scopes and p.locator('#archive-scope').count():
                        p.select_option('#archive-filter','all')
                        p.select_option('#archive-scope',option)
                    else:
                        p.select_option('#archive-filter',option)
                    expected_notes=[n['observation'] for q in data[area] for n in q['notes']
                                    if (bool(n.get('trace'))==(option=='trace') if option in ('report','trace')
                                        else n.get('scope')==option)]
                    if option in scopes:
                        reasons=[scopes[option]+' · '+n['reason'] for q in data[area] for n in q['notes'] if n['scope']==option]
                        assert p.locator('.archive-reason').all_text_contents()==reasons
                        if reasons:
                            p.locator('#archive details summary').first.click()
                            p.locator('.archive-reason').first.evaluate("e=>e.scrollIntoView({block:'center'})")
                            snap(area+'-'+option)
                    assert p.locator('.archive-entry > strong').all_text_contents()==expected_notes
                p.select_option('#archive-filter','all')
                if p.locator('#archive-scope').count():
                    p.select_option('#archive-scope','')
                term=dict(charlotte_st='1510',union_square='mounted',astoria_33_31='asphalt',eastern_pkwy='gate house')[area]
                p.fill('#archive-search',term)
                s=p.locator('#archive details summary').first
                s.focus()
                p.keyboard.press('Enter')
                p.wait_for_timeout(180)
                box=s.bounding_box()
                assert box['y']>=0 and box['y']+box['height']<=300,box
                snap(area+'-heading')
            result['passed']=True
        finally:
            b.close()
            (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

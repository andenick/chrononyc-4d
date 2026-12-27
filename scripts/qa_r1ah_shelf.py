"""Validate archive and map independence in Chromium, including rejected scan bytes."""
from qa_r1ac_areas import (Path, json, Host, ThreadingHTTPServer, Thread, partial,
                           ready, change, sync_playwright, shutil, CASES)
import sys
from r1ae_field import sha


def run(site,out,draft=False):
    out.mkdir(parents=True,exist_ok=False)
    errors=[]
    results=dict(index=sha(site/'index.html'),errors=errors,frames={},checks={},passed=False)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
             args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        results['browser']=b.version
        def save():
            (out/'report.json').write_text(json.dumps(results,indent=2)+'\n')
        try:
            for slug,(uid,steps) in CASES.items():
                data=json.loads((site/'review/archive'/f'{slug}.json').read_bytes())
                for width,reader in ([(1280,False),(320,True)] if draft else [(1280,False),(320,True),(390,False)]):
                    p=b.new_page(viewport={'width':width,'height':840 if width>400 else 760},reduced_motion='reduce')
                    label=f'{slug}-{width}'
                    print(label,flush=True)
                    result=results['checks'][label]={}
                    p.set_default_timeout(45000)
                    seen=[]
                    p.on('console',lambda e:errors.append(e.text[:240]) if e.type=='error' else None)
                    p.on('pageerror',lambda e:errors.append(str(e)))
                    p.on('request',lambda r:seen.append(r.url.split('archive/')[1]) if r.url.startswith(url+'review/archive/') else
                         None if r.url.startswith((url,'data:','blob:')) else errors.append(r.url[:200]))
                    def wait():
                        if reader:
                            p.wait_for_selector('#m-map[data-state=ready]')
                        else:
                            ready(p)
                    def state():
                        return p.evaluate("""()=>{
                          const item=id=>document.getElementById(id);
                          if(item('m-map'))return [item('m-index').value,item('m-date').value,item('m-status').textContent];
                          const c=item('review-scene');
                          return [c.dataset.selectedId,c.dataset.selection,c.dataset.camera,item('study-date').value];
                        }""")
                    def snap(key):
                        name=label+'-'+key
                        path=out/(name+'.jpg')
                        p.screenshot(path=path,quality=90)
                        overflow=p.evaluate('document.documentElement.scrollWidth-innerWidth')
                        results['frames'][name]=dict(sha256=sha(path),overflow=overflow,state=state())
                        assert not errors and overflow==0,(name,errors,overflow)
                    p.goto(url+'?review='+slug+('&reader=1' if reader else ''))
                    wait()
                    if not reader:
                        p.select_option('#layer','outline')
                        wait()
                        p.click('[data-year="1924"]')
                        change(p,'1924-07-01')
                        p.select_option('#choices',uid)
                        wait()
                        for _ in range(steps):
                            p.click('#closer')
                        wait()
                    def geometry():
                        # Horizontal overflow alone missed a fixed-height 2D reader
                        # section that let text flow behind the following button.
                        return p.evaluate("""()=>{
                          const rect=e=>e.getBoundingClientRect();
                          const a=document.querySelector("#archive");
                          return {gap:rect(a.nextElementSibling).top-rect(a).bottom,
                            content:rect(a).bottom-rect(document.querySelector("#archive-body")).bottom};
                        }""")
                    base=state()
                    assert not seen and (reader or base[1]=='withheld')
                    p.click('.archive-toggle')
                    displayed='#archive article[data-state=ready]'
                    p.wait_for_selector(displayed)
                    assert len(seen)==2 and seen[0]==slug+'.json'
                    for i,card in enumerate(data['cards']):
                        if i:
                            p.select_option('#archive-select',str(i))
                            p.wait_for_selector(displayed)
                        assert seen[-1]==card['path'].split('/')[-1]
                        assert p.inner_text('#archive h2')==card['title'] and state()==base
                        actual=p.evaluate("""async()=>{
                            const img=document.querySelector('#archive img');
                            const data=await (await fetch(img.src)).arrayBuffer();
                            return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
                              x=>x.toString(16).padStart(2,'0')).join('');
                        }""")
                        assert actual==card['sha256']
                        expected=sum(any(t['sha256'] in card['witnesses'] or t['sha256'] in card.get('related',[]) for t in n.get('trace',[])) for q in data['rows'] for n in q['notes'])
                        assert (draft or expected) and p.locator('.archive-entry').count()==expected
                        if width!=390:
                            p.locator('#archive-select').evaluate("e=>e.scrollIntoView({block:'center'})")
                        else:
                            p.locator('#archive-select').focus()
                            p.wait_for_timeout(250)
                        bounds=geometry()
                        result['bounds'+str(i)]=bounds
                        assert min(bounds.values())>=-1,bounds
                        snap('plate'+str(i))
                        p.click('.archive-enlarge')
                        p.wait_for_selector('dialog.scan-reader[open]')
                        p.wait_for_function('document.querySelector(".scan-reader img").naturalWidth>0')
                        snap('zoom'+str(i))
                        if card['key']=='parks169':
                            p.click('dialog.scan-reader[open] button:last-child')
                            snap('line')
                        if card['key']=='comparison.jpg':
                            p.click('dialog.scan-reader[open] button:nth-child(2)')
                            snap('statue')
                        p.keyboard.press('Escape')
                        p.wait_for_selector('.archive-enlarge:focus')
                    assert len(seen)==1+len(data["cards"])
                    result['first']=seen.copy()
                    p.click('.archive-tabs button:last-child')
                    p.wait_for_selector('#archive-search:focus')
                    search=p.locator('#archive-search')
                    assert p.locator('#archive details').count()==120
                    n=sum(len(q['notes']) for q in data['rows'])
                    assert p.locator('.archive-entry').count()==n
                    for option in ('source','empty','trace'):
                        p.select_option('#archive-filter',option)
                        result[option]=p.locator('#archive details').count()
                    assert result['empty']+result['source']==120
                    result['notes']=n
                    search.fill('000000NORESULT')
                    assert not p.locator('#archive details').count()
                    search.fill('')
                    p.select_option('#archive-filter','all')
                    term=dict(charlotte_st='1510',union_square='mounted',astoria_33_31='asphalt',eastern_pkwy='gate house')[slug]
                    search.fill(term)
                    q=p.locator('#archive details').first
                    q.locator('summary').focus()
                    p.keyboard.press('Enter')
                    p.wait_for_timeout(180)
                    if width>400:
                        q.locator("summary").evaluate("e=>e.scrollIntoView({block:'center'})")
                    result['matches']=p.locator('.archive-entry').count()
                    assert all(term in note.lower() for note in p.locator('.archive-entry').all_text_contents())
                    assert min(geometry().values())>=-1
                    snap('notes')
                    # The matching question may have more than one attached source.
                    target=p.locator('details:has(.entry-source)').first
                    target.evaluate('e=>e.open=true')
                    trigger=target.locator('.entry-source').first
                    trigger.click()
                    p.wait_for_selector('dialog.scan-reader[open]')
                    p.wait_for_function('document.querySelector(".scan-reader img").naturalWidth>0')
                    snap('direct')
                    p.keyboard.press('Escape')
                    p.wait_for_selector('.entry-source:focus')
                    assert search.input_value()==term
                    assert state()==base
                    p.click('.archive-toggle')
                    assert p.is_hidden('#archive-body') and not p.locator('#archive img').count()
                    if width==1280:
                        # Return a valid image under an incorrect digest, then retry.
                        p.route('**/'+data['cards'][-1]['path'],lambda r:r.fulfill(
                            status=200,body=(site/data['cards'][1]['path']).read_bytes()),times=1)
                        p.click('.archive-toggle')
                        p.wait_for_selector('#archive [role=alert]')
                        assert not p.locator('#archive img').count()
                        snap('rejected')
                        p.click('.archive-retry')
                        p.wait_for_selector(displayed)
                        assert state()==base
                        p.click('[data-year="1951"]')
                        wait()
                        assert state()==base and p.is_visible(displayed)
                        snap('changed')
                    assert not errors
                    p.close()
                    save()
            results['passed']=True
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),'--draft' in sys.argv)

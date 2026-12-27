"""Filter through 1810 and verify the shared regional reading without counting it toward individual sites."""
import sys
from qa_r1ac_areas import (Path,json,Host,ThreadingHTTPServer,Thread,partial,sync_playwright,shutil)
from r1ae_field import SITES,sha

from qa_r1ak_reader import CHECKS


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
                    if live:
                        p.click('.archive-tabs button:last-child')
                    else:
                        p.locator('#ledger').evaluate("e=>e.open=true")
                        p.click('#reset')

                    period='#archive-period' if live else '#period'
                    p.select_option(period,'early')
                    guide=p.locator('.early-history')
                    assert guide.is_visible()
                    guide.locator('summary').focus()
                    p.keyboard.press('Enter')
                    guide.evaluate("e=>e.scrollIntoView({block:'start'})")
                    assert guide.locator('section').count()==3
                    for source in catalog['regional']['sources']:
                        assert source['note'] in guide.inner_text() and source['url'] in guide.inner_text()
                    assert max(guide.locator('section').evaluate_all(
                        "els=>els.map(e=>e.children[2].getBoundingClientRect().top-e.children[1].getBoundingClientRect().bottom)"))<45
                    snap(key+'-context')
                    guide.locator('summary').click()
                    rows=catalog['rows'][:36]
                    assert len(rows)==36
                    notes=[n for q in rows for n in q['notes']]
                    assert guide.locator('.early-count').inner_text()==(
                        f"36 questions in this period · {sum(any(n['scope']=='site' for n in q['notes']) for q in rows)} with site evidence · "
                        f"{sum(not q['notes'] for q in rows)} without observations")
                    checks=p.evaluate(CHECKS,dict(live=live,scopes=list(catalog['scopes'])))
                    assert len(checks)==18
                    for pair,actual in checks.items():
                        availability,scope=pair.split('-')
                        expected=[n['observation'] for n in notes if (not scope or n['scope']==scope) and
                            (availability=='all' or bool(n.get('trace'))==(availability!='report'))]
                        assert expected==actual,(key,pair,len(expected),len(actual))
                    result['checks'][key]={k:len(v) for k,v in checks.items()}

                    listing='.archive-list details' if live else '#questions details'
                    assert p.locator(listing).count()==36
                    if not live:
                        empty=sum(not q['notes'] for q in rows)
                        assert p.inner_text('#counts').endswith(f'{empty} questions without observations')
                        labels=p.locator('#questions .number').all_text_contents()
                        for label,q in zip(labels,rows,strict=True):
                            n=len(q['notes'])
                            citations=sum(len(t.get('trace',[])) for t in q['notes'])
                            assert label==(f"{n} observation{'s' if n!=1 else ''} · "
                                f"{citations} citation{'s' if citations!=1 else ''}" if n else "No observations"),q['id']
                    for option in [q['period'] for q in catalog['rows'][::12]]:
                        p.select_option(period,option)
                        assert p.locator(listing).count()==12
                        assert guide.is_visible()==(option in {r['period'] for r in rows})
                    p.select_option(period,'early')
                    item=next(n for n in notes if n['report'].startswith('R1AL_'))
                    search='#archive-search' if live else '#search'
                    p.fill(search,item['observation'][:45])
                    assert p.input_value(period)=='early'
                    entry=p.locator(listing).filter(has_text=item['observation']).first
                    entry.locator('summary').focus()
                    p.keyboard.press('Enter')
                    p.wait_for_timeout(350)
                    entry.evaluate("e=>e.scrollIntoView({block:'start'})")
                    snap(key+'-entry')
                    assert item['limit'] in entry.inner_text()
                    p.fill(search,'')
                    if not live:
                        p.click('#scope')
                        assert p.locator(listing).count()==144
                        assert guide.locator('.early-count').inner_text().startswith('144 questions')
                        p.click('#scope')
                    assert p.locator(listing).count()==36
                    p.select_option('#archive-filter' if live else '#filter','empty')
                    assert p.locator(listing).count()==sum(not q['notes'] for q in rows)
                    p.locator(listing).first.evaluate("e=>e.scrollIntoView({block:'center'})")
                    snap(key+'-empty')
                    p.close()
            result['passed']=not errors
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

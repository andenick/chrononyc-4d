"""Probe every offline citation, original map receipt and zoom at two widths."""
import sys
import hashlib
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from qa_r1al_retry import Path, json, sha, sync_playwright, shutil
from r1al_pages import AREAS


def run(site,captures,html,out,extended=False,periods=False,followups=False):
    if followups:
        from r1ap_pages import WARNINGS
    out.mkdir(parents=True,exist_ok=False)
    expected=0
    errors=[]
    result=dict(index=sha(html),frames={},errors=errors,passed=False)
    class Reader(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/pages.html':
                self.send_response(204)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(html.stat().st_size))
            self.end_headers()
            with html.open('rb') as f:
                shutil.copyfileobj(f,self.wfile)
    with ThreadingHTTPServer(('127.0.0.1',0),Reader) as host,sync_playwright() as pw:
        Thread(target=host.serve_forever,daemon=True).start()
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        try:
            for w in [320,1280]:
                p=b.new_page(viewport=dict(width=w,height=820))
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda e:errors.append(e.text[:180]) if e.type=='error' else None)
                url=f'http://127.0.0.1:{host.server_port}/pages.html'
                p.on('request',lambda r:errors.append(r.url[:110]) if r.url!=url else None)
                p.goto(url,timeout=90000)
                p.context.set_offline(True)
                def digest(id):
                    src=p.eval_on_selector(id,'async e=>{await e.decode(); return e.src.split(",")[1]}')
                    return hashlib.sha256(base64.b64decode(src)).hexdigest()
                for area in AREAS:
                    p.click(f'nav [data-area="{area}"]')
                    if followups:
                        assert p.inner_text("h1")=="Search the historical record"
                    elif periods:
                        assert p.inner_text("h1")=="Read the early sources"
                    elif extended:
                        assert p.inner_text("h1")=="Reading the records"
                        assert "The 1924 map shows the study area" in p.inner_text('article')
                    print(w,area,flush=True)
                    catalog=json.loads((site/'review/archive'/(area+'.json')).read_bytes())
                    notes=[n for q in catalog['rows'] for n in q['notes'] if n['report'].startswith(('R1AO_','R1AP_') if followups else 'R1AO_' if periods else ('R1AL_','R1AM_','R1AN_') if extended else 'R1AL_')]
                    expected+=sum(len(n['trace']) for n in notes)
                    assert len(notes)==p.locator('#note option').count()
                    p.wait_for_function("()=>document.getElementById('map').hasAttribute('src')")
                    assert digest('#map')==sha(captures/(area+'-1924-1924.jpg'))
                    p.focus('#open')
                    p.keyboard.press('Enter')
                    assert p.is_visible('dialog') and digest('#large-map')==digest('#map')
                    p.keyboard.press('Escape')
                    assert p.evaluate("document.activeElement.id==='open'")
                    if periods:
                        from r1ao_pages import PAIRS
                        for pos,(image,year) in enumerate(PAIRS):
                            p.select_option('#epoch',str(pos))
                            p.wait_for_selector('#map[src]')
                            assert digest('#map')==sha(captures/f'{area}-{image}-{year}.jpg')
                            assert str(image) in p.get_attribute('#open','aria-label')
                            assert str(year) in p.inner_text('#context')
                            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                            p.eval_on_selector('#open','e=>e.scrollIntoView({block:"center"})')
                            path=out/f'{w}-{area}-map{pos}.jpg'
                            result.setdefault('views',{})[path.stem]=hashlib.sha256(p.screenshot(path=path,quality=86)).hexdigest()
                        p.evaluate("""()=>{const v=document.querySelector('#epoch')
                          for(const i of [2,3,1,4,0]){v.selectedIndex=i;v.dispatchEvent(new Event('change'))}}""")
                        p.wait_for_selector('#map[src]')
                        assert digest('#map')==sha(captures/(area+'-1924-1924.jpg'))
                    for i,n in enumerate(notes):
                        if i:
                            p.click('#next')
                        assert p.inner_text('#claim')==n['observation'] and p.inner_text('#why')==n['limit']
                        assert p.is_hidden('#extent')==(n['reason'].rstrip('.') in n['limit'])
                        for j,t in enumerate(n['trace']):
                            h=t['sha256']
                            if j:
                                el=p.locator('#sources button').nth(j)
                                el.focus()
                                p.keyboard.press('Enter')
                            assert p.text_content('#digest')==h and p.inner_text('#locator')==t['locator']
                            if extended:
                                pair=[k+1 for k,r in enumerate(n['trace']) if r.get('previous')==h]
                                earlier=[k+1 for k,r in enumerate(n['trace']) if r['sha256']==t.get('previous')]
                                assert p.is_visible('#related')==bool(pair or earlier)
                                if pair or earlier:
                                    assert ', '.join(map(str,pair or earlier)) in p.inner_text('#related')
                            if (followups and h in WARNINGS) or periods and h in {
                                '08f1b9f94809df89eaca29ab9079e05ab362af345252e6b257382b5a57565ef6',
                                '96e82c9d9e59c1b551d3564c8a7d63edaa9caa4f4376f15460bac2ff97e573f3'}:
                                assert not p.get_attribute('#sheet','src') and p.is_visible('#reveal')
                                p.focus('#reveal')
                                path=out/f'{w}-{area}-{i:02}-{j}-notice.jpg'
                                result.setdefault('notices',{})[path.stem]=hashlib.sha256(p.screenshot(path=path,quality=86)).hexdigest()
                                p.keyboard.press('Enter')
                            if t['url'].endswith('.jpg'):
                                p.wait_for_function("()=>document.getElementById('sheet').hasAttribute('src')")
                                assert digest('#sheet')==h
                                p.click('#zoom')
                                assert p.eval_on_selector('#well','e=>e.scrollWidth>e.clientWidth')
                                p.click('#zoom')
                            else:
                                assert p.is_visible('#text') and not p.is_visible('#sheet') and not p.is_visible('#zoom')
                            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                            p.evaluate('scrollTo(0,0)')
                            key=f'{w}-{area}-{i:02}-{j}'
                            path=out/(key+'.jpg')
                            p.screenshot(path=path,full_page=True,quality=79)
                            result['frames'][key]=dict(sha256=sha(path),citation=h)
                    assert p.is_disabled('#next')
                    if len(notes)>1:
                        p.click('#prev')
                        assert p.inner_text('#claim')==notes[-2]['observation']
                    else:
                        assert p.is_disabled('#prev')
                if followups:
                    p.click('#finder summary')
                    assert p.locator('#results button').count()==61
                    p.fill('#query','zznomatchzz')
                    assert 'No matches' in p.inner_text('#results')
                    for term,area in [('Sunswick','astoria_33_31'),('Hyde','union_square'),('Young','charlotte_st'),('Vanderbilt','eastern_pkwy')]:
                        p.fill('#query',term)
                        hit=p.locator('#results button').first
                        hit.focus()
                        key=hit.get_attribute('data-id')
                        path=out/f'{w}-search-{area}.jpg'
                        result.setdefault('search',{})[path.stem]=hashlib.sha256(p.screenshot(path=path,quality=86)).hexdigest()
                        p.keyboard.press('Enter')
                        assert key in p.inner_text('#flag') and p.evaluate('document.activeElement.id==="note"')
                        assert p.get_attribute(f'nav [data-area="{area}"]','aria-pressed')=='true'
                        p.click('#finder summary')
                    p.click('#reset-query')
                    p.select_option('#scope','Rejected match')
                    assert p.locator('#results button').count() and all('Rejected match' in t for t in p.locator('#results button').all_inner_texts())
                p.close()
            assert not errors and len(result['frames'])==expected and (extended or expected==104)
            result['passed']=True
        finally:
            (out/'report.json').write_text(json.dumps(result,indent=1)+'\n')
            b.close()
            host.shutdown()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:5]),extended='--readings' in sys.argv or '--periods' in sys.argv,periods='--periods' in sys.argv,followups='--followups' in sys.argv)

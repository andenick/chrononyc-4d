"""Revisit each case in the current four-area atlas with the record clock pinned to 2026 and challenge it at 1924."""
from qa_r1j_link import (Path, json, Host, ThreadingHTTPServer, Thread, partial,
                          ready, change, sync_playwright, shutil)
import hashlib,sys

CASES = {
    'charlotte_st':('bldg_bx_b2966_2010278', 2),
    'eastern_pkwy':('bldg_bk_gap_mckim_columns_1901', 0),
    'union_square':('6rrm-vxj9-1676-0', 0),
    'astoria_33_31':('5zhs-2jue-212751-0', 2),
}


def run(pack,out):
    out.mkdir(parents=True,exist_ok=True)
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    report=dict(errors=[],index=digest(pack/'index.html'),items={})
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=pack)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                             args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            for slug,(uid,steps) in CASES.items():
                p=b.new_page(viewport=dict(width=1280,height=840))
                p.on('console',lambda r:report['errors'].append(r.text) if r.type=='error' else None)
                p.on('request',lambda r:report['errors'].append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
                p.on('pageerror',lambda r:report['errors'].append(str(r)))
                p.goto(url+'?review='+slug)
                ready(p)
                p.select_option('#layer','outline')
                ready(p)
                for yr,clock in [(1924,1924),(1924,2026),(1951,2026),(1996,2026),(2024,2026)]:
                    p.click(f'[data-year="{yr}"]')
                    ready(p)
                    change(p,f'{clock}-07-01')
                    p.select_option('#choices',uid)
                    ready(p)
                    for _ in range(steps):p.click('#closer')
                    ready(p)
                    file=out/f'{slug}-{yr}-{clock}.jpg'
                    p.screenshot(path=file,quality=93)
                    state=p.eval_on_selector('#review-scene','e=>({...e.dataset})')
                    report['items'][file.name]=dict(state=state,sha256=digest(file),text=p.inner_text('#record'))
                    print(slug,yr,clock,state.get('selection'),flush=True)
                    expected='visible' if clock==2026 and slug in ('astoria_33_31','charlotte_st') else 'withheld'
                    assert p.input_value('#study-date')==f'{clock}-07-01'
                    assert state['selection']==expected
                    assert not report['errors'] and state['selectedId']==uid
                    assert p.get_attribute(f'[data-year="{yr}"]','aria-pressed')=='true'
                p.close()
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))

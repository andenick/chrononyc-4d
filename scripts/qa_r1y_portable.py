"""Verify the integrated, single HTML file with app data embedded and no network."""
from qa_r1x_portable import run,Path,digest,sys,json
from qa_r1y_cases import cohort,cases


def sheet(p,slug,out,shots):
    original=p.input_value('#choices'),p.input_value('#study-date')
    p.click('#open-unresolved')
    p.wait_for_selector('#unresolved[open][data-state=ready]')
    assert p.locator('#u-site option').count()==cohort[slug]
    records=[r['uid'] for r in cases() if r['area']==slug]
    p.select_option('#u-site',records[-1])
    trace='current' if p.is_enabled('button[data-trace=current]') else 'held'
    p.click('button[data-trace='+trace+']')
    panels=p.eval_on_selector_all('#u-grid canvas','cs=>cs.map(c=>JSON.parse(c.dataset.frame))')
    assert [f['year'] for f in panels]==[1924,1951,1996,2024]
    assert all(f['id']==records[-1] and f['trace'] for f in panels)
    file=out/(slug+'-inspector.jpg')
    p.screenshot(path=file,quality=92)
    shots[file.name]=dict(sha256=digest(file.read_bytes()),panels=panels)
    if trace=='current':
        missing=records[6 if slug=='union_square' else 12]
        p.select_option('#u-site',missing)
        assert p.get_attribute('#unresolved','data-trace')=='clean'
        assert p.is_disabled('button[data-trace=current]')
    p.keyboard.press('Escape')
    assert not p.is_visible('#unresolved') and p.evaluate('document.activeElement.id')=='open-unresolved'
    assert original==(p.input_value('#choices'),p.input_value('#study-date'))


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sheet)

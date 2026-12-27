"""Exercise the private book without WebGL or network access."""
from qa_r1q_context import Path, json, sha, ArgumentParser, sync_playwright, shutil
from r1r_section import E, read


def run(book,out):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(sha=sha(book),errors=[],checks=[],images=0)
    verified={k:read(E.parent/f'twentieth/verification/{k}.json')['areas'] for k in 'abc'}
    profiles=read(E/'section/profile.json')
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        p=b.new_page(offline=True,has_touch=True)
        p.on('pageerror',lambda e:report['errors'].append(str(e)))
        p.on('console',lambda e:report['errors'].append(e.text[:100]) if e.type=='error' else None)
        p.on('request',lambda r:report['errors'].append(r.url[:100]) if not r.url.startswith(('file:','data:')) else None)
        p.set_content(book.read_text())
        p.click('summary')
        try:
            for width in (320,390,768,1440):
                p.set_viewport_size(dict(width=width,height=930))
                for tag in ('bk','bx','mn','qn'):
                    p.tap('#'+tag)
                    for key in p.eval_on_selector('#view','s=>[...s.options].map(o=>o.value)'):
                        p.select_option('#view',key)
                        assert p.locator('#rows tr').count()==len(profiles[key]['sections'])
                        for variant in ('a','b','c'):
                            p.select_option('#method',variant)
                            count=p.locator('#cell option').count()
                            assert count==p.locator('#grid rect[data-i]').count()
                            p.select_option('#cell',str(count-1))
                            assert 'returns' in p.inner_text('#pick')
                            q=next(v for v in verified[variant].values() if key in v['poses'])
                            message=p.inner_text('#score')
                            for axis,side in [('X','east'),('Y','north')]:
                                row=q[axis]['score']
                                assert f"{row['n']} {side}-strip checks, {row['matched']} have ground" in message
                            assert 'undefined' not in message
                            p.locator('#grid rect[data-i]').first.dispatch_event('click')
                            assert p.input_value('#cell')==p.locator('#grid rect[data-i]').first.get_attribute('data-i')
                            p.eval_on_selector('#back','s=>s.decode()')
                        for n in (0,1):
                            p.tap('#alt')
                            p.press('#cut','Home' if n else 'End')
                            assert p.input_value('#cut')==str(0 if n else 100)
                            assert p.evaluate("""async()=>{await Promise.all([...document.images].map(x=>x.decode()));
                              return document.querySelector('#front').src!==document.querySelector('#back').src}""")
                        p.press('#cut','Home')
                        p.eval_on_selector('#cut','s=>{s.value=50;s.dispatchEvent(new Event("input"))}')
                        assert p.eval_on_selector('#seam','s=>s.style.left')=='50%'
                        for t in p.eval_on_selector('#source','s=>[...s.options].map(o=>o.value)'):
                            p.select_option('#source',t)
                            p.eval_on_selector('#map','s=>s.decode()')
                            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                            report['images']+=1
                            if width in (390,1440) and (t=='Wurts' or t=='Sightline' and tag!='mn'):
                                p.screenshot(path=out/f'{width}-{key}.jpg',quality=91,full_page=True)
                        report['checks'].append([width,key])
            assert len(report['checks'])==36 and report['images']==188 and not report['errors']
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('book',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    run(args.book,args.out)

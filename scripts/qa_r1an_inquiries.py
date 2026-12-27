"""Verify the questions and results of every combined filter in the local file."""
from qa_r1ac_areas import Path,json,Host,ThreadingHTTPServer,Thread,partial,sync_playwright,shutil
from r1an_inquiries import plan,sha
from itertools import product
import sys


def run(html,out):
    rows=plan()
    fields=['area','period','action']
    report=dict(index=sha(html),errors=[],frames={},checks={},passed=False)
    out.mkdir()
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=html.parent)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        url=f'http://127.0.0.1:{server.server_port}/{html.name}'
        try:
            for w in (320,1280):
                p=b.new_page(viewport=dict(width=w,height=970))
                p.set_default_timeout(90000)
                p.on('pageerror',lambda e:report['errors'].append(str(e)))
                p.on('console',lambda e:report['errors'].append(e.text[:100]) if e.type=='error' else None)
                p.on('request',lambda r:report['errors'].append(r.url[:100]) if r.url!=url else None)
                p.goto(url)
                p.context.set_offline(True)
                def snap(label):
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    key=f'{w}-{label}'
                    path=out/(key+'.jpg')
                    p.screenshot(path=path,quality=88)
                    report['frames'][key]=dict(sha256=sha(path))
                assert p.evaluate('cases')==rows
                results=p.evaluate("""()=>{
                    const entries=[...document.querySelectorAll("details")];
                    entries.forEach(d=>d.open=true);
                    if(document.documentElement.scrollWidth>innerWidth)throw Error("Overflow");
                    if(entries.some((e,i)=>![cases[i].question,cases[i].lead,cases[i].limit,cases[i].report]
                      .every(s=>e.innerText.includes(s))))throw Error("Lost text");
                    const rows=[];
                    for(const a of $("area").options)for(const p of $("period").options)for(const s of $("action").options){
                        $("area").value=a.value;$("period").value=p.value;$("action").value=s.value;
                        $("action").dispatchEvent(new Event("change"));
                        rows.push([...document.querySelectorAll("details")].map(e=>e.dataset.id));
                    }
                    return rows;
                }""")
                combos=product(*[['',*dict.fromkeys(r[k] for r in rows)] for k in fields])
                expected=[[r['id'] for r in rows if all(not val or r[k]==val for k,val in zip(fields,keys))] for keys in combos]
                assert len(expected)==80 and expected==results
                report['checks'][w]=len(results)
                p.click('#reset')
                for name in dict.fromkeys(r['area'] for r in rows):
                    p.select_option('#area',name)
                    p.locator('summary').first.focus()
                    p.keyboard.press('Enter')
                    assert p.locator('details[open]').count()==1
                    p.evaluate('scrollTo(0,0)')
                    snap(name.split()[0])
                p.fill('#find','no_such_topic')
                assert p.is_visible('#zero')
                snap('empty')
                p.click('#reset')
                assert p.evaluate('document.activeElement.id')=='area'
                p.close()
            report['passed']=not report['errors']
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=1)+'\n')
            b.close()


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

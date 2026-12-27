"""Test the offline comparison document with every captured pass and a pixel probe."""
from qa_r1p_camera import Host, ThreadingHTTPServer, partial, Thread, sync_playwright, shutil, ArgumentParser
from pathlib import Path
import json


def run(p,url,out):
    p.goto(url+'Inspect.html')
    p.wait_for_selector('#model[src]')
    p.tap('#model',position={'x':p.locator('#model').bounding_box()['width']/2,
                             'y':p.locator('#model').bounding_box()['height']/2})
    p.locator("#probe").filter(has_text="BIN 2009865").wait_for()
    p.screenshot(path=out/'cover.jpg',quality=94)
    p.click('#pair')
    assert p.input_value('#date')=='2017-07-01'
    p.click('#next')
    p.click('#prev')
    assert p.input_value('#pose')=='wide210'
    p.focus('#model')
    p.keyboard.press('ArrowUp')
    p.locator("#probe").filter(has_text="239").wait_for()
    for slug in ('bx','bk','mn','qn'):
        p.select_option('#area',slug)
        if slug=='mn':
            p.select_option('#source','mn-plate')
        if slug=='qn':
            p.select_option('#pose','plan126')
        for width in (320,390,768,1440):
            p.set_viewport_size({'width':width,'height':980})
            p.evaluate('window.scrollTo(0,0)')
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
            p.screenshot(path=out/f'{slug}-{width}.jpg',full_page=True,quality=88)
    return p.evaluate("""async ()=>{
        const report={frames:keys.length,passes:0,unique:Object.keys(data.images).length};
        for(const key of keys){
            choose(key.slice(0,2),dates(key),poses(key));
            for(const pass of ['id','depth','color']){
                $('pass').value=pass;draw();await $('model').decode();
                if(current!==data.records[key]||$('model').naturalWidth!==720||
                  $('model').src!==url(data.records[key].sha256[pass]))throw Error(key);
                report.passes++;
            }
        }
        for(const source of Object.keys(data.sources)){
            choose(source.slice(0,2),'2024-07-01','plan');
            $('source').value=source;draw();await $('ref').decode();
            if($('ref').src!==url(data.sources[source]))throw Error(source);
        }
        return report;
    }""")


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('out',type=Path)
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    errors=[]
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=a.folder)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        p=b.new_page(has_touch=True,viewport={'width':1380,'height':960})
        p.set_default_timeout(15000)
        p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'data:')) else None)
        try:
            result=run(p,url,a.out)
            assert not errors
            (a.out/'checks.json').write_text(json.dumps(dict(**result,errors=errors))+'\n')
            print(result)
        finally:
            print(errors)
            b.close()
            http.shutdown()

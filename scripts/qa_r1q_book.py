"""Private browser review for the no-WebGL book."""
import json
import sys
from pathlib import Path
from qa_r1q_context import Thread,ThreadingHTTPServer,partial,Host,sync_playwright,shutil,sha


def check(root,out):
    out.mkdir(exist_ok=True,parents=True)
    errors=[]
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as http,sync_playwright() as pw:
        url=f'http://127.0.0.1:{http.server_port}/'
        Thread(target=http.serve_forever,daemon=True).start()
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-webgl'])
        p=b.new_page(has_touch=True)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
        p.on('request',lambda r:errors.append(r.url[:70]) if not r.url.startswith((url,'data:')) else None)
        try:
            p.goto(url+'Sightlines.html')
            report={'errors':errors,'book':sha(root/'Sightlines.html'),'widths':{}}
            for w in (320,390,768,1440):
                p.set_viewport_size(dict(width=w,height=920))
                report['widths'][w]=p.evaluate('document.body.scrollWidth-innerWidth')
                p.screenshot(path=out/f'initial-{w}.jpg',quality=92,full_page=True)
            p.tap('#open')
            assert p.is_visible('#large')
            p.keyboard.press('Escape')
            p.set_viewport_size(dict(width=390,height=844))
            report['tested']=p.evaluate("""async()=>{
              const tested=[];
              for(const [key,e] of Object.entries(book.entries)){
                document.querySelector('#areas [data-key="'+e.tag+'"]').click();
                document.querySelector('#years [data-key="'+e.year+'"]').click();
                $('pose').value=e.key;
                $('pose').dispatchEvent(new Event('change'));
                if($('pose').value!==e.key||$('alt').disabled===!!e.studies)throw Error(key);
                for(const mode of e.studies?['frames','studies']:['frames']){
                  if(mode==='studies')$('alt').click();
                  await $('model').decode();
                  if($('model').src!==book.images[e[mode].color]||$('model').naturalWidth!==720)throw Error(key);
                  for(const type of ['trace','map']){
                    await $('image').decode();
                    if($('image').src!==book.images[e[mode][type]])throw Error(key);
                    $('lines').click();
                  }
                  if(document.body.scrollWidth>innerWidth)throw Error(key+' overflows');
                  tested.push(mode+'/'+key);
                }
              }
              return tested;
            }""")
            for tag in ['bx','bk','mn','qn']:
                p.tap(f'#areas [data-key="{tag}"]')
                p.screenshot(path=out/f'{tag}.jpg',full_page=True,quality=92)
            (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
            print(report['widths'],len(report['tested']),errors)
            assert max(report['widths'].values())<=0 and not errors and len(report['tested'])==67
        finally:
            b.close()
            http.shutdown()


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))

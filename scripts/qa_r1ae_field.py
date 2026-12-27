"""Read every view of the private comparison file on loopback. Request no external assets."""
from qa_r1aa import (Host, ThreadingHTTPServer, Thread, partial, digest, sync_playwright,
                     shutil, Path, json)
import sys
from PIL import Image,ImageStat


def run(file,out,offline=False):
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    report=dict(index=digest(file.read_bytes()),frames={},errors=errors)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=file.parent)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/{file.name}'
        report["offlineAfterLoad"]=offline
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        try:
            p=b.new_page(reduced_motion='reduce')
            p.set_default_timeout(90000)
            p.on('console',lambda r:errors.append(r.text[:200]) if r.type=='error' else None)
            p.on('pageerror',lambda r:errors.append(str(r)))
            p.on('request',lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,'data:')) else None)
            p.goto(url)
            if offline:
                p.context.set_offline(True)
            def snap(name):
                path=out/(name+'.jpg')
                rec=p.evaluate("""async()=>{
                  await Promise.all(['before','after','figure'].map(k=>document.getElementById(k).decode()));
                  const crop=document.getElementById('crop')||document.getElementById('plate');
                  const r=crop.getBoundingClientRect();
                  async function inspect(id){
                    const img=document.getElementById(id),r=img.getBoundingClientRect();
                    const data=Uint8Array.from(atob(img.src.split(',')[1]),c=>c.charCodeAt(0));
                    const hash=await crypto.subtle.digest('SHA-256',data);
                    return {sha256:Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join(''),
                      bounds:[r.x+scrollX,r.y+scrollY,r.width,r.height]};
                  }
                  const st=document.getElementById('stage').getBoundingClientRect();
                  return {decoded:await Promise.all(['before','after','figure'].map(inspect)),
                    bounds:[st.x+scrollX,st.y+scrollY,st.width,st.height],crop:[r.left+scrollX,r.top+scrollY,r.right+scrollX,r.bottom+scrollY],overflow:document.documentElement.scrollWidth-innerWidth,
                    site:document.getElementById('title').textContent,view:document.getElementById('view').value,
                    note:document.getElementById('note').textContent,dialog:document.querySelector('dialog').open,
                    stage:document.getElementById('stage').getBoundingClientRect().toJSON()};
                }""")
                p.screenshot(path=path,quality=89,full_page=not rec['dialog'])
                if not rec['dialog']:
                    x,y,a,b=map(round,rec['crop'])
                    with Image.open(path) as im:
                        assert 0<=x<a<=im.width and 0<=y<b<=im.height
                        thumb=im.crop((x+3,y+3,a-3,b-3)).convert('L')
                        rec['thumbnailDeviation']=round(ImageStat.Stat(thumb).stddev[0],3)
                        assert rec['thumbnailDeviation']>5, (name,rec)
                report['frames'][name]=dict(**rec,sha256=digest(path.read_bytes()))
                assert not errors and rec['overflow']==0 and rec['stage']['width']>260,rec
            for width in (1280,320,390):
                p.set_viewport_size(dict(width=width,height=900 if width>400 else 700))
                for i,tag in enumerate(['BK','BX','MN','QN']):
                    p.locator('nav button').nth(i).click()
                    key=f'{width}-{tag}'
                    p.focus('#drag')
                    p.keyboard.press('ArrowRight')
                    assert p.input_value('#drag')=='51'
                    for id,val in [('first','100'),('last','0'),('half','50')]:
                        p.click('#'+id)
                        assert p.input_value('#drag')==val
                    print(key,flush=True)
                    modes=p.locator('#view option').evaluate_all('os=>os.map(o=>o.value)')
                    for mode in (modes if width==1280 else modes[:1]):
                        p.select_option('#view',mode)
                        test=mode.startswith(('BK','BX','reserve-'))
                        assert p.is_visible('#effect')==test
                        if test:
                            for effect in p.locator('#effect option').evaluate_all('os=>os.map(o=>o.value)'):
                                p.select_option('#effect',effect)
                                snap(key+'-'+mode+'-'+effect)
                                if width<1280:break
                        else:
                            snap(key+'-'+mode)
                    if width!=390:
                        refs=p.locator('#reference option').evaluate_all('os=>os.map(o=>o.value)')
                        for ref in (refs or ['']):
                            prefix=key+'-'+ref if len(refs)>1 else key
                            if len(refs)>1:
                                p.select_option('#reference',ref)
                                snap(prefix+'-card')
                            p.click('#open')
                            p.wait_for_selector('dialog[open]')
                            snap(prefix+'-plate')
                            p.click('#zoom')
                            snap(prefix+'-zoom')
                            p.keyboard.press('Escape')
                            assert not p.locator('dialog[open]').count()
                    if width!=390 and p.is_visible('#ledger'):
                        p.click('#ledger > summary')
                        audit=p.evaluate("""()=>{
                          const select=(k,v)=>{const e=document.getElementById(k);e.value=v;e.dispatchEvent(new Event('change'))};
                          const rows=()=>Array.from(document.querySelectorAll('#questions details'));
                          const original=document.getElementById('period').value;
                          select('period','');
                          const total=rows().length, notes=document.querySelectorAll('#questions .entry').length;
                          const src=rows().filter(r=>r.querySelector('.entry')).length;
                          select('filter','empty');
                          const without=rows().length;
                          select('filter','sources');
                          if(rows().length!==src||src+without!==total||total!==120)throw Error('Area counts');
                          select('filter','all');
                          for(const t of Array.from(document.getElementById('topic').options).slice(1)){
                            select('topic',t.value);
                            if(rows().length!==10)throw Error('Topic mismatch');
                          }
                          select('topic','');
                          select('period',original);
                          select('filter','sources');
                          if(!document.getElementById('counts').textContent.startsWith('Showing '+rows().length+' of 12 '))throw Error('Filtered counts');
                          rows()[0].open=true;
                          return {total,notes,src,without,shown:rows().length};
                        }""")
                        report.setdefault('registry',{})[key]=audit
                        snap(key+'-register')
                        p.click('#ledger > summary')
            report['passed']=True
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),'--offline' in sys.argv[3:])

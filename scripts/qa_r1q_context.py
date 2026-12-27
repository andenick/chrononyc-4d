"""Capture all street model and map pairs from a local private review package."""
from qa_r1p_camera import (Host, ThreadingHTTPServer, Thread, partial, sync_playwright,
                           sha, shutil, ArgumentParser, Path, json, AREAS, pixels, base64, np)

CAPTURE="""async key=>{
  const el=k=>document.getElementById('q-'+k);
  const change=(id,value)=>{el(id).value=value;el(id).dispatchEvent(new Event('change'))};
  change('pose',key);
  const output={};
  async function capture(k,id){
    const c=el(id);
    for(let i=0;i<3;i++){
      await new Promise(requestAnimationFrame);
      const raw=c.toDataURL().split(',')[1];
      if(i&&raw!==output[k])throw Error("Unstable "+k);
      output[k]=raw;
    }
  }
  for(const mode of ['id','depth','color']){
    change('mode',mode);
    await capture(mode,'model');
  }
  await capture('trace','map');
  el('lines').click();
  await capture('map','map');
  el('lines').click();
  return [{...JSON.parse(el('model').dataset.frame),box:JSON.parse(el('map').dataset.box),
           status:el('status').textContent},output];
}"""


def capture(page,folder,tag,slug,date,key):
    entry,images=page.evaluate(CAPTURE,key)
    assert [entry[x] for x in ('area','date','key')]==[slug,date,key]
    name=f'{tag}-{date}-{key}'
    entry.update(sha256={},stable=3)
    raw={k:base64.b64decode(v) for k,v in images.items()}
    ids,depth=[pixels(raw[k]) for k in ('id','depth')]
    assert np.array_equal(ids!=0,depth!=0)
    assert entry['center']==int(ids[240,360])
    labels,counts=np.unique(ids,return_counts=True)
    assert set(labels)<={0,*[r['code'] for r in entry['rows']],*range(10000,10000+entry.get('terrain',0))}
    entry['counts']={str(k):int(n) for k,n in zip(labels,counts)}
    entry['border']=int(sum(np.count_nonzero(a) for a in (ids[0],ids[-1],ids[1:-1,0],ids[1:-1,-1])))
    for mode,image in raw.items():
        path=folder/(name+'-'+mode+'.png')
        path.write_bytes(image)
        entry['sha256'][mode]=sha(path)
    meta=folder/(name+'.json')
    meta.write_text(json.dumps(entry,indent=2)+'\n')
    print(name,entry['status'],flush=True)
    return name,sha(meta)


def run(root,folder):
    folder.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=root)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':980})
        p.set_default_timeout(13000)
        errors=[]
        def error(e):
            print(e,flush=True)
            errors.append(str(e))
        p.on('console',lambda e:error(e.text) if e.type=='error' else None)
        p.on('pageerror',error)
        p.on('request',lambda r:error(r.url[:100]) if not r.url.startswith((base,'blob:','data:')) else None)
        report=dict(app=sha(root/'index.html'),browser=b.version,errors=errors,frames={},studies={},plate=None)
        try:
            for tag,slug in AREAS.items():
                p.goto(base+'?sight=1&review='+slug)
                ready='#street-context[data-state=ready]'
                p.wait_for_selector(ready)
                keys=p.locator('#q-pose option').evaluate_all('opts=>opts.map(o=>o.value)')
                p.screenshot(path=folder.parent/(tag+'.jpg'),quality=92)
                if p.locator('#q-study').count():
                    alt=folder.parent/'studies'
                    alt.mkdir(exist_ok=True)
                    p.click('#q-study')
                    p.wait_for_selector(ready)
                    for key in keys:
                        p.select_option('#q-pose',key)
                        p.wait_for_selector(ready)
                        name,pin=capture(p,alt,tag,slug,'2024-07-01',key)
                        report['studies'][name]=pin
                        if key=='bankcorner':
                            p.click('#q-plate')
                            p.wait_for_selector(ready)
                            plate=alt/'Wurts.png'
                            plate.write_bytes(base64.b64decode(p.eval_on_selector('#q-map','c=>c.toDataURL().split(",")[1]')))
                            report['plate']=sha(plate)
                            p.screenshot(path=folder.parent/'Wurts.jpg',quality=94)
                            p.click('#q-plate')
                            p.wait_for_selector(ready)
                    p.click('#q-study')
                    p.wait_for_selector(ready)
                for year in [2024,1924,1951,1996]:
                    if year!=2024:
                        p.locator(f'#q-years [data-sight-year="{year}"]').click()
                        p.wait_for_selector(ready)
                    for key in keys:
                        if key=='sensitivity' and year!=2024:continue
                        name,pin=capture(p,folder,tag,slug,f'{year}-07-01',key)
                        report['frames'][name]=pin
            assert len(report["frames"])==53 and len(report["studies"])==14 and report["plate"] and not errors
        finally:
            (folder.parent/'run.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    run(args.root,args.folder)

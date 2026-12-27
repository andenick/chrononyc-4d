"""Isolated receiver tests on the pilot shader with Arch and box controls."""
from qa_r1v_rails import (ArgumentParser, Host, ThreadingHTTPServer, Thread, partial, sync_playwright,
                          shutil, Path, json, sha256, sample, np)

DATES = ((80,9),(80,12),(80,15),(32,12),(167,12),(80,0))


def run(site,out,prior=None):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(probe=sha256((site/'probe.html').read_bytes()).hexdigest(),captures={},errors=[])
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as http,sync_playwright() as pw:
        Thread(target=http.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{http.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        p=b.new_page()
        err=report['errors']
        p.on('pageerror',lambda e:err.append(str(e)))
        p.on('console',lambda e:err.append(e.text[:240]) if e.type=='error' else None)
        p.on('request',lambda r:err.append(r.url[:110]) if not r.url.startswith((base,'blob:','data:')) else None)
        try:
            p.goto(base+'probe.html')
            info=report['context']=p.evaluate('()=>study.load()')
            for day,hour in DATES:
                cases=report['captures'][f'{day}-{hour}']={}
                for mode in ['aerial','plane','stress','return'] if info['implemented'] else ['aerial','plane']:
                    row=p.evaluate('a=>study.sample(...a)',[day,hour,mode])
                    cases[mode]=row
                    for kind in ['empty','arch','box']:
                        pin,img=sample(row[kind],out)
                        row[kind]=pin
                        if kind=='empty':
                            empty=img
                        else:
                            row[kind+'Pixels']=int(np.any(empty!=img,axis=2).sum())
                    print(day,hour,mode,row['archPixels'],row['boxPixels'],flush=True)
            assert not err,err
        finally:
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            b.close()
            http.shutdown()
    if prior:
        ref=json.loads(prior.read_bytes())
        for key,row in report['captures'].items():
            assert row['aerial']==row['return']==ref['captures'][key]['aerial']
            assert row['plane']==row['stress']
            for obj in ('archPixels','boxPixels'):
                assert row['aerial'][obj]==0
                assert bool(row['plane'][obj])==(row['plane']['elevation']>0)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ('site','out'):
        cli.add_argument(k,type=Path)
    cli.add_argument('--prior',type=Path)
    run(**vars(cli.parse_args()))

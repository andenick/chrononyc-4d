"""Open the packaged, single-file loopback reader in a clean touch browser."""
from pathlib import Path
import argparse
import json
from http.client import HTTPConnection
import shutil
from threading import Thread

from playwright.sync_api import sync_playwright
from city_frames import private_root, digest, REG
from serve_phase_reader import serve
from qa_phase_file import exercise


def check(reader,out,survey=False):
    out=private_root(out)
    out.mkdir(exist_ok=True,parents=True)
    errors=[]
    report=dict(html=digest(reader.read_bytes()),width=390,height=844,touch=True,
                protocol='http:',network_disabled_after_load=True,screens={},errors=errors,passed=False)
    with serve(reader,REG/('early-views.json' if survey else 'phase-views.json')) as http:
        thread=Thread(target=http.serve_forever,daemon=True)
        thread.start()
        try:
            url=f'http://127.0.0.1:{http.server_port}/'
            for path,headers,status in [('/',{},200),('/favicon.ico',{},204),('/receipt.json',{},404),
                                        ('/../receipt.json',{},404),('/',{'Host':'example.com'},403)]:
                conn=HTTPConnection(*http.server_address,timeout=10)
                conn.request('GET',path,headers=headers)
                resp=conn.getresponse()
                if resp.status!=status:
                    raise ValueError('Unexpected HTTP status')
                if status==200 and (digest(resp.read())!=report['html'] or resp.getheader('Cache-Control')!='no-store'):
                    raise ValueError('Unexpected HTTP body or caching')
                conn.close()
            with sync_playwright() as pw:
                b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                    args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
                page=b.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True,service_workers='block')
                page.set_default_timeout(60000)
                page.on('pageerror',lambda e:errors.append(str(e)[:220]))
                page.on('console',lambda e:errors.append(e.text[:220]) if e.type=='error' else None)
                page.on('request',lambda r:errors.append('Unexpected HTTP request') if r.url.startswith('http') and not r.url.startswith(url) else None)
                page.goto(url,timeout=90000)
                page.context.set_offline(True)
                exercise(page,report,out)
                b.close()
            if errors or len(report['screens'])!=19:
                raise ValueError(errors)
            report['passed']=True
        finally:
            http.shutdown()
            thread.join()
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Launcher routes and 19 touch screens passed')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reader',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--survey',action='store_true')
    check(**vars(p.parse_args()))

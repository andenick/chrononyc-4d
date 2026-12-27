"""Local reader screenshots only. No outbound browser requests."""
import json, sys, hashlib
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
S=Path(sys.argv[1])
D=S/'r1ab-queens'
pack=S/'r1aa/d/pack'
assert hashlib.sha256((pack/'index.html').read_bytes()).hexdigest()==json.loads(Path(__file__).with_name('design.json').read_text())['final']
s=json.loads((pack/'review/astoria_33_31/scene.json').read_bytes())
with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=pack)) as server,sync_playwright() as pw:
 Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/'
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-gpu','--disable-webgl'])
 p=b.new_page(viewport={'width':1280,'height':900})
 p.route("**/*",lambda route:route.continue_() if route.request.url.startswith(url) else route.abort())
 p.set_default_timeout(5000)
 p.goto(url+'?review=astoria_33_31&reader=1')
 p.wait_for_selector('#m-map[data-state=ready]')
 out={}
 for key,yr in [('4008898',1924),('4008898',1951),('4008898',1996),('4008898',2024),('4009053',2024),('4008899',2024)]:
  uid=next(a['id']for a in s['records']if a.get('bin')==key)
  p.click(f'#m-years [value="{yr}"]')
  p.wait_for_selector('#m-map[data-state=ready]')
  p.click('#m-station')
  p.select_option('#m-index',uid)
  p.wait_for_timeout(180)
  name=f'{key}-{yr}.jpg'
  image=p.screenshot(path=D/name,quality=90)
  out[name]=dict(sha256=hashlib.sha256(image).hexdigest(),view=json.loads(p.get_attribute('#m-map','data-view')))
  print(name,out[name]['view'])
 (D/'views.json').write_text(json.dumps(out,indent=2)+'\n')
 b.close()
 server.shutdown()

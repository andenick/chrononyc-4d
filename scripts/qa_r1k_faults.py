"""Exercise paired aerial integrity, stale requests, navigation and re-entry."""
from argparse import ArgumentParser
from functools import partial
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import shutil
from threading import Thread

from playwright.sync_api import sync_playwright
from qa_r1k_ground import Host, ready, wait, require, ROOT, digest


def challenge(web, out):
    require(not out.resolve().is_relative_to(ROOT) and not out.exists(), "Use a fresh private folder")
    out.mkdir(parents=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Host, directory=web))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    errors, events = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=shutil.which("chromium"),
                               args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        p = b.new_page(viewport={"width":1360,"height":850})
        p.on("console", lambda m: errors.append(m.text[:150]) if m.type=="error" else None)
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.on("request", lambda r: errors.append(r.url[:120]) if not r.url.startswith((url,"blob:"+url,"data:")) else None)

        def inspect(key, wanted="ready"):
            wait(p, wanted)
            item = p.evaluate("""()=>({
              site:document.querySelector('#g-area').selectedOptions[0].textContent,
              state:document.querySelector('#ground').dataset.state,
              caption:document.querySelector('#g-label').textContent,
              year:document.querySelector('#g-earlier').textContent,
              content:['old','new','vectors','origin','overview'].map(k=>{
                const c=document.getElementById('g-'+k);
                return c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(Boolean)
              })})""")
            blocked = wanted=="error"
            require(item["content"][:2] == [not blocked]*2 and
                    (not blocked or (not any(item["content"]) and not item["caption"])), "Stale layer")
            require(p.is_disabled("#g-jump")==blocked, "Unsafe scene link")
            events.append(dict(case=key, **item))
            p.screenshot(path=out/(key+".jpg"),quality=90)

        for year in ["1951","2024"]:
            p.goto(url+"?review=eastern_pkwy")
            ready(p)
            pattern = "**/eastern_pkwy/"+year+".webp"
            p.route(pattern, lambda r: r.fulfill(status=200,body=b"not an aerial"))
            p.click("#open-ground")
            if year=="1951":
                wait(p)
                p.click('[data-epoch="1951"]')
            inspect("reject-"+year,"error")
            p.unroute(pattern)
            p.click("#g-retry")
            inspect("retry-"+year)
        p.evaluate("""()=>[1951,1996,1924,1951].forEach(y=>document.querySelector('[data-epoch="'+y+'"]').click())""")
        inspect("rapid")
        require(events[-1]["year"]=="1951", "Stale year")
        p.select_option("#g-area",label="33rd St & 31st Ave")
        p.wait_for_selector('#review-scene[data-area="astoria_33_31"]')
        inspect("navigate")
        require(events[-1]["caption"].startswith("QN"),"Stale area")
        p.click("#g-close")
        p.click("#open-ground")
        inspect("reopen")
        require(events[-1]["caption"]==events[-2]["caption"], "Lost state")
        b.close()
    server.shutdown()
    record=dict(public=False, accepted=False, app=digest((web/"index.html").read_bytes()), events=events,
                errors=errors, files={p.name:digest(p.read_bytes()) for p in sorted(out.glob("*.jpg"))})
    (out/"audit.json").write_text(json.dumps(record,indent=2)+"\n")
    require(not errors,"Unexpected browser error")
    print(len(events),"recovery and navigation events",errors)


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("web", type=Path)
    p.add_argument("out", type=Path)
    challenge(**vars(p.parse_args()))

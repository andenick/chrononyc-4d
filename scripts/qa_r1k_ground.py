"""Capture the private aerial comparison across every landmark and year."""
from argparse import ArgumentParser
from base64 import b64decode
from functools import partial
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import shutil
from threading import Thread

from playwright.sync_api import sync_playwright
from qa_r1j_link import Host, ready
from r1k_ground import PLAN, YEARS, ROOT, digest, require


def wait(p, state="ready"):
    p.wait_for_selector(f"#ground[open][data-state={state}]", timeout=10000)


def capture(p, folder, slug, scene):
    folder.mkdir(parents=True, exist_ok=True)
    events = []
    def snap(name):
        p.screenshot(path=folder/(name+".jpg"),quality=91)

    ready(p)
    wait(p)
    marks = scene["ground"]["marks"]
    for y in YEARS:
        p.click(f'[data-epoch="{y}"]')
        wait(p)
        for m in marks:
            key = m["id"]+"-"+y
            p.select_option("#g-mark", m["id"])
            wait(p)
            obj = p.evaluate("""()=>{
              const g=document.querySelector('#ground'), get=n=>document.querySelector('#g-'+n);
              const imgs=['old','new'].map(n=>get(n).toDataURL().split(',')[1]);
              return {id:g.dataset.mark,y:g.dataset.epoch,span:g.dataset.span,
                delta:get('delta').textContent, caption:get('label').textContent,
                width:g.clientWidth,content:g.scrollWidth, height:g.clientHeight,bottom:g.scrollHeight,imgs}
            }""")
            require(obj["id"]==m["id"] and obj["y"]==y and obj["span"]=="96", "Stale selection")
            require(obj["width"]==obj["content"] and m["label"] in obj["caption"], "Layout or label")
            for n,raw in zip([key,m["id"]+"-2024"],obj.pop("imgs")):
                target=folder/(n+".png")
                buf=b64decode(raw)
                if target.exists():
                    require(target.read_bytes()==buf, "Reference crop changed")
                else:
                    target.write_bytes(buf)
            events.append(obj)
            snap(key)
        print(slug,y,len(marks),flush=True)
    p.click("#g-next")
    wait(p)
    require(p.locator("#ground").get_attribute("data-mark")==marks[0]["id"],"Next wrap")
    p.locator("#g-prev").focus()
    p.keyboard.press("Enter")
    wait(p)
    require(p.locator("#ground").get_attribute("data-mark")==marks[-1]["id"],"Previous wrap")
    p.click("#g-zoom")
    wait(p)
    snap("zoom")
    p.click("#g-hide")
    wait(p)
    snap("bare")
    ink=p.evaluate("""()=>['vectors','origin'].map(k=>document.getElementById('g-'+k)
            .getContext('2d').getImageData(0,0,640,400).data.filter(Boolean).length)""")
    require(ink==[0,0] and p.locator("#g-hide").get_attribute("aria-pressed")=="true",f"Marks not hidden {ink}")
    p.click("#g-hide")
    p.click("#g-zoom")
    p.click("#g-jump")
    ready(p)
    require(not p.locator("#ground").is_visible() and p.locator("#vintage").inner_text()=="1996",
            "Wrong year after 3D jump")
    snap("jump")
    p.click("#open-ground")
    wait(p)
    p.keyboard.press("Escape")
    require(not p.locator("#ground").is_visible(), "Escape")
    p.click("#open-pair")
    ready(p)
    snap("pair")
    return events


def run(web,out,mode):
    require(not out.resolve().is_relative_to(ROOT) and not out.exists(),"Use a fresh private folder")
    out.mkdir(parents=True)
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Host,directory=web))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/"
    errors=[]
    report=dict(app=digest((web/"index.html").read_bytes()),public=False,accepted=False,errors=errors,areas={})
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which("chromium"),
            args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        p=b.new_page(viewport={"width":1360,"height":850})
        p.on("console",lambda m:errors.append(m.text[:150]) if m.type=="error" else None)
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.on("request",lambda r:errors.append(r.url[:120]) if not r.url.startswith((url,"blob:"+url,"data:")) else None)
        for slug in PLAN["areas"]:
            folder=out/slug
            href=url+"?ground=1"+(("#"+slug) if mode=="single" else ("&review="+slug))
            p.goto(href)
            wait(p)
            if mode=="matrix":
                scene=json.loads((web/"review"/slug/"scene.json").read_bytes())
                report["areas"][slug]=capture(p,folder,slug,scene)
            else:
                folder.mkdir()
                ready(p)
                require(p.locator("#review-scene").get_attribute("data-area")==slug,"Area mismatch")
                for w,h in [(1360,850),(390,844),(320,660),(844,390)]:
                    p.set_viewport_size({"width":w,"height":h})
                    p.locator("#ground").evaluate("d=>d.scrollTop=0")
                    p.screenshot(path=folder/(str(w)+".jpg"),quality=92)
                    require(p.locator("#ground").evaluate("d=>d.clientWidth===d.scrollWidth"),"Overflow")
                p.set_viewport_size({"width":1360,"height":850})
                report["areas"][slug]=p.locator("#g-label").inner_text()
            require(not errors,"Console, page or network error")
        if mode=="matrix":
            p.goto(url+"?review=separate_3029669&ground=1")
            ready(p)
            require(not p.locator("#open-ground").count(),"Annex included")
        b.close()
    server.shutdown()
    report["files"]={f.relative_to(out).as_posix():digest(f.read_bytes()) for f in sorted(out.glob("*/*"))}
    (out/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(mode,len(report["files"]),errors,flush=True)
    require(not errors,"Unexpected error")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("web",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("mode",choices=["matrix","single","full"])
    run(**vars(parser.parse_args()))

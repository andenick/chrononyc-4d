"""Replay mobile comparison flows against a local private static directory.

Use --baseline to retain expected pre-fix failures. All screenshots stay outside
the checkout. Text enlargement scales stylesheet pixel font sizes, not page zoom.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

Q = "astoria_33_31"
CASES = {
    Q: ("4008898", "1924"),
    "charlotte_st": ("2009865", "1924"),
    "eastern_pkwy": ("3347227", "1924"),
    "union_square": ("1017788", "1951"),
}
HOST = "https://review.invalid"
SCALE = """factor=>{
 // Scale declarations once, including #record:not(:empty) and media rules.
 // Leave inherited sizes alone so children do not get enlarged twice.
 function scale(rules) {
   for(const rule of rules) {
     if(rule.cssRules)scale(rule.cssRules);
     const size=rule.style?.fontSize;
     if(size?.endsWith('px'))rule.style.fontSize=parseFloat(size)*factor+'px';
   }
 }
 for (const sheet of document.styleSheets) scale(sheet.cssRules);
}"""
SETTLE = """()=>new Promise(resolve=>requestAnimationFrame(()=>{
 requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)));
}))"""
READY = """([bin,year])=>{
 const c=document.querySelector('#review-scene');
 return c?.dataset.state==='ready' && c.dataset.displayedYear===year &&
  (!bin||document.querySelector('#record').textContent.includes(bin));
}"""
MEASURE = """()=>{
 const q=s=>document.querySelector(s), rect=e=>e.getBoundingClientRect();
 const box=e=>{const b=rect(e);return [b.left,b.top,b.right,b.bottom]};
 const name=e=>e.id||e.getAttribute('aria-label')||e.innerText.slice(0,33);
 const stage=q('#stage'),dates=q('#dates'),active=document.activeElement;
 const record=q('#extra:not([hidden]) #extra-note')||q('#record');
 const sticky=getComputedStyle(dates).position==='sticky';
 const clearance=sticky?rect(dates).bottom:0;
 const hit=(el,x,y)=>el.contains(document.elementFromPoint(x,y));
 function visible(el,b=rect(el)) {
   if(b.top < -0.5 || b.bottom>innerHeight+.5 || b.left<-.5 || b.right>innerWidth+.5)return false;
   return [.16,.5,.84].every(f=>hit(el,b.x+b.width*.5,b.y+b.height*f));
 }
 const range=new Range();
 range.selectNodeContents(record);
 const lines=[...range.getClientRects()].filter(b=>b.width>0&&b.height>0);
 const seen=lines.map(b=>visible(record,b));
 const intersecting=lines.filter(b=>b.top<clearance&&b.bottom>clearance).length;
 const overflow=[...document.querySelectorAll('nav,.tools,#dates,#dates button,.milestones,nav a,.pair button,.caption')]
   .filter(el=>el.clientWidth && el.scrollWidth>el.clientWidth+1)
   .map(el=>[el.id||el.className||el.tagName,el.scrollWidth,el.clientWidth]);
 const caption=rect(q('.caption')),tools=rect(q('.tools')),north=rect(q('#north'));
 const split=[...document.querySelectorAll('.milestones button,#dates button')].filter(el=>{
   const t=new Range(); t.selectNodeContents(el);
   return t.getClientRects().length>1;
 }).map(el=>el.textContent);
 return {width:innerWidth,height:innerHeight,scroll:scrollY,sticky,observing:record.id,
   extent:document.documentElement.scrollWidth,overlay:box(stage),dates:box(dates),record:box(record),
   active:name(active),focused:box(active),focus_visible:visible(active),
   bits:seen.map(Number).join(''),crossing:intersecting,available:innerHeight-clearance,
   first:lines.length?lines[0].top:null,last:lines.length?lines.at(-1).bottom:null,
   caption_clear:caption.right<=north.left+.5 && caption.bottom<=tools.top+.5,
   overflow,split,record_font:getComputedStyle(record).fontSize};
}"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Test:
    def __init__(self, args, browser, area, width, height, scale):
        self.args, self.area = args, area
        self.bin, self.year = CASES[area]
        self.prefix = f"{area}-{width}-{height}-{scale}"
        self.errors = []
        self.snapshots = {}
        self.report = dict(area=area, width=width, height=height, scale=scale,
                           bin=self.bin, year=self.year, checks_failed=self.errors,
                           captures=self.snapshots, console=[], page_errors=[])
        self.page = p = browser.new_page(offline=True, service_workers="block",
            viewport=dict(width=width, height=height), device_scale_factor=2,
            is_mobile=True, has_touch=True)
        p.set_default_timeout(10000)
        p.route("**/*", self.route)
        p.on("console", lambda msg: self.report["console"].append(msg.text[:180])
             if msg.type == "error" else None)
        p.on("pageerror", lambda err: self.report["page_errors"].append(str(err)[:180]))

    def route(self, route):
        url = urlsplit(route.request.url)
        path = (self.args.root / (unquote(url.path).lstrip("/") or "index.html")).resolve()
        if (url.netloc != "review.invalid" or url.scheme != "https" or
                not path.is_relative_to(self.args.root) or not path.is_file()):
            self.errors.append("unexpected request "+url.path[:120])
            route.abort()
        else:
            route.fulfill(path=path)

    def check(self, success, message):
        if not success and message not in self.errors:
            self.errors.append(message)

    def capture(self, name, frame=True):
        p = self.page
        p.evaluate(SETTLE)
        data = p.evaluate(MEASURE)
        self.snapshots[name] = data
        self.check(data["extent"] <= data["width"], name+" page overflow")
        self.check(not data["overflow"], "internal text overflow "+str(data["overflow"]))
        self.check(not data["split"], "split year buttons "+str(data["split"]))
        self.check(data["caption_clear"], name+" caption collision")
        if frame:
            filename = self.prefix+"-"+name+".png"
            blob = p.screenshot(path=self.args.out/filename)
            data.update(frame=filename, sha256=sha(blob))
        return data

    def verify_selection(self, name, bin_id=None, year=None):
        self.page.wait_for_function(READY, arg=[bin_id or self.bin, year or self.year])
        row = self.capture(name)
        self.check(row["active"]=="record", name+" record lacks focus")
        self.check(row["bits"].startswith("11"), name+" first two lines obscured")
        self.check(float(row["record_font"][:-2]) >= 13*self.report["scale"]/100-.01,
                   name+" text scaling not applied")
        return row

    def keys(self, key, name):
        self.page.keyboard.press(key)
        row = self.capture(name, frame=False)
        self.check(row["active"]!="record" and row["focus_visible"], name+" invisible focus")
        return row

    def scroll_samples(self):
        # Read the boundary from the actual toolbar instead of assuming 48dvh.
        p = self.page
        for i,offset in enumerate((8.5, .5, -7.5)):
            p.evaluate("""offset=>{
              const el=document.querySelector('#record'),r=new Range();r.selectNodeContents(el);
              const y=r.getClientRects()[0].top;
              const strip=document.querySelector('#dates');
              const head=getComputedStyle(strip).position==='sticky'?strip.getBoundingClientRect().bottom:0;
              window.scrollBy(0,y-head-offset);
            }""", offset)
            row = self.capture("boundary-"+str(i), frame=i==2)
            row["requested_offset"] = offset
            if i==0:
                self.check(row["bits"].startswith("11"),"cannot expose record start")
        p.evaluate("""()=>{const b=document.querySelector('#record').getBoundingClientRect();
                        window.scrollBy(0,b.top+b.height*.5-
                          (innerHeight+document.querySelector('#dates').getBoundingClientRect().bottom)*.5)}""")
        self.capture("middle",frame=False)
        p.evaluate("""()=>{const b=document.querySelector('#record').getBoundingClientRect();
                        window.scrollBy(0,b.bottom-innerHeight+8)}""")
        end = self.capture("end")
        self.check(end["bits"].endswith("1"), "cannot expose record end")
        samples=[self.snapshots[k]["bits"] for k in ("boundary-0","middle","end")]
        self.check(all("1" in states for states in zip(*samples)), "unreadable line during scroll")

    def inventory(self):
        p=self.page
        data=json.loads((self.args.root/"review"/self.area/"scene.json").read_bytes())["inventory"]
        p.focus("#layer")
        p.select_option("#layer","inventory")
        p.wait_for_function(READY,arg=["","2024"])
        entry=self.capture("modern")
        self.check(entry["focus_visible"] or (entry["active"]=="extra-note" and
                   entry["bits"].startswith("11")), "inventory focus hidden on entry")
        self.check(data["featured"] in p.inner_text("#extra-note"),"incorrect inventory example")
        alt=next(r["id"] for r in data["other"] if r["id"]!=data["featured"])
        self.report["other"]=alt
        p.focus("#extra-search")
        p.fill("#extra-search",alt)
        self.keys("Tab","inventory-options")
        p.select_option("#extra-list",value=alt)
        p.wait_for_function("key=>document.querySelector('#extra-note').innerText.includes(key)",arg=alt)
        row=self.capture("inventory-selection")
        self.check(row["active"]=="extra-note","inventory did not focus note")
        self.check(row["bits"].startswith("11"),"inventory first two lines obscured")
        if row["active"]=="extra-note":
            back=self.keys("Shift+Tab","inventory-previous")
            self.check(back["active"]=="example", "cannot return to example by keyboard")
        p.locator("#example").tap()
        row=self.capture("inventory-reset")
        self.check(row["active"]=="extra-note","example did not focus note")
        self.check(data["featured"] in p.inner_text("#extra-note"),"example reset lost selection")
        self.check(row["bits"].startswith("11"),"example first two lines obscured")
        for i,plan in enumerate(data["plans"]):
            btn=p.locator("#plan-list button").nth(i)
            btn.tap()
            p.wait_for_function(READY,arg=["","2024"])
            row=self.capture("plan-"+str(i))
            pose=json.loads(p.get_attribute("#review-scene","data-pose") or "{}")
            row["plan_width"]=pose.get("width")
            self.check(row["focus_visible"],"invisible plan focus "+str(i))
            self.check(row["plan_width"]==plan["width"] and btn.get_attribute("aria-pressed")=="true",
                       "unexpected plan "+str(i))
        p.locator('[data-year="1951"]').tap()
        p.wait_for_function(READY,arg=["","1951"])
        row=self.capture("plan-switch")
        pose=json.loads(p.get_attribute("#review-scene","data-pose") or "{}")
        row["plan_width"]=pose.get("width")
        self.check(row["plan_width"]==data["plans"][-1]["width"], "lost plan on date change")

    def exercise(self):
        p = self.page
        p.goto(HOST+"/?review="+self.area,wait_until="domcontentloaded")
        p.wait_for_function(READY, arg=["","1924"])
        if self.report["scale"] != 100:
            p.evaluate(SCALE,self.report["scale"]/100)
        self.capture("entry")
        action=f'[data-case="{self.bin}"][value="{self.year}"]'
        p.locator(action).tap()
        self.verify_selection("study")
        self.keys("Shift+Tab","previous")
        self.keys("Tab","next")
        self.scroll_samples()
        # Use the actual search input and the first matching option.
        p.locator("#find").focus()
        p.locator("#find").fill(self.bin)
        p.keyboard.press("Tab")
        row=self.capture("results",frame=False)
        self.check(row["active"]=="choices" and row["focus_visible"],"matching choices obscured")
        p.select_option("#choices", index=1)
        self.verify_selection("choice")
        self.keys("Tab","next-choice")
        if self.area==Q:
            p.locator('[data-case="4009053"][value="1947"]').tap()
            self.verify_selection("map","4009053","1947")
            # Reverse through the record filter, including the native date subfields.
            for i in range(16):
                row = self.keys("Shift+Tab","reverse-"+str(i))
                if row["active"]=="layer":
                    break
            self.check(row["active"]=="layer", "could not return to layer by keyboard")
        if self.area=="eastern_pkwy":
            p.select_option("#layer","mass")
            p.wait_for_function(READY,arg=[self.bin,self.year])
            p.locator('.milestones button[value="1898"]').tap()
            p.wait_for_function("""()=>document.querySelector('#phase').checked &&
                document.querySelector('#review-scene').dataset.state==='ready'""")
            milestone=self.capture("milestone")
            self.check(milestone["active"]=="1898" and milestone["focus_visible"],
                       "milestone lost visible focus")
        if self.args.inventory:
            self.inventory()

    def run(self):
        try:
            self.exercise()
        except Exception as exc:
            self.errors.append(str(exc)[:420])
        finally:
            self.page.close()
        self.check(not self.report["console"] and not self.report["page_errors"], "browser errors")
        print(self.prefix,self.errors,flush=True)
        return self.report


def main(args):
    args.root,args.out=args.root.resolve(),args.out.resolve()
    if args.out.is_relative_to(args.root) or args.out.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Use a fresh private output directory outside the build and checkout")
    args.out.mkdir(parents=True,exist_ok=False)
    report=dict(public=False,historical_approval=False,baseline=args.baseline,inventory=args.inventory,flows=[],
                index_sha256=sha((args.root/"index.html").read_bytes()),scenes={})
    matrix=[(Q,w,h,scale) for scale in (100,150) for w,h in ((390,844),(320,568))]
    matrix.extend((slug,320,568,150) for slug in CASES if slug!=Q)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium"),
                                   args=["--enable-unsafe-swiftshader"])
        report["chromium"]=browser.version
        for area,w,h,scale in matrix:
            if args.area and area not in args.area:
                continue
            data=(args.root/"review"/area/"scene.json").read_bytes()
            scene=json.loads(data)
            if scene["slug"]!=area or scene["public"] is not False:
                raise ValueError(area)
            report["scenes"][area]=sha(data)
            report["flows"].append(Test(args,browser,area,w,h,scale).run())
            (args.out/"measurements.json").write_text(json.dumps(report,indent=2)+"\n")
        browser.close()
    failures=sum(bool(flow["checks_failed"]) for flow in report["flows"])
    print(len(report["flows"]), "flows,", failures, "with unmet gates")
    if failures and not args.baseline:
        raise SystemExit(1)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("out",type=Path)
    cli.add_argument("--baseline",action="store_true")
    cli.add_argument("--inventory",action="store_true",help="Require modern inventory and plan controls")
    cli.add_argument("--area",action="append",choices=CASES)
    main(cli.parse_args())

"""Trusted WebGL context-loss tests against an offline private comparison build.

Inject browser context loss via WEBGL_lose_context, never synthetic events.
Record screenshot evidence and browser observations outside the repository.
"""
import argparse
import asyncio
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
from urllib.parse import unquote, urlsplit

from PIL import Image
from playwright.async_api import async_playwright, Error as BrowserError

CASES = {
    "study": "eastern_pkwy",
    "during": "union_square",
    "superseded": "union_square",
    "fixed": "astoria_33_31",
    "swipe": "charlotte_st",
    "mesh": "eastern_pkwy",
}
HOST = "https://review.invalid"
PORTRAIT = dict(width=390, height=844)
LANDSCAPE = dict(width=844, height=390)
DESKTOP = dict(width=1280, height=720)
ATTACH = """()=>{
 const c=document.querySelector('#review-scene'), gl=c.getContext('webgl2');
 if(!gl)throw Error('WebGL2 unavailable');
 const ext=gl.getExtension('WEBGL_lose_context');
 if(!ext)throw Error('WEBGL_lose_context unavailable');
 const events=[];
 for(const n of ['webglcontextlost','webglcontextrestored']){
   c.addEventListener(n,e=>events.push({type:e.type,trusted:e.isTrusted,prevented:e.defaultPrevented,
     lost:gl.isContextLost(),ms:Math.round(performance.now())}));
 }
 window.probe={c,gl,ext,events};
}"""
READY = """year=>{
 const c=document.querySelector('#review-scene');
 return c?.dataset.state==='ready'&&c.dataset.displayedYear===year&&Number(c.dataset.draws)>0;
}"""
STATE = """()=>{
 const {gl,c,events}=probe,d=c.dataset,q=s=>document.querySelector(s);
 const r=c.getBoundingClientRect(),a=q('#context-loss[role=alert]');
 const b=a?.getBoundingClientRect();
 const shown=!!(a?.getClientRects().length&&b.top>=0&&b.bottom<=innerHeight&&
   b.left>=0&&b.right<=innerWidth&&a.contains(document.elementFromPoint(
     b.left+b.width/2,b.top+b.height/2)));
 return {events:[...events],lost:gl.isContextLost(),state:d.state,year:d.displayedYear,
  draws:Number(d.draws),meshes:Number(d.meshCount),selection:d.selection,area:d.area,
  pose:d.pose?JSON.parse(d.pose):null,wipe:d.wipe||'',label:q('#view-label').innerText,
  alert:shown?a.innerText:'',busy:q('#stage').getAttribute('aria-busy'),
  vintage:q('#vintage').innerText,layer:q('#layer').value,phase:q('#phase').checked,
  date:q('#study-date').value,selected:q('#choices').value,split:q('#split').value,
  pressed:q('#dates [aria-pressed=true]')?.dataset.year,
  viewport:[innerWidth,innerHeight],orientation:screen.orientation?.type,pageScale:visualViewport.scale,
  box:[r.left,r.top,r.width,r.height],client:[c.clientWidth,c.clientHeight],
  pixels:[c.width,c.height],buffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],
  dpr:devicePixelRatio,overflow:document.documentElement.scrollWidth>innerWidth};
}"""
SETTLE = """()=>new Promise(resolve=>requestAnimationFrame(()=>{
 requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)));
}))"""


def digest(blob):
    return sha256(blob).hexdigest()


class Flow:
    def __init__(self, args, browser, case, mobile):
        self.args, self.browser, self.case, self.mobile = args, browser, case, mobile
        self.slug = CASES[case]
        self.prefix = f"{390 if mobile else 1280}-{case}"
        self.errors, self.steps = [], {}
        self.sent, self.release, self.finished = asyncio.Event(), asyncio.Event(), asyncio.Event()
        self.report = dict(case=case, mobile=mobile, area=self.slug, steps=self.steps,
                           checks_failed=self.errors, requests=[], failed_transfers=[],
                           console=[], page_errors=[])
        self.target = "1951.webp" if case in ("during","superseded") else None
        if case=="mesh":
            self.target="bldg_bk_gap_arch_1892-1898.glb"

    def check(self, ok, message):
        if not ok:
            self.errors.append(message)

    async def route(self, route):
        url=urlsplit(route.request.url)
        name=unquote(url.path).lstrip("/") or "index.html"
        path=(self.args.root/name).resolve()
        if (url.netloc!="review.invalid" or url.scheme!="https" or
                not path.is_relative_to(self.args.root) or not path.is_file()):
            self.errors.append("unexpected resource "+name[:140])
            await route.abort()
            return
        item=dict(path=name)
        self.report["requests"].append(item)
        blocked=self.target and name.endswith(self.target) and not self.sent.is_set()
        if blocked:
            item["held"]=True
            self.sent.set()
            await self.release.wait()
        try:
            await route.fulfill(path=path)
        except BrowserError:
            if not blocked:
                self.errors.append("unexpected cancellation "+name)
            item["cancelled"]=True
        finally:
            if blocked:
                self.finished.set()

    async def ready(self, year):
        await self.p.wait_for_function(READY,arg=year)

    async def frame(self, name):
        p=self.p
        await p.evaluate(SETTLE)
        s=await p.evaluate(STATE)
        self.steps[name]=s
        self.check(not s["overflow"],name+" page overflow")
        path=self.args.out/f"{self.prefix}-{name}.png"
        png=await p.screenshot(path=path)
        im=Image.open(io.BytesIO(png)).convert("RGB")
        x,y,w,h=s["box"]
        dpi=im.width/s["viewport"][0]
        rect=[round(v*dpi) for v in (x+w*.20,y+h*.36,x+w*.80,y+h*.66)]
        self.check(0<=rect[0]<rect[2]<=im.width and 0<=rect[1]<rect[3]<=im.height,
                   name+" sample out of viewport")
        sample=im.crop(rect)
        s.update(frame=path.name,sha256=digest(png),sample_bounds=rect,
                 colors=len(sample.getcolors(sample.width*sample.height)),sample=digest(sample.tobytes()))
        return s

    async def drawn(self, name, year, same=None):
        await self.ready(year)
        s=await self.frame(name)
        self.check(not s["lost"] and not s["alert"] and s["busy"]=="false",name+" not usable")
        self.check(s["year"]==year==s["pressed"] and s["area"]==self.slug,name+" incorrect year or place")
        self.check(0<s["draws"]<250 and s["colors"]>24,name+" blank or invalid draw count")
        self.check(s["buffer"]==s["pixels"]==[round(x*min(s["dpr"],2)) for x in s["client"]],
                   name+" drawing buffer or DPR mismatch")
        if same:
            self.check(s["sample"]==same["sample"], name+" different rendered pixels")
            for attr in ("area","year","layer","selected","phase","date","meshes","selection","split","wipe"):
                self.check(s[attr]==same[attr], name+" changed "+attr)
        return s

    async def paused(self, name):
        s=await self.frame(name)
        self.check(s["lost"] and s["state"]=="lost" and s["busy"]=="true", name+" wrong loss state")
        self.check(not s["year"] and s["draws"]==s["meshes"]==0 and not s["selection"],
                   name+" stale visible content claim")
        self.check(not s["wipe"] and not s["pose"],name+" stale projection claim")
        self.check(s["alert"] and s["label"]=="Graphics paused",name+" missing visible pause warning")
        return s

    async def transition(self, loss):
        p=self.p
        n=await p.evaluate("probe.events.length")
        await p.evaluate("probe.ext.loseContext()" if loss else "probe.ext.restoreContext()")
        await p.wait_for_function("n=>probe.events.length>n",arg=n,timeout=7000)
        e=await p.evaluate("probe.events.at(-1)")
        expected="webglcontextlost" if loss else "webglcontextrestored"
        self.check(e["type"]==expected and e["trusted"] and e["lost"]==loss, "invalid "+expected)
        if loss:
            self.check(e["prevented"], "loss not handled")
        await p.wait_for_timeout(140 if loss else 400)

    async def zoom(self, same):
        year=same["year"]
        await self.p.click("#closer")
        z=await self.drawn("zoom",year)
        self.check(z["sample"]!=same["sample"] and not z["pose"], "zoom failed to change scale or unlock")
        await self.p.click("#farther")
        await self.drawn("inverse",year,same)

    async def steady(self):
        p=self.p
        if self.case=="study":
            await p.select_option("#layer","mass")
            await self.ready("1924")
            await p.locator('.milestones button[value="1898"]').click()
            await p.wait_for_function("()=>document.querySelector('#phase').checked")
        else:
            await p.select_option("#layer","swipe")
            await self.ready("1924")
            await p.locator("#split").fill("37")
        await p.evaluate("window.scrollTo(0,0)")
        s=await self.drawn("before","1924")
        if self.case=="study":
            self.check(s["meshes"]>0 and s["phase"] and s["date"]=="1898-12-31"
                       and s["selection"]=="visible", "active Arch study missing")
        else:
            self.check(s["split"]=="37" and s["draws"]==2,"two-image wipe missing")
        await self.transition(True)
        await self.paused("lost")
        await self.transition(False)
        await self.drawn("restored","1924",s)
        await self.zoom(s)
        if self.case=="study":
            await self.transition(True)
            await self.paused("lost-again")
            await self.transition(False)
            await self.drawn("restored-again","1924",s)

    async def interrupt(self):
        p=self.p
        await self.drawn("before","1924")
        await p.click('[data-year="1951"]')
        await asyncio.wait_for(self.sent.wait(),10)
        pending=await self.frame("loading")
        self.check(pending["state"]=="loading" and not pending["year"],"unverified pending state")
        await self.transition(True)
        await self.paused("lost")
        if self.case=="during":
            year="1951"
            self.release.set()
            await asyncio.wait_for(self.finished.wait(),10)
            await p.wait_for_timeout(380)
            await self.paused("delivered-while-lost")
        else:
            year="1996"
            await p.click('[data-year="1996"]')
            requested=await self.paused("new-intent")
            self.check(requested["pressed"]==requested["vintage"]==year,"new request not acknowledged")
        await self.transition(False)
        s=await self.drawn("restored",year)
        requests=[r["path"].split("/")[-1] for r in self.report["requests"]
                  if r["path"].endswith(".webp")]
        self.check(requests==["1924.webp","1951.webp",year+".webp"],
                   "unexpected image requests during recovery")
        if self.case=="superseded":
            self.release.set()
            await asyncio.wait_for(self.finished.wait(),10)
            await p.wait_for_timeout(420)
            await self.drawn("late",year,s)
        self.check(any(x["path"].endswith(self.target) and "ABORTED" in x["error"]
                       for x in self.report["failed_transfers"]),"obsolete fetch not cancelled")
        # Force an independent redraw after recovery. A blank restored buffer cannot pass.
        await p.click('[data-year="1924"]')
        await self.ready("1924")
        await p.click(f'[data-year="{year}"]')
        await self.drawn("redrawn",year,s)

    async def mesh(self):
        p=self.p
        await p.select_option("#layer","mass")
        await self.drawn("before","1924")
        await p.locator('.milestones button[value="1898"]').click()
        await asyncio.wait_for(self.sent.wait(),10)
        await p.evaluate("window.scrollTo(0,0)")
        pending=await self.frame("loading")
        self.check(pending["state"]=="loading" and pending["meshes"]==0,"study not pending")
        await self.transition(True)
        await self.paused("lost")
        # A different milestone is selected before the held Arch arrives.
        await p.locator('.milestones button[value="1941"]').click()
        await p.evaluate("window.scrollTo(0,0)")
        s=await self.paused("new-study")
        self.check(s["date"]=="1941-12-31","latest milestone not selected")
        await self.transition(False)
        current=await self.drawn("restored","1924")
        self.check("library" in current["selected"] and current["meshes"]>0 and
                   current["phase"] and current["selection"]=="visible","missing library study")
        models=[r["path"] for r in self.report["requests"] if r["path"].endswith(".glb")]
        self.check(sum(path.endswith(self.target) for path in models)==1 and
                   any(path.endswith("bldg_bk_central_library_1941-1941.glb") for path in models),
                   "unexpected study requests during recovery")
        self.release.set()
        await asyncio.wait_for(self.finished.wait(),10)
        await p.wait_for_timeout(420)
        await self.drawn("late","1924",current)
        self.check(any(r["path"].endswith(self.target) and "ABORTED" in r["error"]
                       for r in self.report["failed_transfers"]), "obsolete Arch request not cancelled")
        await p.locator('.milestones button[value="1941"]').click()
        await p.evaluate("window.scrollTo(0,0)")
        await self.drawn("redrawn","1924",current)

    async def pinch(self):
        # Two simultaneous touch contacts. Test scene controls separately from page zoom.
        p=self.p
        session=await p.context.new_cdp_session(p)
        before=self.steps["inverse"]
        x,y,w,h=before["box"]
        try:
            for radius in (40,48,57,64,73):
                points=[dict(id=i+1,x=x+w/2+direction*radius,y=y+h/2)
                        for i,direction in enumerate((-1,1))]
                await session.send("Input.dispatchTouchEvent",dict(
                    type="touchStart" if radius==40 else "touchMove",touchPoints=points))
                await p.wait_for_timeout(35)
            await session.send("Input.dispatchTouchEvent",dict(type="touchEnd",touchPoints=[]))
        finally:
            await session.detach()
        moved=await self.drawn("pinched","1924")
        self.check(moved["sample"]!=before["sample"] and moved["pageScale"]==before["pageScale"],
                   "pinch failed to change the scene independently of page zoom")
        await self.transition(True)
        await self.paused("pinch-lost")
        await self.transition(False)
        await self.drawn("pinch-restored","1924",moved)

    async def fixed(self):
        p=self.p
        await p.locator("#plan-list button").last.click()
        await p.evaluate("window.scrollTo(0,0)")
        first=await self.drawn("before","1924")
        if self.mobile:
            await p.set_viewport_size(LANDSCAPE)
            await p.wait_for_timeout(250)
            wide=await self.drawn("landscape","1924")
            self.check(wide["viewport"]==[844,390] and wide["client"]!=first["client"],
                       "no landscape layout change")
            await p.set_viewport_size(PORTRAIT)
            await p.wait_for_timeout(250)
            await self.drawn("portrait","1924",first)
        await self.transition(True)
        await self.paused("lost")
        if self.mobile:
            await p.set_viewport_size(LANDSCAPE)
            await p.wait_for_timeout(250)
            await self.paused("lost-landscape")
        await self.transition(False)
        restored=await self.drawn("restored","1924",wide if self.mobile else first)
        self.check(restored["pixels"]==(wide if self.mobile else first)["pixels"],
                   "restored dimensions differ from healthy view")
        if self.mobile:
            await p.set_viewport_size(PORTRAIT)
            await p.wait_for_timeout(250)
            await self.drawn("returned","1924",first)
        for name,s in self.steps.items():
            if s["lost"]:
                continue
            pose=s["pose"]
            self.check(pose and pose["width"]==120,name+" lost fixed width")
            if pose:
                span=2/pose["projection"][0]
                s["projected_span"]=span
                self.check(abs(span-first["pose"]["span"])<1e-6 and pose["css"]==s["client"]
                           and pose["pixels"]==s["pixels"],name+" changed orthographic span")
        await self.zoom(first)
        if self.mobile and self.args.engine=="chromium":
            await self.pinch()

    async def run(self):
        p=self.p=await self.browser.new_page(offline=True,service_workers="block",
            viewport=PORTRAIT if self.mobile else DESKTOP,
            is_mobile=self.mobile and self.args.engine!="firefox",
            has_touch=self.mobile,device_scale_factor=2 if self.mobile else 1)
        p.set_default_timeout(13000)
        p.on("pageerror",lambda e:self.report["page_errors"].append(str(e)[:220]))
        p.on("console",lambda m:self.report["console"].append(m.text[:220]) if m.type=="error" else None)
        p.on("requestfailed",lambda r:self.report["failed_transfers"].append(
            dict(path=urlsplit(r.url).path,error=r.failure)))
        await p.route("**/*",self.route)
        try:
            await p.goto(HOST+"/?review="+self.slug,wait_until="domcontentloaded")
            await self.ready("1924")
            await p.evaluate(ATTACH)
            if self.case=="mesh":
                await self.mesh()
            elif self.target:
                await self.interrupt()
            elif self.case=="fixed":
                await self.fixed()
            else:
                await self.steady()
        except Exception as exc:
            self.errors.append(str(exc)[:280] or type(exc).__name__)
        finally:
            self.release.set()
            await p.close()
        self.check(not self.report["console"] and not self.report["page_errors"],"browser errors")
        print(self.prefix,self.errors,flush=True)
        return self.report


async def run(args):
    args.root,args.out=args.root.resolve(),args.out.resolve()
    if args.out.is_relative_to(args.root) or args.out.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Capture privately outside the build and checkout")
    args.out.mkdir(parents=True,exist_ok=False)
    report=dict(public=False,historical_approval=False,baseline=args.baseline,flows=[],
                index_sha256=digest((args.root/"index.html").read_bytes()),scenes={})
    for area in set(CASES.values()):
        data=(args.root/"review"/area/"scene.json").read_bytes()
        scene=json.loads(data)
        if scene["slug"]!=area or scene["public"] is not False:
            raise ValueError(area)
        report["scenes"][area]=digest(data)
    async with async_playwright() as pw:
        report["available"]={engine.name:Path(engine.executable_path).is_file()
                             for engine in (pw.chromium,pw.firefox,pw.webkit)}
        report["system_chromium"]=bool(shutil.which("chromium"))
        report["system_firefox"]=bool(shutil.which("firefox"))
        engine=getattr(pw,args.engine)
        options={} if args.engine!="chromium" else dict(
            executable_path=shutil.which("chromium"),args=["--enable-unsafe-swiftshader"])
        browser=await engine.launch(**options)
        report.update(browser=args.engine,version=browser.version)
        for mobile in (False,True):
            for case in CASES:
                if args.only and case not in args.only:
                    continue
                report["flows"].append(await Flow(args,browser,case,mobile).run())
                (args.out/"measurements.json").write_text(json.dumps(report,indent=2)+"\n")
        await browser.close()
    failures=sum(bool(f["checks_failed"]) for f in report["flows"])
    print(len(report["flows"]),"flows,",failures,"with unmet gates")
    if failures and not args.baseline:
        raise SystemExit(1)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("out",type=Path)
    cli.add_argument("--baseline",action="store_true")
    cli.add_argument("--only",action="append",choices=CASES)
    cli.add_argument("--engine",choices=["chromium","firefox","webkit"],default="chromium")
    asyncio.run(run(cli.parse_args()))

"""Offline R1D request, rendering and recovery tests against a private static build.

A fresh, service-worker-free page per flow. No external server or real HTTP faults.
Use --baseline for the pre-delivery app. It records unmet gates instead of exiting 1.
"""
import argparse
import asyncio
import hashlib
import io
import json
from pathlib import Path
import shutil
from time import perf_counter
from urllib.parse import unquote, urlsplit

from PIL import Image
from playwright.async_api import async_playwright, Error as BrowserError


AREAS = ("charlotte_st", "eastern_pkwy", "union_square", "astoria_33_31")
HOST = "https://review.invalid"
ARCH = "bldg_bk_gap_arch_1892.glb"
READY = """([area, year, layer, legacy]) => {
 const c=document.querySelector('#review-scene');
 return c?.dataset.area===area && c.dataset.draws>0 &&
   document.querySelector('#layer')?.value===layer &&
   document.querySelector('#vintage')?.innerText.split(' ')[0]===year &&
   (legacy || (c.dataset.state==='ready' && c.dataset.displayedYear===year));
}"""
FRAMES = "()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(performance.now()))))"
STATE = """()=> {
 const q=s=>document.querySelector(s), c=q('#review-scene')?.dataset;
 const visible=s=>!!q(s)?.getClientRects().length;
 return {area:c?.area,year:c?.displayedYear??'',state:c?.state,draws:Number(c?.draws||0),
   pressed:q('#dates [aria-pressed=true]')?.dataset.year??'',
   meshes:Number(c?.meshCount||0),caption:q('#vintage')?.innerText,layer:q('#layer')?.value,
   alert:visible('#load-error[role=alert]')?q('#load-error').innerText:'',
   retry:visible('#retry')&&!q('#retry').disabled,
   overflow:document.documentElement.scrollWidth>innerWidth};
}"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def category(name):
    if name.endswith("/scene.json"):
        return "scene"
    if name.startswith("review/") and name.endswith((".png", ".webp")):
        return "image"
    return "mesh" if name.endswith(".glb") else "shell"


class Flow:
    def __init__(self, runner, width, area, case, target="", action=""):
        self.runner, self.area, self.target, self.action = runner, area, target, action
        self.width, self.case = width, case
        self.report = dict(width=width, area=area, case=case, target=target, action=action,
                           requests=[], steps=[], console=[], page_errors=[], checks_failed=[])
        self.requests = self.report["requests"]
        self.injected = asyncio.Event()
        self.release = asyncio.Event()
        self.finished = asyncio.Event()
        self.cursor = 0

    def check(self, condition, message):
        if not condition:
            self.report["checks_failed"].append(message)

    async def route(self, route):
        url = urlsplit(route.request.url)
        name = unquote(url.path).lstrip("/") or "index.html"
        path = (self.runner.root/name).resolve()
        if (url.scheme != "https" or url.netloc != "review.invalid"
                or not path.is_relative_to(self.runner.root) or not path.is_file()):
            self.check(False, "blocked unexpected request " + name)
            await route.abort()
            return
        row = dict(path=name, kind=category(name), bytes=0)
        self.requests.append(row)
        fault = name.endswith(self.target) and self.action and not self.injected.is_set()
        if fault:
            self.injected.set()
            row["fault"] = self.action
            if self.action == "503":
                await route.fulfill(status=503, body="")
                return
            if self.action in ("incomplete","repadded"):
                if self.action == "incomplete":
                    doc = json.loads(path.read_bytes())
                    del doc["box"]
                    body = json.dumps(doc).encode()
                else:
                    # Identical parsed object but a different byte sequence.
                    body = path.read_bytes()+b" "
                row["bytes"] = len(body)
                await route.fulfill(body=body, content_type="application/json")
                return
            if self.action == "mesh-swap":
                path = self.runner.root/self.runner.other_mesh
                row["served"] = path.name
            if self.action == "substitute":
                # Valid but unrelated file. A decoder alone cannot reject this.
                path = self.runner.root/self.runner.images[self.area]["2024"]
                row["served"] = path.name
            if self.action == "hold":
                await self.release.wait()
        try:
            await route.fulfill(path=path)
            row["bytes"] = path.stat().st_size
        except BrowserError:
            if not (fault and self.action == "hold"):
                self.check(False, "unexpected cancellation " + name)
            row["cancelled"] = True
        finally:
            if fault:
                self.finished.set()

    async def start(self):
        self.page = p = await self.runner.browser.new_page(
            offline=True, service_workers="block", viewport=dict(width=self.width,
            height=844 if self.width == 390 else 900), is_mobile=self.width == 390,
            has_touch=self.width == 390, device_scale_factor=2 if self.width == 390 else 1)
        p.set_default_timeout(30000)
        await p.route("**/*", self.route)
        p.on("pageerror", lambda error: self.report["page_errors"].append(str(error)[:200]))
        p.on("console", lambda msg: self.report["console"].append(msg.text[:220])
             if msg.type == "error" else None)
        p.on("requestfailed", lambda req: self.report.setdefault("failed_transfers", []).append(
            dict(path=urlsplit(req.url).path, error=req.failure)))
        self.since = perf_counter()
        await p.goto(HOST+"/?review="+self.area, wait_until="domcontentloaded")

    async def switch(self, year=None, layer=None):
        self.since = perf_counter()
        if year:
            await self.page.locator(f'#dates [data-year="{year}"]').click()
        if layer:
            await self.page.select_option("#layer", layer)

    async def snapshot(self, step, capture=False):
        await self.page.evaluate(FRAMES)
        elapsed = round((perf_counter()-self.since)*1000)
        state = await self.page.evaluate(STATE)
        batch = self.requests[self.cursor:]
        self.cursor = len(self.requests)
        state.update(step=step, ms=elapsed, n=len(batch), bytes=sum(r["bytes"] for r in batch),
                     images=[Path(r["path"]).name for r in batch if r["kind"]=="image"],
                     mesh_requests=sum(r["kind"]=="mesh" for r in batch))
        self.report["steps"].append(state)
        self.check(not state["overflow"], step+" page overflows")
        if capture:
            file = f"{self.width}-{self.case}-{self.area}-{step}.png"
            data = await self.page.screenshot(path=self.runner.out/file)
            state.update(frame=file, sha256=digest(data))
            node = self.page.locator("#review-scene")
            canvas = await node.bounding_box() if await node.count() else None
            if canvas:
                im = Image.open(io.BytesIO(data)).convert("RGB")
                dpr = im.width/self.width
                bounds = [round((canvas[axis]+ratio*canvas[dim])*dpr)
                          for ratio in (.31,.69) for axis,dim in (("x","width"),("y","height"))]
                center = im.crop(bounds)
                state["center_colors"] = len(center.getcolors(center.width*center.height))
                state["center_digest"] = digest(center.tobytes())
                # Avoid the alert at 44% and the floating toolbar at the bottom.
                lower = im.crop((bounds[0], round((canvas["y"]+.69*canvas["height"])*dpr),
                                 bounds[2], round((canvas["y"]+.76*canvas["height"])*dpr)))
                state["lower_colors"] = len(lower.getcolors(lower.width*lower.height))
        return state

    async def ready(self, step, year, layer="photo", capture=False):
        await self.page.wait_for_function(READY, arg=[self.area,year,layer,self.runner.baseline])
        state = await self.snapshot(step,capture)
        self.check(0 < state["draws"] < 250, step+" draw count")
        if not self.runner.baseline:
            self.check(state["pressed"]==year, step+" highlighted year mismatch")
        self.check(not state["alert"] and not state["retry"], step+" lingering failure")
        if capture and layer == "photo":
            self.check(state.get("center_colors",0)>24, step+" blank photo")
        return state

    async def healthy(self):
        initial = await self.ready("first","1924",capture=True)
        self.check(initial["images"]==["1924.webp"],"extra initial imagery")
        self.check(initial["mesh_requests"]==0,"eager meshes")
        await self.switch(year="1951")
        mid = await self.ready("switch","1951",capture=True)
        self.check(mid["images"]==["1951.webp"] and not mid["mesh_requests"],"switch demand")
        self.check(mid["center_digest"]!=initial["center_digest"],"image unchanged")
        await self.switch(layer="swipe")
        swipe = await self.ready("swipe","1951","swipe")
        self.check(swipe["images"]==["2024.webp"] and not swipe["mesh_requests"],"swipe demand")
        self.check("2024" in swipe["caption"],"swipe reference year missing")
        await self.switch(layer="photo")
        retained = await self.ready("exit-swipe","1951")
        self.check(not retained["n"],"cached 1951 fetched again")
        await self.switch(year="1924")
        revisit = await self.ready("revisit","1924")
        if not self.runner.baseline:
            self.check(revisit["images"]==["1924.webp"],"two-image eviction policy")
        if self.area in AREAS[:2]:
            await self.switch(layer="mass")
            mass = await self.ready("mass","1924","mass")
            self.check(mass["mesh_requests"]>0 and mass["meshes"]>0, "missing deferred meshes")
            self.check(not mass["images"],"mass fetched image")

    async def failure(self):
        # Old app can fail before the requested switch because it fetches everything.
        year, layer = "1924", "photo"
        if not self.runner.baseline and self.case in ("switch-503","swipe-503","mesh-503","wrong-mesh"):
            await self.ready("first","1924")
            self.check(not self.injected.is_set(), "unselected asset fetched on entry")
            if self.case=="switch-503":
                year="1951"
                await self.switch(year=year)
            else:
                layer="mass" if self.target==ARCH else "swipe"
                await self.switch(layer=layer)
        await asyncio.wait_for(self.injected.wait(),30)
        if self.runner.baseline:
            if self.action in ("substitute","mesh-swap"):
                await self.page.wait_for_function(READY, arg=[self.area,year,layer,True])
            else:
                await self.page.wait_for_timeout(2000)
        else:
            try:
                await self.page.wait_for_selector("#load-error[role=alert]", timeout=9000)
            except BrowserError:
                self.check(False,"alert timeout")
        bad = await self.snapshot("fault",True)
        self.check(bool(bad["alert"] and bad["retry"]), "no actionable alert and retry")
        if self.target == ARCH:
            self.check(bad["year"]=="1924" and bad["meshes"]>0, "lost valid image or other meshes")
            if not self.runner.baseline:
                self.check(bad["state"]=="error" and bad["meshes"]==1 and bad["draws"]>0,
                           "expected one remaining visible model")
        elif self.target != "scene.json":
            self.check(not bad["year"] and bad.get("state")=="error", "failure did not clear image")
            if not self.runner.baseline:
                self.check(self.target[:4] in bad["alert"],"missing year absent from alert")
            if not self.runner.baseline or self.action=="substitute":
                self.check(bad.get("lower_colors",999)<10 and bad["draws"]==0, "unexpected pixels on failed image")
        if not bad["retry"]:
            return
        self.since=perf_counter()
        await self.page.click("#retry")
        ok = await self.ready("retry",year,layer,True)
        requests = [r for r in self.requests if r["path"].endswith(self.target)]
        self.check(len(requests)==2 and requests[-1]["bytes"]>0,"retry did not refetch the failed object once")
        if self.target==ARCH:
            self.check(ok["meshes"]>bad["meshes"],"mesh not restored")
            self.check(ok["mesh_requests"]==1,"successful meshes fetched again")
        if self.target!="scene.json":
            self.check(ok["n"]==1,"retry fetched unrelated objects")

    async def race(self):
        await self.ready("first","1924")
        await self.switch(year="1951")
        await asyncio.wait_for(self.injected.wait(),15)
        pending=await self.snapshot("waiting",True)
        self.check(pending.get("state")=="loading" and not pending["year"],"stale year during load")
        self.check(pending["pressed"]==pending["caption"]=="1951", "stale selection during load")
        self.check(pending["draws"]==0 and pending.get("lower_colors",999)<10,
                   "stale image during load")
        await self.switch(year="1996")
        current=await self.ready("superseded","1996",capture=True)
        self.release.set()
        await asyncio.wait_for(self.finished.wait(),10)
        await self.page.wait_for_timeout(350)
        final=await self.snapshot("late",True)
        self.check(final["year"]=="1996" and final["caption"]=="1996" and not final["alert"],
                   "late response changed year or raised alert")
        self.check(current["center_digest"]==final["center_digest"],"late response changed visible pixels")
        self.check(any(r["path"].endswith(self.target) and "ABORTED" in r["error"]
                       for r in self.report.get("failed_transfers",[])), "obsolete request not cancelled")

    async def run(self):
        try:
            await self.start()
            if self.action=="hold":
                await self.race()
            elif self.action:
                await self.failure()
            else:
                await self.healthy()
        except Exception as exc:
            self.check(False,str(exc)[:320] or type(exc).__name__)
        finally:
            self.release.set()
            if hasattr(self,"page"):
                await self.page.close()
        self.check(not self.report["page_errors"], "unhandled page error")
        for msg in self.report["console"]:
            if not (self.action=="503" and "Failed to load resource" in msg and "503" in msg):
                self.check(False,"unexpected console error")
        print(self.width,self.area,self.case,self.report["checks_failed"],flush=True)
        return self.report


class Replay:
    def __init__(self,args):
        self.root,self.out=args.root.resolve(),args.out.resolve()
        self.baseline=args.baseline
        self.pinned=args.pinned
        self.reference=args.reference
        self.widths=args.widths or [1440,390]
        self.images={}
        if self.out.is_relative_to(self.root) or self.out.is_relative_to(Path(__file__).resolve().parents[1]):
            raise ValueError("Capture frames in a fresh private location outside the build and checkout")
        self.out.mkdir(exist_ok=False,parents=True)
        self.report=dict(public=False,historical_approval=False,baseline=self.baseline,
                         pinned=self.pinned, index_sha256=digest((self.root/"index.html").read_bytes()),
                         scene_sha256={},verified_assets={},runs=[])
        for slug in AREAS:
            data=(self.root/"review"/slug/"scene.json").read_bytes()
            doc=json.loads(data)
            if doc["public"] is not False or doc["slug"]!=slug:
                raise ValueError("Unexpected scene: "+slug)
            self.report["scene_sha256"][slug]=digest(data)
            self.images[slug]={}
            if slug=="eastern_pkwy":
                self.other_mesh = next(r["mesh"] for r in doc["records"]
                    if r.get("mesh") and not r["mesh"].endswith(ARCH))
                if not (self.root/self.other_mesh).resolve().is_relative_to(self.root):
                    raise ValueError("Unexpected comparison mesh path")
            if set(doc["images"])!={"1924","1947","1951","1996","2024"}:
                raise ValueError("Unexpected reference years for "+slug)
            for year,row in doc["images"].items():
                self.verify_asset(row["path"], row["sha256"])
                self.images[slug][year]=row["path"]
            if not self.baseline:
                for row in doc["records"]:
                    if row.get("mesh"):
                        self.verify_asset(row["mesh"], row["mesh_sha256"])
                    for study in row.get("studies",[]):
                        self.verify_asset(study["path"], study["sha256"])

    def verify_asset(self, name, expected):
        path=(self.root/name).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("Unexpected asset location: "+name)
        data=path.read_bytes()
        if digest(data)!=expected:
            raise ValueError("Asset integrity failed: "+name)
        self.report["verified_assets"][name]=dict(bytes=len(data), sha256=expected)

    def compare(self):
        """Compare only matching canvas crops on the same browser and machine."""
        other=json.loads(self.reference.read_bytes())
        if other["chromium"]!=self.report["chromium"] or any(r["checks_failed"] for r in other["runs"]):
            raise ValueError("Reference must be a successful run in the same Chromium version")

        def cropped(report):
            return {(r["area"],r["width"],r["case"],s["step"]):s["center_digest"]
                    for r in report["runs"] for s in r["steps"] if "center_digest" in s}

        expected,actual=cropped(other),cropped(self.report)
        same_assets=other["verified_assets"]==self.report["verified_assets"]
        differences=[k for k in expected if expected[k]!=actual.get(k)]
        self.report["comparison"]=dict(other_index=other["index_sha256"],same_assets=same_assets,
                                       expected_crops=len(expected),different_or_missing=differences)
        if not expected or not same_assets or differences:
            raise ValueError("Peer comparison failed. See measurements.json")

    def cases(self):
        for width in self.widths:
            for area in AREAS:
                yield Flow(self,width,area,"clean")
        mobile=min(self.widths)
        desktop=max(self.widths)
        yield Flow(self,mobile,"astoria_33_31","incomplete","scene.json","incomplete")
        if self.pinned:
            yield Flow(self,mobile,"union_square","repadded","scene.json","repadded")
        yield Flow(self,mobile,"eastern_pkwy","wrong-mesh",ARCH,"mesh-swap")
        for width,area,name,target in [
            (mobile,"astoria_33_31","scene-503","scene.json"),
            (desktop,"union_square","first-503","1924.webp"),
            (mobile,"union_square","wrong-image","1924.webp"),
            (mobile,"charlotte_st","switch-503","1951.webp"),
            (desktop,"union_square","swipe-503","2024.webp"),
            (desktop,"eastern_pkwy","mesh-503",ARCH),
        ]:
            yield Flow(self,width,area,name,target,"substitute" if name=="wrong-image" else "503")
        if not self.baseline:
            yield Flow(self,mobile,"astoria_33_31","stale","1951.webp","hold")

    async def run(self,only):
        async with async_playwright() as pw:
            self.browser=await pw.chromium.launch(executable_path=shutil.which("chromium"),
                args=["--enable-unsafe-swiftshader"])
            self.report["chromium"]=self.browser.version
            for flow in self.cases():
                if only and flow.case not in only:
                    continue
                self.report["runs"].append(await flow.run())
                (self.out/"measurements.json").write_text(json.dumps(self.report,indent=2)+"\n")
            await self.browser.close()
        runs=self.report["runs"]
        if not runs:
            raise ValueError("No matching QA cases")
        failed=sum(bool(r["checks_failed"]) for r in runs)
        print(len(runs),"flows,",failed,"with unmet gates")
        if failed and not self.baseline:
            raise SystemExit(1)
        if self.reference:
            try:
                self.compare()
            finally:
                (self.out/"measurements.json").write_text(json.dumps(self.report,indent=2)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--baseline",action="store_true")
    cli.add_argument("--pinned",action="store_true",help="Compact build with pinned scene digests")
    cli.add_argument("--reference",type=Path,help="Prior full measurements.json for local parity checks")
    cli.add_argument("--width",dest="widths",action="append",type=int,choices=[390,1440])
    cli.add_argument("--only",action="append",help="Filter by case name, for diagnosis")
    args=cli.parse_args()
    asyncio.run(Replay(args).run(args.only))

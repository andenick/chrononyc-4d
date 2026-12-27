"""Check selected model/line pixels against a same-layout reference, privately."""
import argparse
import io
import json
from pathlib import Path
import shutil

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from qa_r1e_mobile import HOST, Q, READY, SCALE, SETTLE, Test, sha
from qa_r1f_resilience import ATTACH

REFERENCE = ".caption,.compass,.tools { visibility:hidden!important }"
# The reference must differ only by overlay visibility. Keep all grid dimensions.
MEASURE = """()=>{
 const q=s=>document.querySelector(s);
 const box=s=>{const b=q(s).getBoundingClientRect();return [b.left,b.top,b.right,b.bottom]};
 const c=q('canvas');
 return {box:box('canvas'),stage:box('#stage'),caption:box('.caption'),tools:box('.tools'),
   label:q('#view-label').textContent,notice:q('#notice').textContent,source:q('#source-note').textContent,
   paused:!q('#context-loss').hidden,state:c.dataset.state,year:c.dataset.displayedYear,
   pause:box('#context-loss'),failed:!q('#failure').hidden,
   navOverflow:q('nav').scrollWidth-q('nav').clientWidth,
   dateOverflow:q('#dates').scrollWidth-q('#dates').clientWidth,
   viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,page_scale:visualViewport.scale,overflow:document.documentElement.scrollWidth-innerWidth,
   css:[c.clientWidth,c.clientHeight],buffer:[c.width,c.height],pose:JSON.parse(c.dataset.pose||'null')};
}"""


class Check(Test):
    def snap(self, name, mask=None):
        p=self.page
        p.evaluate("document.querySelector('#stage').scrollIntoView({block:'start',behavior:'instant'})")
        p.evaluate(SETTLE)
        s=self.snapshots[name]=p.evaluate(MEASURE)
        w,h=s["viewport"]
        d=s["dpr"]
        self.check(abs(s["page_scale"]-1)<.01,name+" page auto-scaled")
        l,t,r,b=s["stage"]
        self.check(l>=0 and t>=-1 and r<=w+1 and b<=h+1,name+" stage off screen")
        self.check(s["overflow"]<=0,name+" page overflow")
        self.check(s["caption"][3]<=s["tools"][1],name+" caption overlaps tools")
        self.check(s["paused"]==(name=="paused-landscape"),name+" wrong pause alert state")
        self.check(s["failed"]==(name=="fault"),name+" wrong retry alert state")
        if w>=831:
            self.check(s["navOverflow"]<=1 and s["dateOverflow"]<=1,name+" navigation overflow")
        path=self.args.out/(self.prefix+"-"+name+".png")
        raw=p.screenshot(path=path)
        s.update(frame=path.name,sha256=sha(raw))
        rgb=np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"))
        left,top,right,bottom=[round(x*d*s["page_scale"]) for x in s["box"]]
        img=rgb[max(top,0):bottom,max(left,0):right]
        if s["failed"]:
            self.check(name=="fault" and not s["year"] and not s["source"] and
                       "unavailable" in s["notice"].lower(),name+" stale error message")
            return
        if s["paused"]:
            self.check(s["caption"][3]<=s["pause"][1] and s["pause"][3]<=s["tools"][1],
                       name+" overlapping pause alert")
            s["white_pixels"]=int((img>245).all(axis=-1).sum())
            self.check(s["state"]=="lost" and s["label"]=="Graphics paused" and not s["year"],name+" loss not shown")
            self.check("paused" in s["notice"].lower() and not s["source"],name+" stale sidebar")
            self.check(s["white_pixels"]<img.shape[0]*img.shape[1]*.05,name+" white canvas")
            return
        self.check(s["state"]=="ready" and all(abs(a*d-b)<=1 for a,b in zip(s["css"],s["buffer"])),name+" invalid drawing buffer")
        if mask is None:
            return
        refpath=path.with_name(path.stem+"-reference.png")
        blob=p.screenshot(path=refpath,style=REFERENCE)
        ref=np.asarray(Image.open(io.BytesIO(blob)).convert("RGB"))[max(top,0):bottom,max(left,0):right]
        if mask=="arch":
            # Warm clay on a monochrome 1924 photograph. Other meshes are cool.
            red,green,blue=ref.astype(np.int16).transpose(2,0,1)
            hit=(red>110)&(red>green+3)&(green>blue+12)
        else:
            hit=(ref==[255,114,41]).all(axis=-1)
        count=int(hit.sum())
        hidden=int((hit & (img!=ref).any(axis=-1)).sum())
        s.update(reference=refpath.name,reference_sha256=sha(blob),target=mask,pixels=count,obscured=hidden)
        self.check(count>(500 if mask=="arch" else 75),name+" selection missing")
        self.check(hidden==0,name+" obscured pixels "+str(hidden))
        if count:
            yy,xx=np.where(hit)
            s["bounds"]=[int(x) for x in (xx.min(),yy.min(),xx.max(),yy.max())]
            self.check(min(xx.min(),yy.min(),img.shape[1]-1-xx.max(),img.shape[0]-1-yy.max())>0,name+" clipped by canvas")

    def exercise(self):
        p=self.page
        width,height=self.report["width"],self.report["height"]
        if self.area==Q:
            self.report.update(bin="4009053",year="1947",inventory="inkn-q76z-106988-0")
        else:
            self.report.update(study="1898")
        p.set_default_timeout(25000)
        p.goto(HOST+"/?review="+self.area,wait_until="domcontentloaded")
        p.wait_for_function(READY,arg=["","1924"])
        if self.report["scale"]!=100:
            p.evaluate(SCALE,self.report["scale"]/100)
        if self.area==Q:
            p.locator('[data-case="4009053"][value="1947"]').tap()
            p.wait_for_function(READY,arg=["4009053","1947"])
            self.snap("map","orange")
            self.check("Street offsets" in self.snapshots["map"]["label"],"missing map warning")
            p.select_option("#layer","inventory")
            p.wait_for_function(READY,arg=["","2024"])
            key=self.report["inventory"]
            p.fill("#extra-search",key)
            p.select_option("#extra-list",value=key)
            p.wait_for_function("k=>document.querySelector('#extra-note').innerText.includes(k)",arg=key)
            mask="orange"
        else:
            p.select_option("#layer","mass")
            p.wait_for_function(READY,arg=["","1924"])
            p.locator('.milestones button[value="1898"]').tap()
            p.wait_for_function(READY,arg=["3347227","1924"])
            p.locator("#closer").tap()
            mask="arch"
        self.snap("portrait",mask)
        p.set_viewport_size(dict(width=height,height=width))
        self.snap("landscape",mask)
        p.set_viewport_size(dict(width=width,height=height))
        if self.area!=Q or width!=390:
            return
        p.locator("#plan-list button").last.tap()
        p.wait_for_function(READY,arg=["","2024"])
        self.snap("fixed")
        a=self.snapshots["fixed"]
        self.check(a["css"]==[390,405] and a["pose"]["width"]==120,"fixed plan changed")
        p.evaluate(ATTACH)
        p.evaluate("probe.ext.loseContext()")
        p.wait_for_function("()=>probe.events.length===1 && probe.events[0].trusted")
        p.locator('[data-year="1996"]').tap()
        p.set_viewport_size(dict(width=height,height=width))
        self.snap("paused-landscape")
        p.evaluate("probe.ext.restoreContext()")
        p.wait_for_function(READY,arg=["","1996"])
        self.report["events"]=events=p.evaluate("probe.events")
        self.check(len(events)==2 and all(e["trusted"] for e in events),"missing trusted loss or restore")
        self.snap("restored")
        a=self.snapshots["restored"]
        self.check(not a["paused"] and "paused" not in a["notice"].lower(),"stale pause after recovery")
        self.check(a["pose"]["width"]==120 and abs(2/a["pose"]["projection"][0]-a["pose"]["span"])<1e-6,"lost span")
        # A valid file from the wrong year must not leave source claims up.
        p.route("**/1924.webp",lambda r:r.fulfill(path=self.args.root/"review"/Q/"1951.webp"))
        p.locator('[data-year="1924"]').tap()
        p.wait_for_function("()=>document.querySelector('canvas').dataset.state==='error'")
        self.snap("fault")
        p.unroute("**/1924.webp")
        p.locator("#retry").tap()
        p.wait_for_function(READY,arg=["","1924"])
        self.snap("retry")
        self.check(bool(self.snapshots["retry"]["source"]),"missing source on retry")


def main(args):
    args.root,args.out=args.root.resolve(),args.out.resolve()
    if args.out.is_relative_to(args.root) or args.out.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Use a fresh private directory outside the build and checkout")
    args.out.mkdir(parents=True,exist_ok=False)
    report=dict(public=False,historical_approval=False,index_sha256=sha((args.root/"index.html").read_bytes()),
                scenes={a:sha((args.root/"review"/a/"scene.json").read_bytes()) for a in (Q,"eastern_pkwy")},flows=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium"),args=["--enable-unsafe-swiftshader"])
        report["chromium"]=browser.version
        for w,h in ((390,844),(320,568)):
            for scale in (150,100):
                for area in (Q,"eastern_pkwy"):
                    report["flows"].append(Check(args,browser,area,w,h,scale).run())
                    (args.out/"measurements.json").write_text(json.dumps(report,indent=2)+"\n")
        browser.close()
    failures=sum(bool(flow["checks_failed"]) for flow in report["flows"])
    print(len(report["flows"]),"flows,",failures,"with unmet gates")
    if failures:
        raise SystemExit(1)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("out",type=Path)
    main(cli.parse_args())

"""Stage the street comparison in an isolated copy of the R1K review build."""
import json
from pathlib import Path
from collections import Counter
import argparse
import math
from PIL import Image
from r1h_light import ROOT, digest, require

HERE=ROOT/"research/r1/twelfth"
DESIGN=json.loads((HERE/"street/design.json").read_bytes())
BINS=[b for area in DESIGN["targets"].values() for b in area]
DATASETS={"kj4p-ruqc":("bin","legalstories"),"ic3t-wcy2":("bin__","existingno_of_stories"),
          "w9ak-ipjd":("bin","existing_stories")}


def counts(folder):
    result={b:{} for b in BINS}
    ledger=[]
    for ds,(field,levels) in DATASETS.items():
        groups,records=[],[]
        for kind,out in [("n",groups),("records",records)]:
            file=folder/(ds+kind)
            raw=file.read_bytes()
            receipt=json.loads(file.with_suffix(".receipt").read_bytes())
            require(receipt["sha256"]==digest(raw) and receipt["bytes"]==len(raw),"Changed filing response")
            ledger.append(receipt)
            out.extend(json.loads(raw))
        expected={r[field]:int(r["n"]) for r in groups}
        require(set(expected)<=set(BINS) and Counter(r[field] for r in records)==expected,"Truncated or unrelated records")
        for b in BINS:
            rows=[r for r in records if r[field]==b]
            def values(column):
                a=[float(r.get(column,0)) for r in rows if float(r.get(column,0))>0]
                return dict(positive=len(a),values=sorted(set(a)))
            result[b][ds]=dict(rows=len(rows),stories=values(levels),feet=values("existing_height"))
    return dict(accepted=False,public=False,sources=ledger,records=result)


def library():
    return {group:json.loads((HERE/group/"plates.json").read_bytes()) for group in ("atlas","pilots")}


def poses(group):
    return json.loads((HERE/"independent"/(group+".json")).read_bytes())


def studies(b):
    if b=="3347227":
        revision=json.loads((HERE/"pilots/variant.json").read_bytes())
        return {"variant":dict(path="review/eastern_pkwy/raised.glb",sha256=revision["variant"])}
    if b=="1078701":
        return {"split":json.loads((HERE/"atlas/split.json").read_bytes())}
    return {}


def stage(base,site,cache,out):
    require(base.resolve()!=site.resolve() and not any(p.resolve().is_relative_to(ROOT) for p in [site,out]),"Private copies only")
    report={}
    pending=[]
    readings=json.loads((HERE/"street/filings.json").read_bytes())
    subjects=json.loads((HERE/"street/labels.json").read_bytes())
    catalog=library()
    recommended=poses("poses")
    failed=poses("rejected")
    images={}
    for group,items in catalog.items():
        for item in items:
            require(item["bin"] in BINS and item["id"] not in images,"Unknown subject or duplicate image")
            p=cache/group/item["id"]
            require(p.parent.resolve()==(cache/group).resolve() and not p.is_symlink(),"Invalid plate")
            raw=p.read_bytes()
            require(digest(raw)==item["sha256"] and item["rights"] and item["credit"],"Image provenance")
            with Image.open(p) as im:
                require(im.format=="JPEG","Use an unmodified JPEG")
                w,h=im.size
                rotation=item.get("rotate",0)
                require(rotation in [0,90],"Rotation")
                if rotation==90:
                    w,h=h,w
                x,y,x1,y1=item["box"]
                require(0<=x<x1<=w and 0<=y<y1<=h,"Bad region")
            images[item["id"]]=raw
    for slug,ids in DESIGN["targets"].items():
        rel=Path("review")/slug/"scene.json"
        original=(base/rel).read_bytes()
        target=site/rel
        require(target.resolve().is_relative_to(site.resolve()) and not target.is_symlink(),"Linked output")
        data=json.loads(original)
        require(digest(original)==DESIGN["source"][slug] and data==json.loads(target.read_bytes()) and data["public"] is False,"Scene drift")
        cases=[]
        for b,dates in ids.items():
            (row,)=[r for r in data["records"] if r.get("bin")==b]
            (pose,)=[p for p in recommended[slug] if p["bin"]==b]
            alternatives=[p for p in failed.get(slug,[]) if p["bin"]==b]
            for p in [pose,*alternatives]:
                require(p["eye"][2]==p["target"][2]==1.65 and math.dist(p["eye"],p["target"])>0,"Bad camera")
            plates=[]
            for items in catalog.values():
                for item in items:
                    if item["bin"]!=b:
                        continue
                    path=f"review/{slug}/street-{item['sha256'][:16]}.jpg"
                    plates.append({**item,"path":path})
                    pending.append((site/path,images[item["id"]]))
            if "witness" in subjects[b]:
                dates=dates+[subjects[b]["witness"]["year"]]
            corrections=studies(b)
            if "variant" in corrections:
                v=corrections["variant"]
                mesh=cache/"pilots/variant.glb"
                require(not mesh.is_symlink() and digest(mesh.read_bytes())==v["sha256"],"Variant changed")
                pending.append((site/v["path"],mesh.read_bytes()))
            if "split" in corrections:
                split=corrections["split"]
                (front,)=[r for r in data["records"] if r["id"]==split["uid"]]
                require(front.get("bin")==split["bin"] and front["height"]==60.45,"Unexpected rear tower")
            cases.append(dict(bin=b,uid=row["id"],dates=sorted(set(dates+["2026-12-26"])),pose=pose,
                              rejected=alternatives,plates=plates,filings=readings["records"][b],**subjects[b],**corrections))
        report[slug]=data["street"]=dict(accepted=False,public=False,cases=cases)
        pending.append((target,json.dumps(data,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()))
    require(sum(len(c["plates"]) for a in report.values() for c in a["cases"])==len(images),"Plate count")
    for path,raw in pending:
        require(not path.is_symlink() and path.resolve().is_relative_to(site.resolve()),"Unsafe destination")
        if path.suffix in (".jpg",".glb"):
            require(not path.exists() or path.read_bytes()==raw,"Refuse replacement")
    for path,raw in pending:
        path.write_bytes(raw)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("Verified",len(images),"plates",sum(len(x) for x in images.values()),"bytes")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ["base","site","cache","out"]:
        parser.add_argument(k,type=Path)
    stage(**vars(parser.parse_args()))

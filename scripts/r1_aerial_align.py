"""Fit a bounded translation using modern curb vectors outside reserved crossings.

Independent check readings are frozen in a separate input. Candidate rasters
remain private, never replace source images and never establish G acceptance.
"""
import argparse
import hashlib
import json
import math
import runpy
from pathlib import Path

import cv2
import numpy as np
import requests
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"research/r1/aerial"
SPLIT_SHA="56177326e41799cb43ca46fafc1bb6c68316d2da82e0a4913f6585047c0e405b"
CHECK_SHA="f4fc9a91b327e863d9fec21e4fc1944b08cbde70c567d746559fa43388904f45"
review=runpy.run_path(str(ROOT/"scripts/r1_aerial_review.py"))
source=runpy.run_path(str(ROOT/"scripts/r1_aerial.py"))


def pinned(name,expected):
    payload=(META/name).read_bytes()
    if hashlib.sha256(payload).hexdigest()!=expected:
        raise ValueError(f"Unsealed input {name}")
    return json.loads(payload)


PLAN=pinned("curb_split.json",SPLIT_SHA)
D=PLAN["max_translation_px"]


def support(lines,checks):
    """Sample each polyline at <=1 px spacing, storing a unit normal with each sample."""
    pts=[]
    for line in lines:
        for a,b in zip(line,line[1:]):
            dx,dy=np.subtract(b,a)
            length=math.hypot(dx,dy)
            if length==0:
                continue
            p=np.linspace(a,b,math.ceil(length),endpoint=False)
            pts.append(np.column_stack([p,np.tile([-dy/length,dx/length],(len(p),1))]))
    points=np.vstack(pts)
    uv=points[:,:2]
    keep=np.min(np.minimum(uv,1023-uv),axis=1)>=PLAN["support_border_px"]
    for xy in checks:
        keep &= np.linalg.norm(uv-xy,axis=1)>PLAN["exclusion_radius_px"]
    return points[keep]


def fit(gray,ref,mask):
    """Maximize unsigned gradient alignment. Strong edges saturate to limit outliers."""
    if len(ref)<1000:
        raise ValueError("Insufficient usable curb support")
    img=cv2.GaussianBlur(gray.astype(np.float32),(7,7),1.2)
    x=cv2.Sobel(img,cv2.CV_32F,1,0,scale=.125)
    y=cv2.Sobel(img,cv2.CV_32F,0,1,scale=.125)
    scale=1/(x*x+y*y+64)
    # An opaque source defect must not masquerade as an edge.
    scale[cv2.dilate(mask.astype("uint8"),np.ones((11,11),np.uint8))>0]=0
    u,v=ref[:,:2].round().astype(int).T
    nx,ny=ref[:,2:].T
    score=np.zeros((2*D+1,2*D+1),np.float32)
    for data,weight in ((x*x,nx*nx),(2*x*y,nx*ny),(y*y,ny*ny)):
        target=np.zeros_like(img)
        np.add.at(target,(v,u),weight)
        score+=cv2.matchTemplate(data*scale,target[D:-D,D:-D],cv2.TM_CCORR)
    if np.ptp(score)<=.001:
        raise ValueError("No usable gradient signal")
    j,i=np.unravel_index(np.argmax(score),score.shape)
    return int(i-D),int(j-D)


def status(n,before,after,p95):
    if n<8:
        return "insufficient"
    if after>before:
        return "regression"
    if after>4 or p95>7:
        return "outside_tolerance"
    if after==before:
        return "no_gain"
    return "candidate_only"


def curbs(folder,slug,info):
    area=next(a for a in json.loads((ROOT/"research/expansion/areas.json").read_text()) if a["slug"]==slug)
    w,s,e,n=area["bounds"]
    query={"$where":f"intersects(the_geom,'POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))')","$limit":5000}
    prepared=requests.Request("GET",PLAN["source_url"],params=query).prepare()
    fp=folder/"curbs.json"
    if not fp.exists():
        response=requests.get(prepared.url,timeout=40)
        response.raise_for_status()
        content=response.content
    else:
        content=fp.read_bytes()
    rows=sorted(json.loads(content),key=lambda x:json.dumps(x,sort_keys=True))
    canonical=json.dumps(rows,sort_keys=True,separators=(',',':')).encode()
    spec=PLAN["areas"][slug]
    if len(rows)!=spec["rows"] or hashlib.sha256(canonical).hexdigest()!=spec["canonical_sha256"]:
        raise ValueError("Curb vintage changed. Preserve prior data and plan a new holdout.")
    if not fp.exists():
        fp.write_bytes(content)
    project=Transformer.from_crs(4326,32618,always_xy=True)
    w,s,e,n=info["bounds_utm_edges"]
    dx,dy=info["pixel_size_m"]
    lines=[]
    ids=[]
    for row in rows:
        for line in row["the_geom"]["coordinates"]:
            x,y=project.transform(*np.asarray(line).T,errcheck=True)
            lines.append(np.column_stack(((x-w)/dx-.5,(n-y)/dy-.5)))
            ids.append(row["source_id"])
    return lines,ids,prepared.url


def reference(lines,ids,xy):
    i,j=min(((i,j) for i,line in enumerate(lines) for j in range(len(line))),
            key=lambda t:math.dist(lines[t[0]][t[1]],xy))
    p=lines[i][j]
    if math.dist(p,xy)>5:
        raise ValueError(f"No reference bend at {xy}")
    return ids[i],p


def derivative(folder,slug,year,shift,info):
    """Render from the unwarped source tile collar in one interpolation."""
    area=json.loads((ROOT/"research/expansion"/f"{slug}.json").read_text())
    w,s,e,n=area["box"]
    du,dv=shift
    dx,dy=info["pixel_size_m"]
    area["box"]=[w+du*dx,s-dv*dy,e+du*dx,n-dv*dy]
    layout=source["grid"](area)
    cache=folder/"raw"/str(year)
    pinned_tiles={tuple(map(int,t["url"].split("/")[-2:][::-1])):t for t in info["tiles"]}
    raw={}
    for xy in layout["tiles"]:
        if xy not in pinned_tiles:
            return {"coverage":"insufficient pinned collar"}
        t=pinned_tiles[xy]
        path=cache/(t["url"].split("/tile/")[1].replace("/", "-")+".tile")
        raw[xy]=path.read_bytes()
        if source["digest"](raw[xy])!=t["sha256"]:
            raise ValueError("Tile changed")
    _,image=source["stitch"](layout,raw)
    dest=folder/f"{year}-candidate.jpg"
    source["Image"].fromarray(image).save(dest,quality=93,subsampling=0)
    return {"coverage":"complete","jpg_sha256":review["digest"](dest)}


def align(folder,slug,record):
    folder=folder/slug
    info=json.loads((META/slug/"1924.json").read_text())
    lines,ids,url=curbs(folder,slug,info)
    checks=PLAN["areas"][slug]["checks"]
    xy=np.array([c[1:] for c in checks]).reshape(-1,2)
    refs=[reference(lines,ids,pt) for pt in xy]
    samples=support(lines,xy)
    shifts=[]
    images=[]
    for year in PLAN["epochs"]:
        path=folder/f"{year}.png"
        receipt=json.loads((META/slug/f"{year}.json").read_text())
        if review["digest"](path)!=receipt["png_sha256"] or receipt["box"]!=info["box"]:
            raise ValueError("Native image changed")
        im=cv2.imread(str(path))
        images.append(im)
        shifts.append(fit(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),samples,review["exclusions"](slug,year)))
    observations=pinned("curb_observations.json",CHECK_SHA)["areas"][slug]
    for k,year in enumerate(PLAN["epochs"]):
        shift=shifts[k]
        points=[]
        vectors=[[],[]]
        im=images[k]
        for i,(source_id,ref) in enumerate(refs):
            seen=observations[i][k]
            p={"location":checks[i//2][0],"source_id":source_id,"uv":ref.round(4).tolist(),"observation":seen}
            if seen is not None:
                for index,delta in enumerate(((0,0),shift)):
                    measured=np.subtract(seen,delta)
                    v=review["residual"](ref,measured,info["pixel_size_m"])
                    vectors[index].append(v)
                    p["after_m" if index else "before_m"]=v
                    cv2.arrowedLine(im,tuple(ref.round().astype(int)),tuple(measured),
                                    (255,255,0) if index else (10,80,255),2)
            points.append(p)
        before,after=[review["stats"](vs) if vs else None for vs in vectors]
        state=status(len(vectors[0]),before and before["rmse_m"],after and after["rmse_m"],after and after["p95_m"])
        if max(map(abs,shift))>=D:
            state="search_boundary"
        cv2.imwrite(str(folder/f"{year}-check.png"),im)
        receipt=json.loads((META/slug/f"{year}.json").read_text())
        out={"slug":slug,"year":year,"split_sha256":SPLIT_SHA,"observations_sha256":CHECK_SHA,
             "source_png_sha256":receipt["png_sha256"],"curbs_url":url,"samples":len(samples),
             "sampling_offset_uv":shift,"status":state,"accepted":False,"before":before,"after":after,"points":points}
        if state=="candidate_only":
            out["candidate"]=derivative(folder,slug,year,shift,receipt)
        name=f"align-{year}.json"
        source["write_json"](folder/name,out)
        if record:
            source["write_json"](META/slug/name,out)
        print(slug,year,shift,state,before,after,out.get("candidate"))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder",type=Path)
    ap.add_argument("--record",action="store_true")
    args=ap.parse_args()
    folder=args.folder.resolve()
    if folder.is_relative_to(ROOT) or any("drive" in p.lower() or "argon" in p.lower() for p in folder.parts):
        ap.error("Use local storage outside checkout and sync folders")
    for slug in PLAN["areas"]:
        align(folder,slug,args.record)

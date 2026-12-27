"""Offline diagnostics of fixed native OTI registration, without fitting or modifying imagery."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
META = ROOT/"research/r1/aerial"
YEARS = (1924,1951,1996,2024)

# Road axis crossing estimates read at 2x with a 10-pixel grid, not cadastral GCPs.
# Each row is a CSCL lookup hint followed by observed image centers (u right, v down).
# Care is required around shadows and altered road widths, especially in Manhattan.
READINGS = {
    "union_square": {
        "5 Ave / E 16 St":        [(121,217),(145,224),(129,222),(122,212),(122,217)],
        "Broadway / E 18 St":     [(554,121),(569,130),(569,125),(553,116),(554,119)],
        "University Pl / E 13 St":[(195,768),(198,772),(203,775),(193,765),(196,768)],
        "Broadway / E 13 St":     [(423,874),(429,874),(433,881),(422,870),(421,873)],
        "Irving Pl / E 16 St":    [(955,610),(972,613),(964,621),(955,607),(955,610)],
        "Irving Pl / E 15 St":    [(876,736),(883,740),(887,741),(878,731),(875,737)],
        "4 Ave / E 14 St":        [(600,783),(605,796),(614,791),(602,780),(600,782)],
        "4 Ave / E 13 St":        [(608,961),(608,973),(617,968),(604,958),(608,961)],
    },
    "astoria_33_31": {
        "30 Dr / 30 St":   [(213,90), (235,85), (211,78), (214,85), (212,88)],
        "31 Ave / 30 St":  [(90,276), (100,277),(91,260), (90,275), (89,276)],
        "31 Ave / 32 St":  [(372,432),(404,418),(370,419),(371,431),(370,432)],
        "31 Ave / 33 St":  [(510,513),(538,515),(509,503),(509,512),(508,512)],
        "31 Ave / 34 St":  [(652,590),(681,592),(653,578),(653,589),(652,589)],
        "31 Ave / 35 St":  [(793,668),(816,672),(791,658),(792,666),(793,667)],
        "31 Ave / 36 St":  [(935,745),(965,747),(932,735),(936,741),(935,743)],
        "Broadway / 32 St":[(40,933), (64,941), (38,924), (41,932), (40,931)],
    },
}


def exclusions(slug,year):
    """Conservative opaque source artifacts in the original 1024x1024 grid."""
    x,y = np.meshgrid(np.arange(1024), np.arange(1024))
    if slug=="union_square" and year==1924:
        return (abs(y-(99-20*x/1023))<=5) | (abs(y-(427-13*x/1023))<=12)
    return np.zeros_like(x,dtype=bool)


def residual(ref,obs,pixel_m):
    return [round((obs[0]-ref[0])*pixel_m[0],5), round((ref[1]-obs[1])*pixel_m[1],5)]


def stats(vectors):
    a=np.asarray(vectors,dtype=float)
    r=np.sort(np.linalg.norm(a,axis=1))
    return {
        "count":len(r),
        "mean_east_north_m":a.mean(axis=0).round(3).tolist(),
        "rmse_m":round(float(np.sqrt(np.mean(r*r))),3),
        "median_m":round(float(np.median(r)),3),
        "p95_m":round(float(r[math.ceil(.95*len(r))-1]),3),
        "max_m":round(float(r[-1]),3),
    }


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reference_nodes(slug,box,pixel_m):
    area=json.loads((ROOT/"research/expansion"/f"{slug}.json").read_text())
    if box!=area["box"]:
        raise ValueError("Study window changed")
    nodes={}
    for f in area["features"]:
        if f["kind"]!="street" or f["source"]!="inkn-q76z":
            continue
        for x,y in (f["geom"][0],f["geom"][-1]):
            uv=((x-box[0])/pixel_m[0]-.5,(box[3]-y)/pixel_m[1]-.5)
            node=nodes.setdefault(tuple(map(round,uv)),{"ref":uv,"ids":[]})
            if math.dist(uv,node["ref"])>.01:
                raise ValueError("Ambiguous CSCL vertex")
            node["ids"].append(f["id"])
    return nodes


def review(folder,slug,year,record):
    info=json.loads((META/slug/f"{year}.json").read_text())
    png=folder/slug/f"{year}.png"
    if digest(png)!=info["png_sha256"] or info["size"]!=[1024,1024]:
        raise ValueError("Source grid changed. Reread the observations.")
    im=cv2.imread(str(png))
    mask=exclusions(slug,year)
    im[mask]=(80,25,210)
    fp=folder/slug/f"{year}-exclude.png"
    if not cv2.imwrite(str(fp),mask.astype("uint8")*255):
        raise IOError("Cannot save mask")
    nodes=reference_nodes(slug,info["box"],info["pixel_size_m"])
    points=[]
    for name,row in READINGS[slug].items():
        lookup=row[0]
        node=nodes[lookup]
        if len(node["ids"])<3:
            raise ValueError("Missing crossing")
        obs=row[1+YEARS.index(year)]
        if mask[obs[1],obs[0]]:
            raise ValueError("Obscured observation")
        ref=node["ref"]
        v=residual(ref,obs,info["pixel_size_m"])
        points.append({
            "location":name,"cscl_features":sorted(node["ids"]),
            "reference_uv":np.round(ref,5).tolist(),"observed_uv":obs,
            "quadrant":("N" if ref[1]<512 else "S")+("W" if ref[0]<512 else "E"),
            "east_north_m":v,"r_m":round(math.hypot(*v),3),
        })
        cv2.circle(im,lookup,7,(0,255,255),1)
        cv2.arrowedLine(im,lookup,obs,(255,180,0),2)
        cv2.drawMarker(im,obs,(0,40,255),cv2.MARKER_CROSS,8,1)
    vectors=[p["east_north_m"] for p in points]
    report={
        "slug":slug,"year":year,"source_png_sha256":info["png_sha256"],
        "method":"Modern CSCL crossing vs visually estimated road axes. Not blind, not fit, not surveyed.",
        "axes":"Reference and observed zero-based pixel centers. Observed minus modern reference in metres.",
        "accepted":False,"fit_count":0,"excluded_pixels":int(mask.sum()),"mask_sha256":digest(fp),
        "native":stats(vectors),"east_displacement_negative":stats([(x+20,y) for x,y in vectors]),
        "quadrants":{q:stats(vs) if (vs:=[p["east_north_m"] for p in points if p["quadrant"]==q]) else None
                     for q in ("NW","NE","SW","SE")},
        "points":points,
    }
    payload=json.dumps(report,indent=2)+"\n"
    (folder/slug/f"review-{year}.json").write_text(payload)
    if record:
        (META/slug/f"review-{year}.json").write_text(payload)
    if not cv2.imwrite(str(folder/slug/f"{year}-residuals.png"),im):
        raise IOError("Cannot write diagnostics")
    print(slug,year,report["native"],report["excluded_pixels"])


def make_contact_sheets(folder, slug):
    """Read-only QA aid. Columns are years, markers 10 original pixels apart."""
    sheets = []
    for year in YEARS:
        im = cv2.imread(str(folder / slug / f"{year}.png"))
        bordered = cv2.copyMakeBorder(im,70,70,70,70,cv2.BORDER_CONSTANT)
        cuts = []
        for row in READINGS[slug].values():
            x,y=row[0]
            cut=cv2.resize(bordered[y:y+140,x:x+140],None,fx=2,fy=2)
            for i in range(-60,61,10):
                for j in range(-60,61,10):
                    color=(0,0,255) if i==0 or j==0 else (255,128,16)
                    cv2.drawMarker(cut,(140+2*i,140+2*j),color,cv2.MARKER_CROSS,5)
            cv2.putText(cut,f"{(x,y)} {year}",(0,14),0,.45,(0,230,240))
            cuts.append(cut)
        sheets.append(np.vstack(cuts))
    grid=np.hstack(sheets)
    for row in (0,4):
        fp=folder/slug/f"crossings-{row+1}-{row+4}.png"
        if not cv2.imwrite(str(fp),grid[280*row:280*(row+4)]):
            raise IOError("Cannot save QA sheet")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder",type=Path)
    ap.add_argument("--record",action="store_true")
    args=ap.parse_args()
    folder=args.folder.resolve()
    if folder.is_relative_to(ROOT) or any("drive" in p.lower() or "argon" in p.lower() for p in folder.parts):
        ap.error("Use local storage outside checkout and sync folders")
    for slug in READINGS:
        for year in YEARS:
            review(folder,slug,year,args.record)
        make_contact_sheets(folder,slug)

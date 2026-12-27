"""Convert a verified survey cache to local vector snapshots. No network access."""
import argparse
from collections import Counter
from pathlib import Path
import hashlib
import json
import re

from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely import transform
from survey_expansion import AREAS, FIELDS, GEO, query

LOCAL = Transformer.from_crs(4326,32618,always_xy=True)
LAYERS = {"5zhs-2jue":"building","ipkp-snf6":"historic","inkn-q76z":"street",
          "uiay-nctu":"openstreet","enfh-gkve":"park","6rrm-vxj9":"monument",
          "dwer-xbgx":"rail","i9wp-a4ja":"entrance"}


def key(value, borough, size):
    text = re.sub(r"\.0+$","",str(value))
    if len(text) != size or not text.isdigit() or text[0] != borough or not int(text[1:]):
        return None
    if size == 10 and (not int(text[1:6]) or not int(text[6:])):
        return None
    return text


def unique(rows, column, size, area):
    keys = [key(row.get(column),area["prefix"],size) for row in rows]
    counts = Counter(keys)
    return {k:row for k,row in zip(keys, rows) if k and counts[k]==1}


def attributes(row, kind, area, lots, styles):
    if kind in ("building","historic"):
        bbl = key(row.get("mappluto_bbl"),area["prefix"],10)
        b = key(row.get("bin"),area["prefix"],7)
        lot = lots.get(bbl,{}) if kind=="building" else {}
        lpc = styles.get(b,{}) if kind=="building" else {}
        props = dict(bin=b,bbl=bbl,address=lot.get("address"),style=lpc.get("style_prim"),
                     name=lot.get("address") or ("Former footprint" if kind=="historic" else "Footprint"))
        for src, dst in (("construction_year","built"), ("demolition_year","end")):
            year = int(row.get(src) or 0)
            if 1600 <= year <= 2026:
                props[dst] = year
        ft = float(row.get("height_roof") or 0)
        if ft > 0:
            props["height"] = round(ft*1200/3937,2)
        # PLUTO floors describe a lot. Never assign them to every building on it.
        # Retired rows can reuse both BIN and doitt_id (including zero).
        record = row["doitt_id"]
        if kind == "historic":
            record += "-" + hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()[:16]
        return record, props
    if kind == "park":
        return row["gispropnum"], dict(name=row["signname"])
    if kind == "street":
        return row["physicalid"], dict(name=row.get("full_street_name") or "Street")
    if kind == "monument":
        return row["number"], dict(name=row["name"])
    if kind == "openstreet":
        period = " – ".join(row[k][:10] for k in ("apprstartd","apprenddat"))
        return row["object_id"],dict(name=f"{row['appronstre']} · {period}")
    # Stable within the source snapshot, even when a provider reorders its rows.
    ref = hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()[:16]
    return ref,dict(name=row.get("stop_name","Railroad structure · subtype unresolved"))


def assemble(cache, area):
    data, snapshots = {}, {}
    for code in FIELDS:
        pkt = json.loads((cache / f"{area['slug']}-{code}.json").read_text())
        url,params = query(code,area)
        if (pkt["query"] != params or not pkt["url"].startswith(url+"?")
                or hashlib.sha256(pkt["payload"].encode()).hexdigest()!=pkt["sha256"]):
            raise ValueError(f"Invalid cached response {code}")
        snapshots[code] = {k:pkt[k] for k in ("sha256","url","retrieved_at")}
        data[code] = json.loads(pkt["payload"])
    x0,y0 = LOCAL.transform(*area["center"])
    def relative(x,y):
        east,north = LOCAL.transform(x,y,errcheck=True)
        return east-x0,north-y0
    center = Point(area["center"])
    if area["slug"] == "union_square":
        anchor, = [r for r in data["enfh-gkve"] if r["gispropnum"] == area["anchor"]]
        if shape(anchor["multipolygon"]).centroid.distance(center)>1e-6:
            raise ValueError("Park centroid drift")
    else:
        links = [r for r in data["inkn-q76z"] if shape(r["the_geom"]).distance(center)<1e-7]
        if ({r["full_street_name"] for r in links}!={"33 ST","31 AVE"} or
                {int(r["physicalid"]) for r in links}!=set(area["segments"])):
            raise ValueError("Intersection drift")
    lots = unique(data["64uk-42ks"],"bbl",10,area)
    styles = unique(data["gpmc-yuvp"],"bin",7,area)
    features = []
    for code,kind in LAYERS.items():
        for row in data[code]:
            key_id, props = attributes(row,kind,area,lots,styles)
            geom = shape(row[GEO.get(code,"the_geom")])
            for j,part in enumerate(getattr(geom,"geoms",[geom])):
                local = transform(part,relative,interleaved=False)
                coords = local.__geo_interface__["coordinates"]
                def rounded(c):
                    return [rounded(p) for p in c] if isinstance(c,(list,tuple)) else round(c,4)
                feature = {k:v for k,v in props.items() if v is not None}
                feature.update(id=f"{code}-{key_id}-{j}",source=code,kind=kind,geom=rounded(coords))
                features.append(feature)
    w,s,e,n = area["bounds"]
    xs,ys = zip(*(relative(x,y) for x in (w,e) for y in (s,n)))
    box = [round(v,2) for v in (min(xs),min(ys),max(xs),max(ys))]
    return {**area,"box":box,"snapshots":snapshots,"features":sorted(features,key=lambda f:f["id"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for area in AREAS:
        doc = assemble(args.cache,area)
        features = doc["features"]
        print(area["slug"],Counter(f["kind"] for f in features),len({f["id"] for f in features}),
              Counter(k for f in features if f["kind"]=="building" for k in f))
        (args.out/(area["slug"]+".json")).write_text(json.dumps(doc,separators=(",",":"),ensure_ascii=False)+"\n")

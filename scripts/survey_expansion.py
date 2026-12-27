"""Bounded NYC public surveys. Write to local staging only, never to release trees."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research/expansion"
AREAS = json.loads((DATA / "areas.json").read_text())
STATE = {"i9wp-a4ja", "2ucp-7wg5", "39hk-dx4f"}
FOOTPRINT = "the_geom,doitt_id,bin,mappluto_bbl,construction_year,height_roof"
FIELDS = {
    "5zhs-2jue": FOOTPRINT,
    "ipkp-snf6": FOOTPRINT + ",demolition_year",
    "64uk-42ks": "bbl,address,yearbuilt,numfloors,bldgclass,yearalter1,yearalter2",
    "inkn-q76z": "the_geom,physicalid,full_street_name,rw_type",
    "enfh-gkve": "multipolygon,gispropnum,signname",
    "6rrm-vxj9": "shape,name,number,parkprop,dedicated,location,materials",
    "uiay-nctu": "the_geom,object_id,appronstre,apprfromst,apprtostre,apprstartd,apprenddat,reviewstat",
    "buis-pvji": "lpc_name,lpc_lpnumb,bbl,desdate,url_report",
    "gpmc-yuvp": "bin,bbl,style_prim,mat_prim,des_addres",
    "dwer-xbgx": "the_geom",
    "i9wp-a4ja": "entrance_georeference,stop_name,entrance_type,station_id",
}
GEO = {**dict.fromkeys(("enfh-gkve","xhvt-s4va"),"multipolygon"),"6rrm-vxj9":"shape",
       "i9wp-a4ja":"entrance_georeference","39hk-dx4f":"georeference","2ucp-7wg5":"georeference",
       "hn5i-inap":"location","ncre-qhxs":"location"}
NUMERIC = {"64uk-42ks","uvpi-gqnh","rbx6-tga4","dpm2-m9mq"}
IDS = sorted(set(FIELDS) | set(GEO) | NUMERIC | set(
    "52n9-sdep 5xvt-8cbk i36f-5ih7 anc7-97cy uf93-f8nk skyk-mpzq qexa-qpj6 vs44-rznx "
    "ue2e-9jm2 k5k6-6jex ufzp-rrqu esmy-s8q5 592z-n7dk mzxg-pwib 5bgh-vtsn "
    "anjb-e5db g6zj-tzgn br6q-ssj3 bsin-59hv".split()))


def query(code, area):
    w,s,e,n = area["bounds"]
    if code in NUMERIC:
        where = f"longitude between {w} and {e} AND latitude between {s} and {n}"
    else:
        where = f"intersects({GEO.get(code, 'the_geom')},'POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))')"
    domain = "data.ny.gov" if code in STATE else "data.cityofnewyork.us"
    return f"https://{domain}/resource/{code}.json", {
        "$select":FIELDS.get(code,"count(*) as total"), "$where":where, "$limit":5000}


def sample(code, area, cache):
    path = cache / f"{area['slug']}-{code}.json"
    url, params = query(code, area)
    if path.exists():
        packet = json.loads(path.read_text())
        if packet["query"] == params and packet["sha256"] == hashlib.sha256(packet["payload"].encode()).hexdigest():
            return packet
    for attempt in range(3):
        r = requests.get(url, params=params, timeout=40, headers={"User-Agent":"ChronoNYC4D-research/1"})
        if r.status_code not in {429,500,502,503,504}:
            break
        time.sleep(2**attempt)
    if not r.ok:
        raise ValueError(f"{code} {r.status_code} {r.text[:180]}")
    rows = r.json()
    if not isinstance(rows,list) or len(rows) >= params["$limit"]:
        raise ValueError(f"Cannot certify complete response for {code}")
    packet = {"url":r.url,"query":params,"sha256":hashlib.sha256(r.content).hexdigest(),
              "retrieved_at":datetime.now(timezone.utc).isoformat(),"payload":r.content.decode()}
    path.write_text(json.dumps(packet))
    return packet


def survey(cache):
    cache.mkdir(parents=True, exist_ok=True)
    counts = {}
    def fetch(pair):
        code, area = pair
        packet = sample(code,area,cache)
        rows = json.loads(packet["payload"])
        count = len(rows) if code in FIELDS else int(rows[0]["total"])
        return code,area["slug"],count
    failed = []
    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(fetch,(code,area)) for code in IDS for area in AREAS]
        for task in jobs:
            try:
                code,slug,count = task.result()
                counts.setdefault(code,{})[slug] = count
            except Exception as error:
                failed.append(str(error))
    if failed:
        raise RuntimeError(failed)
    return {"counts":counts, "unit":"provider rows", "method":"intersects",
            "coordinate_filter":sorted(NUMERIC),"limit":5000}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    opts = parser.parse_args()
    result = survey(opts.cache)
    (opts.cache/"coverage.json").write_text(json.dumps(result,indent=2)+"\n")

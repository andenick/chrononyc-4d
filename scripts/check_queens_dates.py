"""Verify Queens construction-date conflicts in a private cache of public query responses."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "research/citywide"
SITES = ("QN1001", "QN1101", "astoria_33_31")


def require(condition, label):
    if not condition:
        raise ValueError(label)


def projection(rows):
    keys = ("doitt_id", "bin", "mappluto_bbl", "construction_year", "height_roof")
    return Counter(tuple(row.get(k) for k in keys) for row in rows)


def audit(cache, roofs=None):
    receipt = json.loads((DATA / "queens-dates.json").read_text())
    frames = {r["code"]: r for r in json.loads((DATA / "frame-sources.json").read_text())["windows"]}
    records = {}
    for key, item in receipt["sources"].items():
        raw = (cache / (key + ".json")).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == item["sha256"], "Review source drift: " + key)
        if item.get("format", "json") == "json":
            records[key] = json.loads(raw)
    totals = Counter()
    for site in SITES:
        rows = records[site]
        if roofs:
            prior = (roofs / (site + ".json")).read_bytes()
            require(hashlib.sha256(prior).hexdigest() == frames[site]["sha256"], site + " hash")
            require(projection(json.loads(prior)) == projection(rows), site + " lineage")
        lots = defaultdict(list)
        for r in rows:
            if 0 < int(r.get("construction_year", 0)) < 1924:
                lots[r["mappluto_bbl"]].append(r)
        stats = Counter(footprints=len(rows), lots=len(lots))
        finance, pluto = {}, {}
        for start in range(0, len(lots), 60):
            for r in records[f"{site}-dof{start}"]:
                require(r["parid"] not in finance and (r["year"], r["period"]) == ("2026", "3"), site)
                finance[r["parid"]] = r
            for r in records[f"{site}-pluto{start}"]:
                lot = r["bbl"].split(".")[0]
                require(lot not in pluto, site)
                pluto[lot] = r
        require(lots.keys() == finance.keys() == pluto.keys(), site + " parcel coverage")
        for lot, units in lots.items():
            f, p = finance[lot], pluto[lot]
            require(f["yrbuilt"] == p["yearbuilt"], lot + " registers")
            kinds = sorted(u["feature_code"] for u in units)
            stats.update(kinds)
            years = {u["construction_year"] for u in units}
            require(len(years) == 1, lot + " multiple candidate years")
            if p["yearbuilt"] not in years:
                print(site, lot, "candidate year", sorted(years), "register", p["yearbuilt"])
                stats["conflicts"] += 1
            if kinds == ["2100", "5110"]:
                require(f["num_bldgs"] == "1", lot + " finance count")
                stats["pairs"] += 1
                stats["pairs_pluto_" + p["numbldgs"]] += 1
        print(site, dict(stats))
        totals.update(stats)
    require(dict(totals) == receipt["totals"], str(totals))
    focus = defaultdict(list)
    for r in records["bldg"]:
        focus[r["mappluto_bbl"]].append(r)
    require(len(focus) == 6, "Missing focus lot")
    addresses = {r["bin"] for r in records["addr"]}
    for lot, units in focus.items():
        require(sorted(r["feature_code"] for r in units) == ["2100", "5110"], lot)
        require(all((r["bin"] in addresses) == (r["feature_code"] == "2100")
                    for r in units), lot + " street building")
    for key in ["bis", "filings"]:
        require({(r["bin__"], r["job__"], r["job_type"]) for r in records[key]} ==
                {("4008915", "400023443", "A2"), ("4008915", "402511117", "A2")}, key)
    for job, building, stories in [("421242989", "4542387", "1"), ("421242998", "4008464", "3")]:
        match = {("00615", "00002", building, "DM", stories, "SIGNED OFF", "11/20/2016")}
        keys = ("block", "lot", "bin__", "job_type", "existingno_of_stories",
                "job_status_descrp", "signoff_date")
        require({tuple(r[k] for k in keys) for r in records["dm"]
                 if r["job__"] == job and r["doc__"] == "01"} == match, job)
        require(any(r["job__"] == job and r["bin__"] == building and r["job_type"] == "DM"
                    and r["issuance_date"] == "10/06/2016" for r in records["x-bis"]), job)
    require(any(r["job__"] == "421943277" and r["bin__"] == "4008464"
                and r["job_type"] == "NB" and r["job_start_date"] == "08/04/2021"
                for r in records["x-bis"]), "New building BIN reuse")
    print("Queens receipts verified. All three 1924 challenges remain open.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--roofs", type=Path, help="Compare original frame source responses")
    args = parser.parse_args()
    audit(args.cache, args.roofs)

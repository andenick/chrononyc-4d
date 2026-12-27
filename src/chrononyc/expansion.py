"""Read-only private field atlas. No cloud credentials, imagery or production tile export."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "research" / "expansion"
TEMPLATE = ROOT / "web" / "expansion" / "index.html"


def read(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))


def check_digest(name, doc):
    lock = read("review_lock")
    raw = json.dumps(doc, sort_keys=True, separators=(",",":"), allow_nan=False).encode()
    if lock["public"] is not False or lock["digests"].get(name) != hashlib.sha256(raw).hexdigest():
        raise ValueError(f"Unreviewed snapshot {name}. Compare the source, rights and QA before pinning.")


KINDS = {"street":"inkn-q76z", "building":"5zhs-2jue", "historic":"ipkp-snf6", "park":"enfh-gkve",
         "entrance":"i9wp-a4ja", "monument":"6rrm-vxj9", "rail":"dwer-xbgx", "openstreet":"uiay-nctu"}
FEATURE_KEYS = {"id","name","kind","source","geom","bin","bbl","address","style","built","end","height"}


def validate(area):
    scopes = read("areas")
    check_digest("areas", scopes)
    spec = next((r for r in scopes if r["slug"] == area["slug"]), None)
    if spec is None or area.get("public") is not False or any(area.get(k)!=v for k,v in spec.items()):
        raise ValueError("Unknown or changed area")
    ids = set()
    for row in area["features"]:
        code = KINDS.get(row.get("kind"))
        if (not code or row["source"] != code or code not in area["snapshots"]
                or row.keys() - FEATURE_KEYS or not row["geom"] or row.get("height",1)<=0
                or row["id"] in ids or not row["id"].startswith(code+"-")):
            raise ValueError("Unexpected feature, source, overloaded field or identity")
        ids.add(row["id"])
        if re.search(r"https?://|\barson\b", row["name"], re.I):
            raise ValueError("Unreviewed narrative or link")
        for k,size in (("bin",7),("bbl",10)):
            if k in row and (not re.fullmatch(spec["prefix"] + r"[0-9]{%d}" % (size-1),row[k])
                             or not int(row[k][1:])):
                raise ValueError(f"Invalid {k}")
    for code, receipt in area["snapshots"].items():
        host = "data.ny.gov" if code=="i9wp-a4ja" else "data.cityofnewyork.us"
        if (not receipt["url"].startswith(f"https://{host}/resource/{code}.json?")
                or not re.fullmatch("[0-9a-f]{64}",receipt["sha256"])):
            raise ValueError("Missing source receipt")
    check_digest(area["slug"],area)


def catalog():
    docs = {key:read(key) for key in ("coverage","sources","archives","aerial")}
    for key,value in docs.items():
        check_digest(key,value)
    counts = docs["coverage"]["counts"]
    records = docs["sources"] + docs["archives"]
    if len({s["id"] for s in records}) != len(records):
        raise ValueError("Source identifiers must be unique")
    for s in records:
        if s.get("export_allowed_public_tiles") is not False or not s["url"].startswith("https://"):
            raise ValueError("Expected private citations with HTTPS links")
        if s["status"] == "measured":
            s["counts"] = counts[s["id"]]
    return records


def build_atlas():
    sources = catalog()
    areas = [read(row["slug"]) for row in read("areas")]
    for area in areas:
        validate(area)
    stamp = max(s["retrieved_at"][:10] for a in areas for s in a["snapshots"].values())
    records = {"asOf":stamp, "areas":areas, "sources":sources}
    # An archive title containing an end tag must remain literal text.
    payload = json.dumps(records, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("__ATLAS_JSON__") != 1:
        raise ValueError("Unexpected atlas template")
    return template.replace("__ATLAS_JSON__", payload.replace("<", r"\u003c"))

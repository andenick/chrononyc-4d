"""Compare the historic station release with the two existing packed files. Offline, read-only."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "viewer/public/data/usw00094728_daily_1869_2026.json.gz"
COPY = ROOT / "data/processed/tier_green_pd_cc" / PACKAGE.name
RAW_SHA = "410206b5c0e612dfd43665aee8211e0cac62b139d9d5badbd050e9d078444be1"
ELEMENTS = ("TMAX", "TMIN", "PRCP", "SNOW", "SNWD")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compact_ranges(keys: list[str]) -> str:
    """Inclusive intervals for the browser. YYYYMMDD preserves order."""
    groups = []
    last = None
    for key in sorted(keys):
        day = dt.date.fromisoformat(key)
        if last and day == last + dt.timedelta(days=1):
            groups[-1] = groups[-1][:8] + "-" + key
        else:
            groups.append(key)
        last = day
    return " ".join(groups)


def audit(source: Path) -> dict:
    from chrononyc.weather_ingestor import NOAA_CSV_GZ_URL, parse_and_synthesize_daily_records

    assert sha(source.read_bytes()) == RAW_SHA, "Get the pinned release. NOAA revises this station file."
    packed = PACKAGE.read_bytes()
    assert COPY.read_bytes() == packed
    plain = gzip.decompress(packed)
    metadata = json.loads(plain)
    assert metadata["source_url"] == NOAA_CSV_GZ_URL
    days = metadata.pop("days")
    assert len(days) == metadata["total_days"]
    start = dt.date.fromisoformat(metadata["coverage_start"])
    end = dt.date.fromisoformat(metadata["coverage_end"])
    assert list(days) == [(start + dt.timedelta(days=i)).isoformat() for i in range((end-start).days+1)]
    samples = metadata.pop("snapshots")
    for sample in samples:
        assert dt.date.fromisoformat(sample["date"]).timetuple().tm_yday == sample["doy"]
        assert days[sample["date"]] == [sample["weather"][k] if k != "snwd_synthesized" else int(
            sample["weather"]["snwd_is_synthesized"]) for k in metadata["schema"]]
    regenerated = parse_and_synthesize_daily_records(source)
    assert len(regenerated) == len(days)
    for record in regenerated:
        record["snwd_synthesized"] = int(record["snwd_is_synthesized"])
        assert [record[k] for k in metadata["schema"]] == days[record["obs_date"]]
    del regenerated
    # Preserve diagnostics the old pipeline discarded. A blank flag is encoded as an empty string.
    source_rows = 0
    raw = defaultdict(dict)
    qflags = []
    with gzip.open(source, "rt", encoding="utf-8") as handle:
        for station, date, field, value, mflag, qflag, sflag, time in csv.reader(handle):
            assert station == metadata["station_id"]
            source_rows += 1
            if field in ELEMENTS:
                assert field not in raw[date] and int(value) > -9990
                raw[date][field] = (int(value), mflag, qflag)
                if qflag or mflag == "P":
                    qflags.append([date, field, int(value), mflag, qflag, sflag, time])
    assert set(raw) == {date.replace("-", "") for date in days}
    counts = {}
    for field in ELEMENTS:
        values = [r[field] for r in raw.values() if field in r]
        counts[field] = dict(present=len(values), missing=len(days)-len(values),
                             measurement=Counter(v[1] for v in values), quality=Counter(v[2] for v in values))
    flags = {key: [] for key in ["temperature", "snowfall", "depth"]}
    def suspect(row, key):
        return key not in row or row[key][1] == "P" or bool(row[key][2])
    for date, row in sorted(raw.items()):
        assert not suspect(row, "PRCP")
        if any(suspect(row, f) for f in ("TMAX", "TMIN")):
            flags["temperature"].append(date)
        if suspect(row, "SNOW"):
            flags["snowfall"].append(date)
        if "SNWD" in row and suspect(row, "SNWD"):
            flags["depth"].append(date)
    assert all(not m or m == "T" for _, m, _ in (r["PRCP"] for r in raw.values()))
    return dict(
        source=dict(url=NOAA_CSV_GZ_URL, sha256=RAW_SHA, rows=source_rows, bytes=source.stat().st_size),
        ingestor_sha256=sha((ROOT / "src/chrononyc/weather_ingestor.py").read_bytes()),
        release=metadata, compressed_sha256=sha(packed), payload_sha256=sha(plain),
        matching_days=len(days), matching_presets=len(samples), counts=counts,
        missing_temperatures=[d for d, row in days.items() if None in row[:2]],
        inverted_temperatures=[d for d, row in days.items() if None not in row[:2] and row[0] < row[1]],
        masked_dates={k: compact_ranges(v) for k, v in flags.items()},
        positive_synthesized_depth=sum(r[4] > 0 and r[5] == 1 for r in days.values()),
        unmarked_missing_depth=sum(not row[5] and "SNWD" not in raw[d.replace("-", "")] for d, row in days.items()),
        positive_precip_and_snow=sum(r[2] > 0 and r[3] > 0 for r in days.values()),
        diagnostic_columns=["YYYYMMDD", "ELEMENT", "RAW_VALUE", "MFLAG", "QFLAG", "SFLAG", "OBS_TIME"],
        nonblank_quality_or_presumed_zero=sorted(qflags),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_gz", type=Path)
    print(json.dumps(audit(parser.parse_args().csv_gz), indent=2))

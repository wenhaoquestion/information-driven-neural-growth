"""Read Seattle's registered Fremont Bridge hourly sensor-volume edition."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
from typing import NamedTuple
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
APP = HERE.parents[3] / "continuation_20261120/application"
_paths = sys.path[:]
try:
    sys.path.insert(0, str(APP))
    from benchmark import location_tags
    from features import feature_bits
finally:
    sys.path[:] = _paths
ZONE = ZoneInfo("America/Los_Angeles")
UTC = timezone.utc
HOUR = timedelta(hours=1)
START, CUT, END = datetime(2017, 1, 1), datetime(2019, 1, 1), datetime(2021, 1, 1)
HEADERS = ["date", "fremont_bridge", "fremont_bridge_nb", "fremont_bridge_sb"]
LOCK = "e7bdf702eaf2c26ea8a7f202d7bd8228bf9b6318d7b62d42e4fc68b4df13a683"
RAW = "8ebc6a71748d1e3881ebe4f2f9860964c8eaae44a1141588d18181c497c8d1e5"


class Hour(NamedTuple):
    stamp: datetime
    count: int
    previous: int | None
    bits: tuple
    tags: tuple
    target: int
    deployed: bool


def _count(token):
    try:
        number = Decimal(token)
        if number.is_finite() and number >= 0 and number == number.to_integral_value():
            return int(number)
    except InvalidOperation:
        pass
    return None


def _instant(wall):
    valid = set()
    for fold in (0, 1):
        utc = wall.replace(tzinfo=ZONE, fold=fold).astimezone(UTC)
        if utc.astimezone(ZONE).replace(tzinfo=None) == wall:
            valid.add(utc)
    if len(valid) == 1:
        return "unique", valid.pop()
    return ("nonexistent" if not valid else "ambiguous"), None


def _contents():
    proof = json.loads((HERE / "source_receipt.json").read_bytes())
    data = (HERE / proof["preserved_file"]).read_bytes()
    if (hashlib.sha256((HERE / "source_lock.json").read_bytes()).hexdigest() != LOCK
            or proof["source_lock_sha256"] != LOCK or hashlib.sha256(data).hexdigest() != proof["gzip_sha256"]):
        raise ValueError("Seattle edition or source registration checksum changed")
    raw = gzip.decompress(data)
    if hashlib.sha256(raw).hexdigest() != RAW or proof["raw_response_sha256"] != RAW:
        raise ValueError("Seattle raw response checksum changed")
    return raw


def _parse(raw):
    source = defaultdict(set)
    counts = Counter()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != HEADERS:
        raise ValueError("expected the registered four Seattle columns")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("malformed Seattle CSV row")
        t = datetime.fromisoformat(row["date"])
        if t.tzinfo is not None or t.minute or t.second or t.microsecond or not START <= t < END:
            raise ValueError(f"unexpected Seattle wall hour {t.isoformat()}")
        values = tuple(row[k] for k in HEADERS[1:])
        counts["exact_duplicate_records"] += values in source[t]
        source[t].add(values)
        counts["source_records"] += 1
    if not 0 < counts["source_records"] < 100000:
        raise ValueError("missing or potentially truncated Seattle CSV")
    return source, counts


def _walk(raw):
    source, counts = _parse(raw)
    phases = {k: Counter() for k in ("warm", "deployment")}
    trace = hashlib.sha256()
    rows = []
    prior = {}
    wall = START
    while wall < END:
        active = wall >= CUT
        c = phases["deployment" if active else "warm"]
        c["wall_hours"] += 1
        clock, instant = _instant(wall)
        entries = source.get(wall, set())
        c["source_distinct_wall_hours"] += bool(entries)
        if clock != "unique":
            c[clock + "_hours"] += 1
            c[clock + "_with_source"] += bool(entries)
        elif not entries:
            c["missing_record"] += 1
        elif len(entries) != 1:
            c["conflicting_unique_hour"] += 1
        else:
            total, west, east = map(_count, next(iter(entries)))
            if total is None:
                c["invalid_total"] += 1
            elif west is not None and east is not None and west+east != total:
                c["total_mismatch"] += 1
            else:
                previous = prior.get(instant-HOUR)
                prior[instant] = total
                # Emit a fixed-offset local time, so subtraction is elapsed time
                # even when two timestamps straddle a seasonal offset change.
                stamp = datetime.fromisoformat(instant.astimezone(ZONE).isoformat())
                workday = wall.weekday() < 5
                bits = feature_bits(stamp, workday, previous)
                tags = location_tags(stamp, workday, previous)
                y = int(total >= 100)
                rows.append(Hour(stamp, total, previous, bits, tags, y, active))
                trace.update((json.dumps([stamp.isoformat(),total,previous,bits,tags,y,int(active)],
                                         separators=(",", ":"))+"\n").encode())
                c["retained"] += 1
                c["positive"] += y
                c["zero_count"] += total == 0
                c["missing_lag"] += previous is None
                c["missing_or_invalid_side_on_retained_hour"] += west is None or east is None
        wall += HOUR
    if not all(c["retained"] for c in phases.values()):
        raise ValueError("empty Seattle phase")
    for c in phases.values():
        reasons = ("retained","ambiguous_hours","nonexistent_hours","missing_record","conflicting_unique_hour",
                   "invalid_total","total_mismatch")
        if sum(c[k] for k in reasons) != c["wall_hours"]:
            raise ValueError("Seattle coverage reconciliation failed")
    return rows, {"source_counts":dict(counts), "phases":{k:dict(v) for k,v in phases.items()},
                  "sample_sha256":trace.hexdigest(),
                  "sample_encoding":"SHA-256 over UTF-8 compact JSON lines [offset_local_iso,total,previous_or_null,bits45,tags8,y,deployed_0_or_1].",
                  "first":rows[0].stamp.isoformat(),"last":rows[-1].stamp.isoformat(),
                  "raw_csv_sha256":RAW,"source_lock_sha256":LOCK}


def iter_stream():
    """Yield (aware fixed-offset local stamp, 45 bits, FTRL tags, y, deployed)."""
    rows, _ = _walk(_contents())
    for h in rows:
        yield h.stamp, h.bits, h.tags, h.target, h.deployed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", action="store_true", help="emit all canonical sample JSON lines")
    args = parser.parse_args()
    rows, report = _walk(_contents())
    if args.emit:
        for h in rows:
            print(json.dumps([h.stamp.isoformat(),h.count,h.previous,h.bits,h.tags,h.target,int(h.deployed)],
                             separators=(",", ":")))
    else:
        print(json.dumps(report,indent=2))

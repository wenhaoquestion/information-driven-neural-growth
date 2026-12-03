"""Reconstruct the registered Seattle 2017–2022 warm and 2023–2024 scored samples."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[2]
OLD = COORD / "round_10/evaluation/source"
spec = importlib.util.spec_from_file_location("round_ten_seattle_reader", OLD / "continuation.py")
r10 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r10)
r9 = r10.r9
CUT, END = datetime(2023,1,1), datetime(2025,1,1)
SOURCE_LOCK = "a74b5547d65370331ae7e4878697630423a115028165fc83a319e658a4047041"
sample_bytes = r10.sample_bytes


def sha(data):
    return hashlib.sha256(data).hexdigest()


def raw_edition():
    receipt = json.loads((HERE/"source_receipt.json").read_bytes())
    if sha((HERE/"source_lock.json").read_bytes()) != SOURCE_LOCK or receipt["source_lock_sha256"] != SOURCE_LOCK:
        raise ValueError("Seattle source lock differs")
    if sha((HERE.parent/"protocol_lock.json").read_bytes()) != receipt["evaluation_protocol_lock_sha256"]:
        raise ValueError("Seattle scoring protocol lock differs")
    data = (HERE/receipt["preserved_file"]).read_bytes()
    if sha(data) != receipt["gzip_sha256"]:
        raise ValueError("preserved Seattle continuation gzip differs")
    raw = gzip.decompress(data)
    if sha(raw) != receipt["raw_response_sha256"]:
        raise ValueError("preserved Seattle continuation CSV differs")
    return raw, receipt


def index(raw):
    records = defaultdict(set)
    parsed = Counter()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != r9.HEADERS:
        raise ValueError("Seattle four-column schema differs")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("malformed Seattle continuation record")
        wall = datetime.fromisoformat(row["date"])
        if wall.tzinfo is not None or wall.minute or wall.second or wall.microsecond or not CUT<=wall<END:
            raise ValueError("unexpected Seattle date or clock schema")
        values = tuple(row[col] for col in r9.HEADERS[1:])
        parsed["exact_duplicate_records"] += values in records[wall]
        parsed["source_records"] += 1
        records[wall].add(values)
    if not 0<parsed["source_records"]<100000:
        raise ValueError("missing or potentially truncated Seattle continuation")
    return records, parsed


def scored_hours(records, previous):
    wall = CUT
    counts = Counter()
    rows = []
    while wall<END:
        clock, utc = r9._instant(wall)
        entries = records.get(wall,set())
        counts["wall_hours"] += 1
        counts["source_distinct_wall_hours"] += bool(entries)
        if clock!="unique":
            counts[clock+"_hours"] += 1
            counts[clock+"_with_source"] += bool(entries)
        elif not entries:
            counts["missing_record"] += 1
        elif len(entries)!=1:
            counts["conflicting_unique_hour"] += 1
        else:
            total, west, east = map(r9._count,next(iter(entries)))
            if total is None:
                counts["invalid_total"] += 1
            elif west is not None and east is not None and west+east!=total:
                counts["total_mismatch"] += 1
            else:
                lag = previous.count if utc-previous.stamp==r9.HOUR else None
                stamp = datetime.fromisoformat(utc.astimezone(r9.ZONE).isoformat())
                working = wall.weekday()<5
                h = r9.Hour(stamp,total,lag,r9.feature_bits(stamp,working,lag),
                            r9.location_tags(stamp,working,lag),int(total>=100),True)
                rows.append(h)
                previous = h
                counts["retained"] += 1
                counts["positive"] += h.target
                counts["zero_count"] += total==0
                counts["missing_lag"] += lag is None
                counts["missing_or_invalid_side_on_retained_hour"] += west is None or east is None
        wall += r9.HOUR
    reasons=("retained","ambiguous_hours","nonexistent_hours","missing_record",
             "conflicting_unique_hour","invalid_total","total_mismatch")
    if not rows or sum(counts[k] for k in reasons)!=counts["wall_hours"]:
        raise ValueError("Seattle continuation coverage failed")
    return rows,counts


def reconstruct():
    old, old_report = r10.reconstruct()
    if old_report != json.loads((OLD/"coverage.json").read_bytes()):
        raise ValueError("previous two Seattle input editions differ")
    warm = [h._replace(deployed=False) for h in old]
    raw, receipt = raw_edition()
    records, parse_counts = index(raw)
    future, deployment = scored_hours(records,warm[-1])
    combined = warm+future
    if any(a.stamp>=b.stamp for a,b in zip(combined,combined[1:])):
        raise ValueError("unordered Seattle combination")
    sample = hashlib.sha256()
    phase = [hashlib.sha256(),hashlib.sha256()]
    for h in combined:
        blob = sample_bytes(h)
        sample.update(blob)
        phase[int(h.deployed)].update(blob)
    warm_counts = Counter()
    for summary in old_report["phases"].values():
        warm_counts.update(summary)
    source_counts = old_report["source_records"]
    raw_hashes = old_report["source_raw_sha256"]
    coverage = {
        "source_lock_sha256":SOURCE_LOCK, "evaluation_protocol_lock_sha256":receipt["evaluation_protocol_lock_sha256"],
        "source_raw_sha256":{"2017_2020":raw_hashes["warm"],"2021_2022":raw_hashes["deployment"],
                             "2023_2024":receipt["raw_response_sha256"]},
        "source_records":{"2017_2020":source_counts["warm"],"2021_2022":source_counts["deployment"],
                          "2023_2024":dict(parse_counts)},
        "phases":{"warm":dict(warm_counts),"deployment":dict(deployment)},
        "sample_sha256":sample.hexdigest(), "warm_sample_sha256":phase[0].hexdigest(),
        "deployment_sample_sha256":phase[1].hexdigest(), "encoding":old_report["encoding"],
        "2017_2020_with_original_2019_cut":old_report["warm_hash_with_original_2019_deployment_flags"],
        "2017_2022_with_original_2021_cut":old_report["sample_sha256"],
        "last_2020":old_report["last_warm"], "first_2021":dict(old_report["first_deployment"],deployed=False),
        "last_warm":r10._boundary(warm[-1]), "first_deployment":r10._boundary(future[0]),
        "last_deployment":r10._boundary(future[-1])}
    return combined,coverage


def iter_stream():
    """Yield (aware Seattle timestamp, 45 bits, 8 FTRL tags, binary target, deployed)."""
    rows, _ = reconstruct()
    for h in rows:
        yield h.stamp,h.bits,h.tags,h.target,h.deployed


if __name__=="__main__":
    import argparse
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit",action="store_true",help="emit the canonical chronological sample JSON lines")
    args = parser.parse_args()
    rows, report = reconstruct()
    if args.emit:
        for h in rows:
            sys.stdout.buffer.write(sample_bytes(h))
    else:
        print(json.dumps(report,indent=2))

"""Read the locked Seattle 2017–2020 warm edition and 2021–2022 scored continuation."""
import argparse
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
OLD = HERE.parents[2] / "round_09/evaluation/new_source"
spec = importlib.util.spec_from_file_location("r9_fremont_source", OLD / "source.py")
r9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r9)
CUT, END = datetime(2021, 1, 1), datetime(2023, 1, 1)
SOURCE_LOCK = "242ed4f56343656df70a554374ea2c9d44ee18ee34f798858647892e292090bf"
SCORING_LOCK = "33847cf1e94b6b49e9b304c209d28d38e02eb6216c174fee3928dc5cd5b14e47"
RAW = "7862f523545d6a8b86c0765ab6e01e457f0569777f80d10f4aa2b94aed11e58d"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _load_new():
    receipt = json.loads((HERE / "source_receipt.json").read_bytes())
    for path, key, expected in ((HERE / "source_lock.json", "source_lock_sha256", SOURCE_LOCK),
                                (HERE.parent / "protocol_lock.json", "evaluation_protocol_lock_sha256", SCORING_LOCK)):
        if sha(path.read_bytes()) != expected or receipt[key] != expected:
            raise ValueError(f"Seattle registration hash differs for {path.name}")
    compressed = (HERE / receipt["preserved_file"]).read_bytes()
    if sha(compressed) != receipt["gzip_sha256"]:
        raise ValueError("Seattle continuation compressed hash differs")
    raw = gzip.decompress(compressed)
    if sha(raw) != RAW or receipt["raw_response_sha256"] != RAW:
        raise ValueError("Seattle continuation raw hash differs")
    return raw


def _index(raw):
    source = defaultdict(set)
    totals = Counter()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != r9.HEADERS:
        raise ValueError("unexpected Seattle continuation CSV header")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("malformed Seattle continuation record")
        t = datetime.fromisoformat(row["date"])
        if t.tzinfo is not None or t.minute or t.second or t.microsecond or not CUT <= t < END:
            raise ValueError(f"unexpected Seattle continuation date {t}")
        values = tuple(row[f] for f in r9.HEADERS[1:])
        totals["exact_duplicate_records"] += values in source[t]
        source[t].add(values)
        totals["source_records"] += 1
    if not 0 < totals["source_records"] < 100000:
        raise ValueError("Seattle continuation missing or truncated")
    return source, dict(totals)


def _new_samples(raw, previous):
    source, input_counts = _index(raw)
    c = Counter()
    rows = []
    wall = CUT
    while wall < END:
        c["wall_hours"] += 1
        clock, utc = r9._instant(wall)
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
            total, west, east = map(r9._count, next(iter(entries)))
            if total is None:
                c["invalid_total"] += 1
            elif west is not None and east is not None and west+east != total:
                c["total_mismatch"] += 1
            else:
                lag = previous.count if utc-previous.stamp == r9.HOUR else None
                stamp = datetime.fromisoformat(utc.astimezone(r9.ZONE).isoformat())
                working = stamp.weekday() < 5
                sample = r9.Hour(stamp, total, lag, r9.feature_bits(stamp, working, lag),
                                 r9.location_tags(stamp, working, lag), int(total >= 100), True)
                rows.append(sample)
                previous = sample
                c["retained"] += 1
                c["positive"] += sample.target
                c["zero_count"] += total == 0
                c["missing_lag"] += lag is None
                c["missing_or_invalid_side_on_retained_hour"] += west is None or east is None
        wall += r9.HOUR
    reasons = ("retained", "ambiguous_hours", "nonexistent_hours", "missing_record", "conflicting_unique_hour",
               "invalid_total", "total_mismatch")
    if not rows or sum(c[k] for k in reasons) != c["wall_hours"]:
        raise ValueError("Seattle continuation coverage failed to reconcile")
    return rows, dict(c), input_counts


def sample_bytes(h):
    return (json.dumps([h.stamp.isoformat(), h.count, h.previous, h.bits, h.tags, h.target, int(h.deployed)],
                       separators=(",", ":"))+"\n").encode()


def _boundary(h):
    return {"timestamp":h.stamp.isoformat(), "total":h.count, "previous":h.previous,
            "target":h.target, "deployed":h.deployed}


def reconstruct():
    old, prior = r9._walk(r9._contents())
    expected = json.loads((OLD / "coverage.json").read_bytes())
    if prior != expected:
        raise ValueError("historical warm rows differ from preserved round-nine receipt")
    warm = [h._replace(deployed=False) for h in old]
    scored, deployment, counts = _new_samples(_load_new(), warm[-1])
    old_phases = prior["phases"]
    warm_counts = {k:sum(phase.get(k, 0) for phase in old_phases.values())
                   for k in sorted(set().union(*(phase.keys() for phase in old_phases.values())))}
    rows = warm+scored
    if any(a.stamp >= b.stamp for a,b in zip(rows, rows[1:])):
        raise ValueError("combined Seattle timestamps are not strictly increasing")
    whole = hashlib.sha256()
    parts = [hashlib.sha256(), hashlib.sha256()]
    for h in rows:
        payload = sample_bytes(h)
        whole.update(payload)
        parts[int(h.deployed)].update(payload)
    return rows, {
        "source_lock_sha256":SOURCE_LOCK, "evaluation_protocol_lock_sha256":SCORING_LOCK,
        "source_raw_sha256":{"warm":r9.RAW, "deployment":RAW},
        "source_records":{"warm":prior["source_counts"], "deployment":counts},
        "phases":{"warm":warm_counts, "deployment":deployment},
        "sample_sha256":whole.hexdigest(), "warm_sample_sha256":parts[0].hexdigest(),
        "deployment_sample_sha256":parts[1].hexdigest(),
        "warm_hash_with_original_2019_deployment_flags":prior["sample_sha256"],
        "encoding":"SHA-256 of UTF-8 compact JSON lines [offset_local_iso,total,previous_or_null,bits45,tags8,y,deployed_0_or_1].",
        "first_warm":_boundary(warm[0]), "last_warm":_boundary(warm[-1]),
        "first_deployment":_boundary(scored[0]), "last_deployment":_boundary(scored[-1]),
    }


def iter_stream():
    """Yield (fixed-offset Seattle timestamp, 45 bits, 8 tags, binary target, deployed)."""
    rows, _ = reconstruct()
    for h in rows:
        yield h.stamp, h.bits, h.tags, h.target, h.deployed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--emit", action="store_true", help="emit canonical compact JSON samples")
    args = ap.parse_args()
    rows, coverage = reconstruct()
    if args.emit:
        import sys
        for h in rows:
            sys.stdout.buffer.write(sample_bytes(h))
    else:
        print(json.dumps(coverage, indent=2))

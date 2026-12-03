"""Build the registered Spokane Street Bridge issue grid, nullable targets and channel diagnostics."""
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
PROJECT = HERE.parents[4]
COORD = HERE.parents[2]
OLD = COORD / "round_12/evaluation/source/issue_grid.py"
spec = importlib.util.spec_from_file_location("seattle_calendar_2017", OLD)
calendar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calendar)
START, CUT, END = 2017, 2023, 2025
LOCK = "ed5c0e292a54237546e92e0c2c052fdea1512a8a225d880960191638d340fb07"
AMENDMENT = "7687b478964b6584a570e86722a11ae8502a6aa032fecdd9e6151cab33542abb"
SUPPLEMENT = "6b5003256f53475588ae26c5ee3c0d6681f005917128975b120658b837a96c6f"
ROLES = ("date", "total", "side1", "side2")
CONDITIONS = ("total_zero", "side1_zero", "side2_zero", "side1_unavailable", "side2_unavailable",
              "side1_zero_other_positive", "side2_zero_other_positive")
METRICS = ("wall_hours", "ambiguous", "nonexistent", "intended", "settled", "positive", "unsettled",
           "absent", "conflict", "invalid_total", "side_mismatch", "unsupported_resolution", *CONDITIONS)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def iter_calendar(start_year=START, end_year=END):
    """Yield (aware Seattle timestamp, tuple of 37 binary calendar predicates); no observations."""
    yield from calendar.iter_calendar(start_year, end_year)


def _raw():
    if sha((HERE/"source_lock.json").read_bytes()) != LOCK:
        raise ValueError("registered source lock differs")
    for name, wanted in json.loads((HERE/"source_lock.json").read_bytes())["sha256"].items():
        if sha((PROJECT/name).read_bytes()) != wanted:
            raise ValueError(f"registered source dependency differs: {name}")
    for path, expected in ((HERE/"amendment_lock.json", AMENDMENT),(HERE.parent/"supplemental_lock.json", SUPPLEMENT)):
        proof = path.read_bytes()
        if sha(proof) != expected or any(sha((PROJECT/name).read_bytes()) != value for name,value in json.loads(proof)["sha256"].items()):
            raise ValueError("supplemental registration differs")
    rc = json.loads((HERE/"source_receipt.json").read_bytes())
    if rc["status"] != "unavailable_under_original_source_registration":
        raise ValueError("original source status changed")
    if rc["source_lock_sha256"] != LOCK or sha((HERE.parent/"protocol_lock.json").read_bytes()) != rc["evaluation_protocol_lock_sha256"]:
        raise ValueError("capture and registration differ")
    mapping = (HERE/"field_mapping.json").read_bytes()
    if sha(mapping) != rc["field_mapping_sha256"]:
        raise ValueError("registered field mapping differs")
    mapping = json.loads(mapping)
    if sha((HERE/"catalog.json").read_bytes()) != mapping["catalog_sha256"]:
        raise ValueError("source catalog differs")
    columns = [mapping["fields"][k]["api_name"] for k in ROLES]
    packed = (HERE/rc["preserved_file"]).read_bytes()
    if sha(packed) != rc["gzip_sha256"]:
        raise ValueError("City gzip differs")
    raw = gzip.decompress(packed)
    if sha(raw) != rc["raw_response_sha256"] or len(raw) != rc["raw_response_bytes"]:
        raise ValueError("City raw response differs")
    return raw, columns, rc


def index_edition(raw, columns):
    index = defaultdict(set)
    unsupported = set()
    n = duplicates = 0
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != columns:
        raise ValueError("four registered City CSV fields absent or reordered")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("incomplete City CSV")
        stamp = datetime.fromisoformat(row[columns[0]])
        if stamp.tzinfo is not None or not START <= stamp.year < END:
            raise ValueError("unexpected City wall timestamp")
        if stamp.minute or stamp.second or stamp.microsecond:
            unsupported.add(stamp.replace(minute=0, second=0, microsecond=0))
        values = tuple(row[k] for k in columns[1:])
        duplicates += values in index[stamp]
        index[stamp].add(values)
        n += 1
    if not 0 < n < 100000:
        raise ValueError("empty or potentially capped City response")
    return index, unsupported, {"raw_rows": n, "distinct_original_timestamps": len(index),
                                "distinct_wall_hours":len({t.replace(minute=0, second=0, microsecond=0) for t in index}),
                                "exact_duplicate_records": duplicates,"unsupported_wall_hours":len(unsupported)}


def _settlement(records):
    if not records:
        return None, "absent"
    if len(records) > 1:
        return None, "conflict"
    total, side1, side2 = map(calendar._count, next(iter(records)))
    if total is None:
        return None, "invalid_total"
    if side1 is not None and side2 is not None and total != side1+side2:
        return None, "side_mismatch"
    return (total, side1, side2), None


class Runs:
    def __init__(self):
        self.open = {}
        self.completed = []
        self.previous = None
        self.previous_phase = None

    def add(self, stamp, phase, flags):
        if self.previous_phase != phase or (self.previous is not None and stamp-self.previous != calendar.HOUR):
            self.completed.extend(self.open.values())
            self.open.clear()
        for key in CONDITIONS:
            if not flags.get(key, False):
                if key in self.open:
                    self.completed.append(self.open.pop(key))
            elif key in self.open:
                self.open[key]["hours"] += 1
                self.open[key]["end"] = stamp.isoformat()
            else:
                self.open[key] = dict(phase=phase, condition=key, start=stamp.isoformat(), end=stamp.isoformat(), hours=1)
        self.previous = stamp
        self.previous_phase = phase

    def finish(self):
        self.completed.extend(self.open.values())
        self.open.clear()
        return sorted(self.completed, key=lambda r: (r["start"], r["condition"]))


def reconstruct():
    raw, columns, receipt = _raw()
    index, unsupported, transport = index_edition(raw, columns)
    public = []
    gaps = []
    monthly = defaultdict(lambda: Counter(dict.fromkeys(METRICS, 0)))
    hashes = {k: hashlib.sha256() for k in ("warm", "deployment", "all")}
    runs = Runs()
    for wall, stamp, clock_error in calendar._wall_grid(START, END):
        phase = "warm" if wall.year < CUT else "deployment"
        counts = monthly[f"{wall.year}-{wall.month:02}"]
        counts["wall_hours"] += 1
        if clock_error:
            counts[clock_error] += 1
            continue
        counts["intended"] += 1
        values, error = (None, "unsupported_resolution") if wall in unsupported else _settlement(index.get(wall))
        flags = {}
        y = None
        if error:
            counts["unsettled"] += 1
            counts[error] += 1
            gaps.append({"target": stamp.isoformat(), "reason": error})
        else:
            total, side1, side2 = values
            y = int(total >= 50)
            counts["positive"] += y
            counts["settled"] += 1
            flags = dict(total_zero=total==0, side1_zero=side1==0, side2_zero=side2==0,
                         side1_unavailable=side1 is None, side2_unavailable=side2 is None,
                         side1_zero_other_positive=side1==0 and side2 is not None and side2>0,
                         side2_zero_other_positive=side2==0 and side1 is not None and side1>0)
            counts.update(flags)
        runs.add(stamp, phase, flags)
        bits = calendar._bits(stamp)
        public.append((stamp, bits, y))
        frame = (json.dumps([stamp.isoformat(), bits, y], separators=(",", ":"))+"\n").encode()
        hashes[phase].update(frame)
        hashes["all"].update(frame)
    years, phases = defaultdict(Counter), defaultdict(Counter)
    for m, counts in monthly.items():
        assert counts["wall_hours"] == counts["intended"]+counts["ambiguous"]+counts["nonexistent"]
        assert counts["intended"] == counts["settled"]+counts["unsettled"]
        years[m[:4]].update(counts)
        phases["warm" if int(m[:4]) < CUT else "deployment"].update(counts)
    assert phases["warm"]["intended"] == 52572 and phases["deployment"]["intended"] == 17540
    finished = runs.finish()
    run_stats = {}
    for phase in phases:
        run_stats[phase] = {}
        for condition in CONDITIONS:
            matches = [r for r in finished if r["phase"] == phase and r["condition"] == condition]
            assert sum(r["hours"] for r in matches) == phases[phase][condition]
            longest = max(matches, key=lambda r: r["hours"]) if matches else None
            run_stats[phase][condition] = dict(runs=len(matches), hours=phases[phase][condition], longest=longest)
    coverage = dict(analysis="Spokane 2017–2024, mixed-resolution hours withheld",
                    original_source_status="unavailable", source_amendment_sha256=AMENDMENT,
                    joint_supplemental_lock_sha256=SUPPLEMENT, source_lock_sha256=LOCK, raw_sha256=receipt["raw_response_sha256"], fields=dict(zip(ROLES, columns)),
                    transport=transport, all=dict(sum(phases.values(),Counter())), months=monthly, years=years, phases=phases,
                    unsettled_hours=gaps, runs=run_stats, sample_sha256=hashes["all"].hexdigest(),
                    phase_sample_sha256={k:hashes[k].hexdigest() for k in phases},
                    encoding="SHA256 over UTF-8 compact JSON [offset_local_iso,bits37,y_or_null] + LF per intended hour.")
    return public, coverage, finished


def iter_stream():
    """Yield every intended (aware Seattle timestamp, bits37, binary or missing settlement)."""
    rows, _, _ = reconstruct()
    yield from rows


def run_bytes(rows):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=["phase", "condition", "start", "end", "hours"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, filename="", mode="wb", mtime=0) as f:
        f.write(buf.getvalue().encode())
    return out.getvalue()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-runs", type=Path)
    args = parser.parse_args()
    _, coverage, runs = reconstruct()
    if args.write_runs:
        data = run_bytes(runs)
        if args.write_runs.exists() and args.write_runs.read_bytes() != data:
            raise ValueError("existing zero-run report differs")
        if not args.write_runs.exists():
            args.write_runs.write_bytes(data)
    print(json.dumps(coverage, indent=2))

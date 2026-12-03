"""Calendar-only issuance and nullable archive settlement for Seattle, 2017–2025."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[2]
PROJECT = HERE.parents[4]
ZONE = ZoneInfo("America/Los_Angeles")
HOUR = timedelta(hours=1)
SOURCE_LOCK = "81fd62a39523c5edc88a86a17add76f58136928f37438e61f26b08aed63ab2c5"
HEADERS = ("date", "fremont_bridge", "fremont_bridge_nb", "fremont_bridge_sb")
EDITIONS = ((2017, 2021, COORD / "round_09/evaluation/new_source"),
            (2021, 2023, COORD / "round_10/evaluation/source"),
            (2023, 2025, COORD / "round_11/evaluation/source"),
            (2025, 2026, HERE))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _clock(wall):
    instants = set()
    for fold in (0, 1):
        utc = wall.replace(tzinfo=ZONE, fold=fold).astimezone(timezone.utc)
        if utc.astimezone(ZONE).replace(tzinfo=None) == wall:
            instants.add(utc)
    if len(instants) == 1:
        iso = instants.pop().astimezone(ZONE).isoformat()
        return datetime.fromisoformat(iso), None
    return None, "ambiguous" if instants else "nonexistent"


def _wall_grid(start_year, end_year):
    wall = datetime(start_year, 1, 1)
    end = datetime(end_year, 1, 1)
    while wall < end:
        stamp, problem = _clock(wall)
        yield wall, stamp, problem
        wall += HOUR


def _bits(stamp):
    hour = tuple(int(stamp.hour >= cut) for cut in range(1, 24))
    month = tuple(int(stamp.month >= cut) for cut in range(2, 13))
    weekday = stamp.weekday()
    group = (int(weekday < 5), int(weekday == 5), int(weekday == 6))
    return hour + month + group


def iter_calendar(start_year=2017, end_year=2026):
    """Yield (aware Seattle timestamp, 37 calendar bits), end year exclusive. No I/O."""
    for _, stamp, problem in _wall_grid(start_year, end_year):
        if problem is None:
            yield stamp, _bits(stamp)


def _read_edition(directory):
    receipt = json.loads((directory / "source_receipt.json").read_bytes())
    if sha((directory / "source_lock.json").read_bytes()) != receipt["source_lock_sha256"]:
        raise ValueError(f"source registration differs in {directory}")
    packed = (directory / receipt["preserved_file"]).read_bytes()
    if sha(packed) != receipt["gzip_sha256"]:
        raise ValueError(f"archive hash differs in {directory}")
    raw = gzip.decompress(packed)
    if len(raw) != receipt["raw_response_bytes"] or sha(raw) != receipt["raw_response_sha256"]:
        raise ValueError(f"City response differs in {directory}")
    if directory == HERE and sha((HERE.parent / "protocol_lock.json").read_bytes()) != receipt["evaluation_protocol_lock_sha256"]:
        raise ValueError("evaluation protocol hash differs")
    return raw, receipt


def index_edition(raw, start_year, end_year):
    source = defaultdict(set)
    records = Counter()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if tuple(reader.fieldnames or ()) != HEADERS:
        raise ValueError("unexpected City CSV header")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("wrong number of City fields")
        wall = datetime.fromisoformat(row["date"])
        if wall.tzinfo is not None or any((wall.minute, wall.second, wall.microsecond)) or not start_year <= wall.year < end_year:
            raise ValueError("invalid City local timestamp")
        values = tuple(row[key] for key in HEADERS[1:])
        records["exact_duplicate_records"] += values in source[wall]
        records["raw_rows"] += 1
        source[wall].add(values)
    if not 0 < records["raw_rows"] < 100_000:
        raise ValueError("empty or potentially truncated City response")
    records["distinct_wall_hours"] = len(source)
    return source, dict(records)


def _count(token):
    try:
        value = Decimal(token)
        if value.is_finite() and value >= 0 and value == value.to_integral_value():
            return int(value)
    except InvalidOperation:
        pass
    return None


def _settlement(records):
    if not records:
        return None, "absent", False
    if len(records) != 1:
        return None, "conflict", False
    total, side1, side2 = map(_count, next(iter(records)))
    if total is None:
        return None, "invalid_total", False
    both_sides = side1 is not None and side2 is not None
    if both_sides and side1 + side2 != total:
        return None, "side_mismatch", False
    return total, None, not both_sides


def reconstruct():
    """Return all issued (stamp, bits, nullable y) rows and their custody and coverage."""
    lock_file = HERE / "source_lock.json"
    if sha(lock_file.read_bytes()) != SOURCE_LOCK:
        raise ValueError("source lock hash differs")
    for name, digest in json.loads(lock_file.read_bytes())["sha256"].items():
        if sha((PROJECT / name).read_bytes()) != digest:
            raise ValueError(f"registered input differs: {name}")
    rows = []
    monthly = defaultdict(Counter)
    raw_hashes = {}
    transport = {}
    sample = hashlib.sha256()
    phase_sample = {"warm": hashlib.sha256(), "deployment": hashlib.sha256()}
    missing = []
    prior_stamp = None
    for start, end, directory in EDITIONS:
        raw, receipt = _read_edition(directory)
        source, stats = index_edition(raw, start, end)
        period = f"{start}–{end-1}" if end-start > 1 else str(start)
        raw_hashes[period] = receipt["raw_response_sha256"]
        transport[period] = stats
        for wall, stamp, clock_problem in _wall_grid(start, end):
            key = f"{wall.year}-{wall.month:02}"
            counts = monthly[key]
            counts["wall_hours"] += 1
            if clock_problem:
                counts[clock_problem] += 1
                continue
            if prior_stamp is not None and stamp <= prior_stamp:
                raise ValueError("Seattle hours are out of physical order")
            prior_stamp = stamp
            counts["intended"] += 1
            total, issue, side_missing = _settlement(source.get(wall))
            y = None
            if issue:
                counts["unsettled"] += 1
                counts[issue] += 1
                missing.append({"target": stamp.isoformat(), "reason": issue})
            else:
                y = int(total >= 100)
                counts["settled"] += 1
                counts["positive"] += y
                counts["explicit_zero"] += total == 0
                counts["settled_with_unavailable_side"] += side_missing
            bits = _bits(stamp)
            rows.append((stamp, bits, y))
            frame = (json.dumps([stamp.isoformat(), bits, y], separators=(",", ":")) + "\n").encode()
            sample.update(frame)
            phase_sample["warm" if start < 2025 else "deployment"].update(frame)
    phases = defaultdict(Counter)
    years = defaultdict(Counter)
    for key, counts in monthly.items():
        if counts["intended"] != counts["settled"] + counts["unsettled"]:
            raise ValueError("issue and settlement totals differ")
        years[key[:4]].update(counts)
        phases["warm" if int(key[:4]) < 2025 else "deployment"].update(counts)
    if phases["deployment"]["intended"] != 8758 or not phases["deployment"]["settled"]:
        raise ValueError("2025 source unavailable or issue grid changed")
    return rows, {"source_lock_sha256": SOURCE_LOCK, "source_raw_sha256": raw_hashes,
                  "transport": transport, "all": sum(phases.values(), Counter()), "phases": phases,
                  "years": years, "months": monthly, "unsettled_hours": missing,
                  "sample_sha256": sample.hexdigest(),
                  "phase_sample_sha256": {k: v.hexdigest() for k, v in phase_sample.items()},
                  "encoding": "SHA256 over UTF-8 compact JSON [offset_local_iso,bits37,y_or_null] + LF per intended hour."}


def iter_stream():
    """Yield (aware Seattle timestamp, 37 calendar bits, 0/1/None settlement)."""
    rows, _ = reconstruct()
    yield from rows


if __name__ == "__main__":
    _, coverage = reconstruct()
    print(json.dumps(coverage, indent=2))

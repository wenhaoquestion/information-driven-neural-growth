"""Independently rebuild Seattle's issued rows and reconcile the earlier published histories."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[2]
ZONE = ZoneInfo("America/Los_Angeles")
UTC = timezone.utc
HOUR = timedelta(hours=1)
PRIOR = COORD / "round_11/evaluation"
EDITIONS = ((2017, 2020, COORD / "round_09/evaluation/new_source"), (2021, 2022, COORD / "round_10/evaluation/source"),
            (2023, 2024, PRIOR / "source"), (2025, 2025, HERE))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_count(value):
    try:
        dec = Decimal(value)
        if dec.is_finite() and dec == int(dec) and dec >= 0:
            return int(dec)
    except (ValueError, InvalidOperation, OverflowError):
        pass
    return None


def independent_sources():
    totals = {}
    missing = {}
    valid_with_bad_side = set()
    raw_hashes = {}
    transport = {}
    for begin, end, directory in EDITIONS:
        rc = json.loads((directory / "source_receipt.json").read_bytes())
        with gzip.open(directory / rc["preserved_file"], "rb") as handle:
            raw = handle.read()
        key = f"{begin}–{end}" if begin != end else str(begin)
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == rc["raw_response_sha256"]
        raw_hashes[key] = digest
        raw_rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
        assert raw_rows.pop(0) == ["date", "fremont_bridge", "fremont_bridge_nb", "fremont_bridge_sb"]
        entries = defaultdict(list)
        for date, total, north, south in raw_rows:
            wall = datetime.fromisoformat(date)
            assert wall.tzinfo is None and not (wall.minute or wall.second or wall.microsecond) and begin <= wall.year <= end
            entries[wall].append((total, north, south))
        duplicates = sum(len(values) - len(set(values)) for values in entries.values())
        transport[key] = dict(raw_rows=len(raw_rows), distinct_wall_hours=len(entries), exact_duplicate_records=duplicates)
        for wall, records in entries.items():
            unique = set(records)
            if len(unique) != 1:
                missing[wall] = "conflict"
                continue
            value, north, south = map(parse_count, unique.pop())
            if value is None:
                missing[wall] = "invalid_total"
            elif north is not None and south is not None and value != north + south:
                missing[wall] = "side_mismatch"
            else:
                totals[wall] = value
                if north is None or south is None:
                    valid_with_bad_side.add(wall)
    return totals, missing, valid_with_bad_side, raw_hashes, transport


def verify():
    official = load(HERE / "issue_grid.py", "official_seattle_monthly")
    public, coverage = official.reconstruct()
    assert coverage == json.loads((HERE / "coverage.json").read_bytes())
    public = iter(public)
    calendar = iter(official.iter_calendar())
    old = load(PRIOR / "source/continuation.py", "old_seattle_telemetry")
    historical = iter(old.iter_stream())
    old_panel_path = PRIOR / "monthly/calendar_panels.csv.gz"
    old_panels = iter(csv.DictReader(io.StringIO(gzip.decompress(old_panel_path.read_bytes()).decode())))
    totals, missing, bad_sides, raw_hashes, transport = independent_sources()
    assert raw_hashes == coverage["source_raw_sha256"] and transport == coverage["transport"]
    physical = defaultdict(list)
    t = datetime(2017, 1, 1, 8, tzinfo=UTC)
    end = datetime(2026, 1, 1, 8, tzinfo=UTC)
    while t < end:
        local = t.astimezone(ZONE)
        physical[local.replace(tzinfo=None)].append(local)
        t += HOUR
    count = defaultdict(Counter)
    phase_hash = {k: hashlib.sha256() for k in ("warm", "deployment", "all")}
    old_valid = old_issued = 0
    first_last = {}
    gaps = []
    wall = datetime(2017, 1, 1)
    while wall < datetime(2026, 1, 1):
        month = wall.strftime("%Y-%m")
        c = count[month]
        c["wall_hours"] += 1
        candidates = physical[wall]
        if len(candidates) != 1:
            c["ambiguous" if candidates else "nonexistent"] += 1
            wall += HOUR
            continue
        stamp = candidates[0]
        iso = stamp.isoformat()
        c["intended"] += 1
        value = totals.get(wall)
        y = None if value is None else int(value >= 100)
        if value is None:
            why = missing.get(wall, "absent")
            gaps.append({"target": iso, "reason": why})
            c["unsettled"] += 1
            c[why] += 1
        else:
            c.update(settled=1, positive=y, explicit_zero=int(value == 0),
                     settled_with_unavailable_side=int(wall in bad_sides))
        # Unary thermometer codes and the one-hot day group independently reproduce the published ordering.
        bits = (1,) * wall.hour + (0,) * (23-wall.hour) + (1,) * (wall.month-1) + (0,) * (12-wall.month)
        cls = min(max(wall.weekday()-4, 0), 2)
        bits += tuple(int(cls == group) for group in range(3))
        actual_t, actual_bits, actual_y = next(public)
        cal_t, cal_bits = next(calendar)
        assert iso == actual_t.isoformat() == cal_t.isoformat() and bits == actual_bits == cal_bits and y == actual_y
        if wall.year < 2025 and y is not None:
            past_t, past_bits, _, past_y, _ = next(historical)
            assert iso == past_t.isoformat() and bits == past_bits[:37] and y == past_y
            old_valid += 1
        if 2023 <= wall.year <= 2024:
            row = next(old_panels)
            assert row["target_local"] == iso and row["settled_y"] == ("" if y is None else str(y))
            old_issued += 1
        phase = "warm" if wall.year < 2025 else "deployment"
        record = (json.dumps([iso, bits, y], separators=(",", ":")) + "\n").encode()
        phase_hash[phase].update(record)
        phase_hash["all"].update(record)
        if phase not in first_last:
            first_last[phase] = {"first": iso}
        first_last[phase]["last"] = iso
        wall += HOUR
    assert all(next(it, None) is None for it in (public, calendar, historical, old_panels))
    assert dict(count) == coverage["months"] and gaps == coverage["unsettled_hours"]
    assert phase_hash["all"].hexdigest() == coverage["sample_sha256"]
    for key in ("warm", "deployment"):
        assert phase_hash[key].hexdigest() == coverage["phase_sample_sha256"][key]
    assert sum(row["settled"] for row in count.values()) == coverage["all"]["settled"]
    return {"status": "passed", "method": "Independent four CSV parser, physical UTC clock, unary calendar encoding and prior published optional-hour and valid-hour paths.",
            "checked_intended": sum(c["intended"] for c in count.values()), "checked_settled": coverage["all"]["settled"],
            "warm_valid_rows_matched_to_previous_telemetry": old_valid, "prior_monthly_rows_matched_including_missing": old_issued,
            "prior_monthly_ledger_sha256": hashlib.sha256(old_panel_path.read_bytes()).hexdigest(),
            "first_last": first_last, "source_raw_sha256": raw_hashes,
            "sample_sha256": phase_hash["all"].hexdigest(), "phase_sample_sha256": coverage["phase_sample_sha256"],
            "coverage_sha256": hashlib.sha256((HERE/"coverage.json").read_bytes()).hexdigest(),
            "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))

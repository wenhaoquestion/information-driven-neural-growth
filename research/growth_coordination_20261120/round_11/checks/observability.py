"""Compare sealed hourly and monthly Seattle forecasts without refitting a model."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from bisect import bisect_right
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent / "evaluation"
PROJECT = HERE.parent.parent
CUTS = (0.2, 0.4, 0.6, 0.8)
MONTHLY = ("prompt", "delayed", "frozen_prompt", "frozen_delayed")
ZONE = ZoneInfo("America/Los_Angeles")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a, b):
    if abs(a - b) > 1e-12:
        raise ValueError(f"Failed numerical identity: {a} vs {b}")


def timestamp(raw):
    value = datetime.fromisoformat(raw)
    if value.utcoffset() is None:
        raise ValueError(f"Missing clock offset: {raw}")
    local = value.astimezone(ZONE)
    if local.utcoffset() != value.utcoffset() or local.minute or local.second or local.microsecond:
        raise ValueError(f"Expected integral Seattle wall hour: {raw}")
    return local.isoformat()


def read(path, monthly):
    with gzip.open(path, "rt", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if monthly:
            time_key, label = "target_local", "settled_y"
            columns = {name: name for name in MONTHLY}
        else:
            time_key, label = "timestamp", "y"
            columns = {name: name[2:] for name in fields if name.startswith("p_")}
        required = {time_key, label, *columns}
        if required - set(fields) or not columns:
            raise ValueError(f"Unexpected forecast schema: {fields}")
        rows = {}
        missing = 0
        for row in reader:
            key = timestamp(row[time_key])
            if key in rows:
                raise ValueError(f"Duplicate target in {path.name}: {key}")
            raw_y = row[label]
            if raw_y not in ("0", "1", ""):
                raise ValueError(f"Invalid outcome at {key}: {raw_y}")
            y = int(raw_y) if raw_y else None
            missing += y is None
            probs = {arm: float(row[col]) for col, arm in columns.items()}
            if not all(0 <= p <= 1 for p in probs.values()):
                raise ValueError(f"Invalid forecast at {key}")
            rows[key] = (y, probs)
    return rows, {"source": path.name, "sha256": digest(path), "rows": len(rows),
                  "settled": len(rows) - missing, "missing_label": missing}


def decompose(probs, ys):
    n = len(ys)
    q = sum(ys) / n
    bins = [[] for _ in range(5)]
    for p, y in zip(probs, ys, strict=True):
        bins[bisect_right(CUTS, p)].append((p, y))

    detail = []
    resolution = calibration = within_var = within_cov = 0.
    for b, entries in enumerate(bins):
        m = len(entries)
        record = {"bin": b, "count": m, "mean_forecast": None, "event_frequency": None}
        if m:
            pbar = math.fsum(p for p, _ in entries) / m
            ybar = sum(y for _, y in entries) / m
            resolution += m / n * (ybar - q)**2
            calibration += m / n * (pbar - ybar)**2
            within_var += math.fsum((p - pbar)**2 for p, _ in entries) / n
            within_cov += math.fsum((p - pbar) * (y - ybar) for p, y in entries) / n
            record.update(mean_forecast=pbar, event_frequency=ybar)
        detail.append(record)
    uncertainty = q * (1 - q)
    remainder = within_var - 2 * within_cov
    brier = math.fsum((p - y)**2 for p, y in zip(probs, ys, strict=True)) / n
    close(brier, uncertainty - resolution + calibration + remainder)
    return {"brier": brier, "uncertainty": uncertainty, "resolution": resolution,
            "calibration_error": calibration, "within_bin_remainder": remainder,
            "within_forecast_variance": within_var, "within_forecast_outcome_covariance": within_cov,
            "bins": detail}


def summarize(keys, hourly, monthly, hourly_names):
    ys = [monthly[k][0] for k in keys]
    paths = {"hourly_" + a: [hourly[k][1][a] for k in keys] for a in hourly_names}
    paths.update({a: [monthly[k][1][a] for k in keys] for a in MONTHLY})
    metrics = {a: decompose(ps, ys) for a, ps in paths.items()}
    main = next((a for a in ("hourly_main", "hourly_linear") if a in metrics), None)
    if hourly_names and not main:
        raise ValueError(f"Missing hourly main-effects comparator: {hourly_names}")
    comparisons = {}
    focal = [(main, "prompt"), (main, "delayed")] if main else []
    focal.append(("delayed", "prompt"))
    extra = [(a, "prompt") for a in paths if a.startswith("hourly_") and a != main]
    for left, right in focal + extra:
        a, b = metrics[left], metrics[right]
        direct = math.fsum((p - y)**2 - (r - y)**2
                           for p, r, y in zip(paths[left], paths[right], ys, strict=True)) / len(ys)
        parts = {"minus_resolution_change": b["resolution"] - a["resolution"],
                 "calibration_change": a["calibration_error"] - b["calibration_error"],
                 "within_change": a["within_bin_remainder"] - b["within_bin_remainder"]}
        close(direct, math.fsum(parts.values()))
        close(direct, a["brier"] - b["brier"])
        comparisons[f"{left} minus {right}"] = {"paired_mean_brier_change": direct, **parts}
    return {"hours": len(keys), "events": sum(ys), "policies": metrics, "contrasts": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true", help="2019–2020 implementation check")
    parser.add_argument("--monthly-only", action="store_true", help="Evaluate the release-clock contrast before the hourly ledger arrives")
    parser.add_argument("--hourly", type=Path)
    parser.add_argument("--monthly", type=Path)
    args = parser.parse_args()
    lock = json.loads((HERE / "observability_lock.json").read_text())
    protocol = HERE / "observability_protocol.md"
    if digest(protocol) != lock["sha256"]["checks/observability_protocol.md"]:
        raise ValueError("Registration changed")
    first = 2019 if args.fixture else 2023
    if args.fixture:
        default_h = PROJECT / "round_09/evaluation/new_source/ledgers/seattle.csv.gz"
        default_m = PROJECT / "round_10/checks/calendar_panels.csv.gz"
    else:
        default_h = EVALUATION / "ledgers/seattle.csv.gz"
        default_m = EVALUATION / "monthly/calendar_panels.csv.gz"
    hp, mp = args.hourly or default_h, args.monthly or default_m
    m, m_receipt = read(mp, True)
    valid_m = {k for k, (y, _) in m.items() if y is not None}
    keys = sorted(valid_m)
    if {int(k[:4]) for k in keys} != {first, first + 1}:
        raise ValueError("Wrong target years")
    h, h_receipt, arms = {}, None, []
    if not args.monthly_only:
        h, h_receipt = read(hp, False)
        valid_h = {k for k, (y, _) in h.items() if y is not None}
        if valid_h != valid_m:
            raise ValueError(f"Mismatched settled support: {len(valid_h ^ valid_m)} unmatched")
        if any(h[k][0] != m[k][0] for k in keys):
            raise ValueError("The archives disagree on settled outcomes")
        arms = list(h[keys[0]][1])
        if not args.fixture and len(arms) != 12:
            raise ValueError(f"Expected 12 hourly policies, found {arms}")
    periods = {"all": summarize(keys, h, m, arms)}
    for year in (first, first + 1):
        periods[str(year)] = summarize([k for k in keys if k.startswith(str(year))], h, m, arms)
    result = {"purpose": "2019–2020 code fixture only" if args.fixture else "2023–2024 historical replay",
              "protocol_sha256": digest(protocol), "analysis_sha256": digest(Path(__file__)),
              "bin_internal_lower_edges": CUTS, "hourly": h_receipt, "monthly": m_receipt,
              "matched_settled_rows": len(keys) if h_receipt else None, "periods": periods}
    name = "observability_fixture" if args.fixture else "observability"
    suffix = "_monthly" if args.monthly_only else ("" if args.fixture else "_results")
    out = HERE / (name + suffix + ".json")
    out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["purpose"], len(keys), out.name)


if __name__ == "__main__":
    main()

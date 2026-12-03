"""Sharp partial-identification intervals for two fixed, issued Spokane forecasts."""

import csv
import gzip
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent / "evaluation"
SOURCE = EVALUATION / "source"
CATEGORIES = (
    "equal_below", "equal_at_or_above",
    "unequal_both_below", "unequal_both_at_or_above",
    "straddle_total_high", "straddle_direction_sum_high", "absent",
)
ACCEPTED = {"equal_below": 0, "equal_at_or_above": 1}
BRACKET = dict(ACCEPTED, unequal_both_below=0, unequal_both_at_or_above=1)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def target_hours():
    zone = ZoneInfo("America/Los_Angeles")
    wall = datetime(2023, 1, 1)
    while wall < datetime(2025, 1, 1):
        possible = set()
        for fold in (0, 1):
            instant = wall.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
            if instant.astimezone(zone).replace(tzinfo=None) == wall:
                possible.add(instant)
        if len(possible) == 1:
            yield wall, possible.pop().astimezone(zone).isoformat()
        wall += timedelta(hours=1)


def classify(records):
    if not records:
        return "absent"
    assert len(records) == 1, "unexpected distinct source records on an intended hour"
    total, east, west = next(iter(records))
    sides = east + west
    if total == sides:
        return "equal_at_or_above" if total >= 50 else "equal_below"
    if min(total, sides) >= 50:
        return "unequal_both_at_or_above"
    if max(total, sides) < 50:
        return "unequal_both_below"
    return "straddle_total_high" if total >= 50 else "straddle_direction_sum_high"


def source_categories():
    receipt = json.loads((SOURCE / "source_receipt.json").read_bytes())
    preserved = (SOURCE / receipt["preserved_file"]).read_bytes()
    assert sha(preserved) == receipt["gzip_sha256"]
    raw = gzip.decompress(preserved)
    assert sha(raw) == receipt["raw_response_sha256"]
    intended = dict(target_hours())
    rows = defaultdict(set)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        wall = datetime.fromisoformat(row["date"])
        if wall.year not in (2023, 2024):
            continue
        assert not (wall.minute or wall.second or wall.microsecond or wall.tzinfo)
        if wall not in intended:
            continue
        numbers = [row[k] for k in ("spokane_st_bridge_total", "east", "west")]
        assert all(s.isascii() and s.isdecimal() for s in numbers)
        rows[wall].add(tuple(map(int, numbers)))
    categories = {stamp: classify(rows.get(wall)) for wall, stamp in intended.items()}
    return categories, {"raw_city_csv": sha(raw), "preserved_gzip": sha(preserved)}


def source_summary(categories):
    counts = Counter(categories)
    accepted = sum(counts[k] for k in ACCEPTED)
    bracket = sum(counts[k] for k in BRACKET)
    return dict(intended=counts.total(), accepted=accepted, unconstrained_free=counts.total()-accepted,
                bracket_fixed=bracket, bracket_free=counts.total()-bracket,
                **{k: counts[k] for k in CATEGORIES})


def score_period(rows, official):
    accepted = []
    fixed = {"unconstrained": [], "bracket": []}
    free = {"unconstrained": [], "bracket": []}
    for category, p, r in rows:
        assert 0 < p < 1 and 0 < r < 1
        differences = (math.log1p(-r) - math.log1p(-p), math.log(r) - math.log(p))
        if category in ACCEPTED:
            accepted.append(differences[ACCEPTED[category]])
        for name, mapping in (("unconstrained", ACCEPTED), ("bracket", BRACKET)):
            if category in mapping:
                fixed[name].append(differences[mapping[category]])
            else:
                free[name].append(differences)
    observed = math.fsum(accepted)
    assert len(rows) == official["intended"] and len(accepted) == official["settled"]
    assert math.isclose(observed, official["comparisons"]["protected_minus_repair"]["paired_nats"],
                        abs_tol=2e-8, rel_tol=0)
    result = {"intended": len(rows), "accepted": len(accepted), "accepted_delta_nats": observed}
    for name, deltas in free.items():
        lower = math.fsum([*fixed[name], *(min(d) for d in deltas)])
        upper = math.fsum([*fixed[name], *(max(d) for d in deltas)])
        width = math.fsum(abs(d0 - d1) for d0, d1 in deltas)
        assert math.isclose(upper - lower, width, abs_tol=1e-12, rel_tol=1e-13)
        result[name] = dict(fixed_delta_nats=math.fsum(fixed[name]), free=len(deltas),
                            free_with_different_forecasts=sum(d0 != d1 for d0, d1 in deltas),
                            lower_nats=lower, upper_nats=upper)
    a, b = result["unconstrained"], result["bracket"]
    assert a["lower_nats"] <= b["lower_nats"] + 1e-12 and b["upper_nats"] <= a["upper_nats"] + 1e-12
    return result


def evaluate(categories, hashes):
    receipt = json.loads((EVALUATION / "execution_receipt.json").read_bytes())
    path = EVALUATION / "panels.csv.gz"
    digest = sha(path.read_bytes())
    assert receipt["identical_passes"] == 3 and digest == receipt["sha256"][path.name]
    official = json.loads((EVALUATION / "results.json").read_bytes())
    assert digest == official["input_sha256"][path.name]
    hashes.update(issued_panels_gzip=digest, execution_receipt=sha((EVALUATION/"execution_receipt.json").read_bytes()))
    by_clock = {"delayed": {}, "prompt": {}}
    with gzip.open(path, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["phase"] == "warm":
                assert int(row["month"][:4]) < 2023
                continue
            assert row["phase"] == "scored"
            stamp = row["timestamp"]
            category = categories[stamp]
            expected_y = str(ACCEPTED[category]) if category in ACCEPTED else ""
            assert row["y"] == expected_y and row["month"] == stamp[:7]
            series = by_clock[row["clock"]]
            assert stamp not in series
            series[stamp] = (category, float(row["p_protected"]), float(row["p_repair"]))
    result = {}
    for clock, series in by_clock.items():
        assert series.keys() == categories.keys()
        by_month, by_year = defaultdict(list), defaultdict(list)
        for stamp, observation in series.items():
            by_month[stamp[:7]].append(observation)
            by_year[stamp[:4]].append(observation)
        reference = official["clocks"][clock]
        all_rows = score_period(list(series.values()), reference["all"])
        monthly = {k: score_period(v, reference["months"][k]) for k, v in sorted(by_month.items())}
        annual = {k: score_period(v, reference["years"][k]) for k, v in sorted(by_year.items())}
        for group in (monthly, annual):
            for scenario in ("bracket", "unconstrained"):
                for bound in ("lower_nats", "upper_nats"):
                    combined = math.fsum(item[scenario][bound] for item in group.values())
                    assert math.isclose(combined, all_rows[scenario][bound], abs_tol=1e-11, rel_tol=0)
        result[clock] = dict(all=all_rows, years=annual, months=monthly)
    return result


def main():
    categories, hashes = source_categories()
    by_month = defaultdict(list)
    for stamp, category in categories.items():
        by_month[stamp[:7]].append(category)
    counts = source_summary(categories.values())
    assert counts["intended"] == 17540 and counts["accepted"] == 15585 and len(by_month) == 24
    monthly = {month: source_summary(rows) for month, rows in sorted(by_month.items())}
    scores = evaluate(categories, hashes)
    result = dict(analysis="Spokane 2017–2024, mixed-resolution hours withheld",
                  signed_quantity="protected minus repair, cumulative natural-log loss on fixed issued panels",
                  source_coverage={"all": counts, "months": monthly}, clocks=scores, sha256=hashes)
    (HERE / "missing_bounds.json").write_text(json.dumps(result, indent=2, ensure_ascii=False,
                                                          allow_nan=False) + "\n")
    print(json.dumps({clock: data["all"] for clock, data in scores.items()}, indent=2))


if __name__ == "__main__":
    main()

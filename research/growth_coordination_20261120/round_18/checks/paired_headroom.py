"""Reconstruct two Thomas Street schedules, then price directional and timing hindsight."""
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations, groupby, product
from operator import itemgetter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DIRECTIONS = ("northbound", "southbound")
STATES = ("neither", "south_only", "north_only", "both")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rank_key(row, arm):
    timestamp, direction = row["timestamp"], row["direction"]
    key = f"BGT-R15-allocation-v1|{timestamp}|{direction.removesuffix('bound')}"
    return (-float(row["p_" + arm]), hashlib.sha256(key.encode()).hexdigest(), timestamp, direction)


def count_states(hours):
    states = Counter()
    for _, y, direction, tied in hours:
        chosen, other = y if direction == "northbound" else y[::-1]
        states[STATES[2*y[0] + y[1]]] += 1
        states["actual_hits"] += chosen
        states["switchable_misses"] += int(other > chosen)
        states["tied_direction_scores"] += tied
        states["switchable_on_tie"] += int(tied and other > chosen)
    result = {field: states[field] for field in (*STATES, "actual_hits", "switchable_misses",
                                                 "tied_direction_scores", "switchable_on_tie")}
    result["hours"] = len(hours)
    result["any_positive"] = len(hours) - result["neither"]
    assert result["any_positive"] == result["actual_hits"] + result["switchable_misses"]
    return result


def month_rows(rows, old_schedule, counts, round_id, arm):
    clock, month, issue = itemgetter("clock", "month", "issue_time")(rows[0])
    pairs = defaultdict(dict)
    for row in rows:
        direction, stamp = row["direction"], row["timestamp"]
        assert row["issue_time"] == issue and stamp.startswith(month)
        assert direction in DIRECTIONS and direction not in pairs[stamp]
        assert row["y"] in ("0", "1"), "This complete-case audit needs both released outcomes."
        pairs[stamp][direction] = row
    slots = []
    hour_data = []
    labels = []
    for stamp, pair in sorted(pairs.items()):
        assert set(pair) == set(DIRECTIONS)
        north, south = [pair[d] for d in DIRECTIONS]
        y = int(north["y"]), int(south["y"])
        keys = rank_key(north, arm), rank_key(south, arm)
        key = min(keys)
        slots.append(key)
        labels.append(f"{stamp},{y[0]},{y[1]}\n")
        hour_data.append((stamp, y, key[3], keys[0][0] == keys[1][0]))
    slots.sort()
    k = len(slots) // 10
    selected = set()
    original = old_schedule[clock, month, arm]
    assert len(original) == k
    for rank, ((minus_p, tie, stamp, direction), old) in enumerate(zip(slots[:k], original, strict=True), 1):
        assert (rank, stamp, direction, -minus_p, tie, issue, pairs[stamp][direction]["y"]) == (
            int(old["rank"]), old["timestamp"], old["direction"], float(old["p"]),
            old["tie_sha256"], old["issue_time"], old["y"])
        selected.add(stamp)
    assert len(selected) == k
    monthly = []
    for direction in ("both", *DIRECTIONS):
        all_rows = [hour for hour in hour_data if direction == "both" or hour[2] == direction]
        a = count_states(all_rows)
        s = count_states([hour for hour in all_rows if hour[0] in selected])
        archived_count = counts[clock, month, arm, direction]
        assert (s["hours"], s["actual_hits"], 0) == tuple(int(archived_count[field])
                                                          for field in ("shifts", "known_hits", "unknown"))
        row = {"round": round_id, "clock": clock, "month": month, "archive_arm": arm,
               "policy": "quarter" if arm == "quarter" else "reference", "forecast_direction": direction}
        for scope, data in (("all", a), ("selected", s)):
            row.update({f"{scope}_{name}": v for name,v in data.items()})
        row["unselected_any_positive"] = a["any_positive"] - s["any_positive"]
        # Month-wide ceilings can't be split across directions without a second budget convention.
        ceilings = ("joint_ceiling", "added_by_reselecting_after_direction_correction",
                    "ceiling_reselecting_with_original_direction", "added_by_reselecting_with_original_direction")
        if direction == "both":
            joint, held_direction = min(k, a["any_positive"]), min(k, a["actual_hits"])
            extra = joint - s["any_positive"]
            assert extra == min(s["neither"], row["unselected_any_positive"])
            assert joint - s["actual_hits"] == s["switchable_misses"] + extra
            row.update(zip(ceilings, (joint, extra, held_direction, held_direction - s["actual_hits"]), strict=True))
        else:
            row.update(dict.fromkeys(ceilings))
        monthly.append(row)
    return monthly, hashlib.sha256("".join(labels).encode()).hexdigest()


def audit_round(round_id, expected_months, ref):
    d = ROOT / f"round_{round_id}" / "evaluation"
    artifacts = ("panels.csv.gz", "schedule.csv.gz")
    custody = {name: digest(d / name) for name in artifacts}
    replicated = json.loads((d / "reproduction.json").read_text())["byte_identical_sha256"]
    assert all(replicated[k] == v for k, v in custody.items())
    custody["reproduction.json"] = digest(d / "reproduction.json")
    arms = (ref, "quarter")
    old_schedule = defaultdict(list)
    with gzip.open(d / "schedule.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            if row["arm"] in arms:
                old_schedule[row["clock"], row["month"], row["arm"]].append(row)
    with (d / "allocations_by_policy.csv").open() as f:
        counts = {(r["clock"], r["period"], r["arm"], r["direction"]): r for r in csv.DictReader(f)
                  if r["arm"] in arms and r["group"] in ("month", "direction_month")}
    all_months = []
    label_hashes = defaultdict(set)
    seen = set()
    with gzip.open(d / "panels.csv.gz", "rt") as f:
        scored = (row for row in csv.DictReader(f) if row["phase"] == "scored")
        for key, block in groupby(scored, itemgetter("clock", "month")):
            assert key not in seen
            seen.add(key)
            rows = list(block)
            for arm in arms:
                new_rows, label_hash = month_rows(rows, old_schedule, counts, round_id, arm)
                all_months.extend(new_rows)
                label_hashes[key[1]].add(label_hash)
    assert seen == {(clock, m) for clock in ("delayed", "prompt") for m in expected_months}
    assert all(len(hashes) == 1 for hashes in label_hashes.values())
    return all_months, custody


def verify_small_panels():
    """All three-hour outcomes, selected timestamps, and original directions."""
    cases = 0
    for states in product(product((0, 1), repeat=2), repeat=3):
        can_hit = tuple(max(pair) for pair in states)
        for directions in product((0, 1), repeat=3):
            chosen = tuple(pair[d] for pair, d in zip(states, directions, strict=True))
            for k in range(4):
                subsets = tuple(combinations(range(3), k))
                best_original_dirs = max(sum(chosen[i] for i in subset) for subset in subsets)
                assert best_original_dirs == min(k, sum(chosen))
                free_by_subset = {
                    subset: max(sum(states[i][d] for i, d in zip(subset, dirs, strict=True))
                                for dirs in product((0, 1), repeat=k))
                    for subset in subsets
                }
                best = max(free_by_subset.values())
                assert best == min(k, sum(can_hit))
                for subset, fixed_hours in free_by_subset.items():
                    hits = sum(chosen[i] for i in subset)
                    flips = sum(can_hit[i] - chosen[i] for i in subset)
                    absent = sum(not can_hit[i] for i in subset)
                    spare = sum(can_hit[i] for i in range(3) if i not in subset)
                    assert fixed_hours == hits + flips
                    assert best == hits + flips + min(absent, spare)
                    cases += 1
    return cases


def main():
    fixture_cases = verify_small_panels()
    overall = []
    receipts = {}
    for n, years, months, ref in ((17, (2024, 2025), 12, "fixed_fit"), (18, (2026,), 8, "reference")):
        window = [f"{y:04d}-{m:02d}" for y in years for m in range(1, months+1)]
        rows, receipts[n] = audit_round(n, window, ref)
        overall.extend(rows)
    path = Path(__file__).with_suffix(".csv")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(overall[0]))
        writer.writeheader()
        writer.writerows(overall)
    totals = defaultdict(Counter)
    for r in overall:
        if r["forecast_direction"] == "both":
            key = (r["round"], r["clock"], r["policy"])
            totals[key].update({f: v for f, v in r.items() if isinstance(v, int) and f != "round"})
    summary = [dict(round=k[0], clock=k[1], policy=k[2], **v) for k,v in totals.items()]
    Path(__file__).with_suffix(".json").write_text(json.dumps(
        dict(scope="Thomas Street 2024–2025 and January–August 2026; complete held-out joint labels",
             exhaustive_three_hour_cases=fixture_cases, input_sha256=receipts, monthly_csv_sha256=digest(path), monthly_csv_rows=len(overall),
             verified_schedule_rows=sum(r["selected_hours"] for r in summary), totals=summary), indent=2) + "\n")
    for row in summary:
        print(*(row[k] for k in ("round","clock","policy","all_hours","all_north_only","all_south_only","all_both",
                                 "all_neither","all_actual_hits","all_switchable_misses","selected_hours","selected_actual_hits",
                                 "selected_switchable_misses","selected_neither","selected_switchable_on_tie",
                                 "joint_ceiling","added_by_reselecting_after_direction_correction",
                                 "ceiling_reselecting_with_original_direction")))


if __name__ == "__main__":
    main()

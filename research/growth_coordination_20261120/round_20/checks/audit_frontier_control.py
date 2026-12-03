"""Worst-case value of recovering individual direct readings on archived 2023–25 Elliott Bay schedules."""
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent.parent / "round_19/evaluation"
SIDES = ("northbound", "southbound")
STATES = tuple(itertools.product((0, 1), repeat=2))
BUDGETS = (0, 1, 2, 5, 10, 25, 50, 100)


def bit(s):
    assert s in ("", "0", "1")
    return None if s == "" else int(s)


def load():
    receipt = json.loads((EVAL / "reproduction.json").read_text())["byte_identical_sha256"]
    files = ("bounds_inputs.csv.gz", "schedule.csv.gz", "results.json")
    hashes = {}
    for name in files:
        hashes[name] = hashlib.sha256((EVAL / name).read_bytes()).hexdigest()
        assert hashes[name] == receipt[name]
    targets = {}
    with gzip.open(EVAL / files[0], "rt") as f:
        for row in csv.DictReader(f):
            stamp = row["timestamp"]
            assert stamp not in targets and "2023" <= stamp[:4] <= "2025"
            targets[stamp] = ((bit(row["y_north"]), bit(row["y_south"])),
                              (row["north_reason"], row["south_reason"]))
    assert len(targets) == 26298
    coverage = Counter(st[:7] for st in targets)
    actions = defaultdict(dict)
    shifts = Counter()
    with gzip.open(EVAL / files[1], "rt") as f:
        for r in csv.DictReader(f):
            if r["design"] != "exclusive" or r["arm"] not in ("grow", "root", "bank"):
                continue
            key = (r["clock"], r["arm"])
            stamp = r["timestamp"]
            assert stamp not in actions[key]
            assert targets[stamp][0] == (bit(r["y_north"]), bit(r["y_south"]))
            actions[key][stamp] = SIDES.index(r["direction"])
            shifts[key + (r["month"],)] += 1
    for key, slots in actions.items():
        assert len(slots) == 2618
        assert all(shifts[key + (month,)] == h//10 for month,h in coverage.items())
    return targets, actions, json.loads((EVAL / files[2]).read_text()), hashes


def exclusive(side, state):
    return int(side is not None and state[side] == 1 and state[1-side] == 0)


def hour_audit(labels, grow, control):
    states = [s for s in STATES if all(y is None or s[i] == y for i,y in enumerate(labels))]
    f = {s: exclusive(grow,s) - exclusive(control,s) for s in states}
    lo, hi = min(f.values()), max(f.values())
    if lo == hi:
        return lo, hi, None
    missing = [i for i,y in enumerate(labels) if y is None]
    # Local minimax widths from actual compatible states for each possible reading set.
    profiles = []
    for cost in range(len(missing)+1):
        group = []
        for query in itertools.combinations(missing, cost):
            widths = {}
            for state in states:
                still = [v for other,v in f.items() if all(state[i]==other[i] for i in query)]
                widths[state] = max(still)-min(still)
            group.append((query, widths))
        profiles.append(group)
    local = [min(max(w.values()) for _,w in group) for group in profiles]
    # A single compatible witness simultaneously preserves the worst width for every
    # subset of readings, even when their order depends on earlier answers.
    assert any(all(w[s] == max(w.values()) for group in profiles for _,w in group) for s in states)
    exact = next(i for i,v in enumerate(local) if v == 0)
    choices = [[SIDES[i] for i in q] for q,w in profiles[exact] if max(w.values()) == 0]
    return lo, hi, dict(width_by_reading_count=local[:exact+1], exact_reading_sets=choices)


def minimax(profiles):
    # Search all budget allocations over observed hours. Entry b means at most b reads.
    solution = [0]
    for profile in profiles:
        limit = len(solution)-1
        new = []
        for b in range(limit + len(profile)):
            new.append(min(solution[min(limit, b-j)] + w for j,w in enumerate(profile) if j<=b))
        solution = new
    assert all(y <= x for x,y in zip(solution,solution[1:]))
    assert solution[-1] == 0 and (len(solution)==1 or solution[-2] > 0)
    return solution


def summarize(rows):
    profiles = [r["profile"]["width_by_reading_count"] for r in rows if r["profile"] is not None]
    curve = minimax(profiles)
    counts = Counter(tuple(p) for p in profiles)
    bounds = [sum(r[edge] for r in rows) for edge in ("lo", "hi")]
    assert bounds[1]-bounds[0] == curve[0]
    return dict(intended_hours=len(rows), natural_complete_paired_gain=sum(r["lo"] for r in rows if None not in r["observed"]),
                sharp_bounds=bounds, width=curve[0], ambiguous_hours=len(profiles), exact_budget=len(curve)-1,
                width_profiles={",".join(map(str,p)):v for p,v in sorted(counts.items())},
                worst_width_by_budget={k:curve[min(k,len(curve)-1)] for k in BUDGETS},
                minimum_worst_width_all_budgets=curve,
                uncertainty_type_counts=dict(Counter(r["kind"] for r in rows if r["profile"] is not None)))


def main():
    targets,actions,registered,hashes = load()
    results = {}
    for clock in ("delayed","prompt"):
        for control in ("root","bank"):
            data = []
            grown, other = actions[clock,"grow"], actions[clock,control]
            for stamp,(observed,reasons) in targets.items():
                g, c = grown.get(stamp), other.get(stamp)
                lo,hi,profile = hour_audit(observed, g, c)
                kind = ("only_grow" if g is not None and c is None else "only_control" if c is not None and g is None
                        else "opposite" if g != c else "same_slot" if g is not None else "unselected")
                data.append(dict(timestamp=stamp, observed=observed, source_reasons=reasons, grow=None if g is None else SIDES[g],
                                 control=None if c is None else SIDES[c], lo=lo,hi=hi,kind=kind,profile=profile))
            total = summarize(data)
            years = {y:summarize([r for r in data if r["timestamp"][:4]==y]) for y in ("2023","2024","2025")}
            for output, group in [(total, registered["clocks"][clock]["all"])] + [
                    (s, registered["clocks"][clock]["years"][y]) for y,s in years.items()]:
                record = group["comparisons"]["grow_minus_"+control]["schedules"]["exclusive"]
                assert output["sharp_bounds"] == [record["lower"],record["upper"]]
                assert output["natural_complete_paired_gain"] == record["observed_hit_difference"]
            result = dict(all=total, years=years, uncertain_hours=[r for r in data if r["profile"] is not None])
            results[clock+"_grow_minus_"+control] = result
            print(clock, control, total["sharp_bounds"], total["width_profiles"], total["exact_budget"], total["worst_width_by_budget"])
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(
        scope="Frozen Elliott Bay 2023–25 schedules and naturally recorded bits; hypothetical one-bit recovery.",
        input_sha256=hashes, side_order=SIDES, results=results),indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()

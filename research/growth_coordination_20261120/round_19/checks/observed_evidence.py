"""Reprice original Elliott Bay review panels when only one sensor reports."""
from collections import Counter, defaultdict
import csv
import gzip
from itertools import product
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
STATES = ("00", "10", "01", "11")
ARMS = ("grow", "root")
BARRIER = math.log(10)


def gains(incumbent, nominee, observation):
    feasible = [i for i, state in enumerate(STATES)
                if all(v == "" or v == bit for v, bit in zip(observation, state, strict=True))]
    ratios = [math.log(nominee[i] / incumbent[i]) for i in feasible]
    coarsened = math.log(sum(nominee[i] for i in feasible) / sum(incumbent[i] for i in feasible))
    return coarsened if any(observation) else 0., min(ratios), max(ratios)


def fixture():
    p = (.25, .35, .15, .25)
    q = (.25, .20, .30, .25)
    for bits in product(("", "0", "1"), repeat=2):
        observed, lower, upper = gains(p, q, bits)
        assert lower - 1e-14 <= observed <= upper + 1e-14
    assert math.isclose(gains(p, q, ("1", ""))[0], math.log(.45 / .60))
    # The same two partial readings permit a negative, zero, or positive joint gain.
    choices = [gains(p, q, bits) for bits in (("1", ""), ("", "1"))]
    assert sum(v[1] for v in choices) < 0 < sum(v[2] for v in choices)
    assert gains(p, q, ("1", "1")) == (0., 0., 0.)


def analyze():
    with gzip.open(EVAL / "bounds_inputs.csv.gz", "rt") as f:
        labels = {r["timestamp"]: (r["y_north"], r["y_south"]) for r in csv.DictReader(f)}
    stages = {}
    with gzip.open(EVAL / "issues.jsonl.gz", "rt") as f:
        for line in f:
            event = json.loads(line)
            for arm in ARMS:
                release = event["release"][arm]
                if release and release["progress"] and release["progress"]["used"]:
                    stage = release["progress"]
                    key = event["clock"], arm, stage["origin"], stage["block_id"]
                    assert key not in stages
                    stages[key] = (stage, release["review"])

    totals = defaultdict(Counter)
    with gzip.open(EVAL / "shadows.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            if row["arm"] not in ARMS:
                continue
            clock, arm = row["clock"], row["arm"]
            key = clock, arm, int(row["origin"]), int(row["block"])
            if key not in stages:
                continue
            inc, nom = ([float(row[f"{model}_{s}"]) for s in STATES] for model in ("inc", "nom"))
            bits = labels[row["timestamp"]]
            observed, low, high = gains(inc, nom, bits)
            a = totals[key]
            a["rows"] += 1
            a["low"] += low
            a["high"] += high
            if all(bits):
                a["paired"] += 1
                a["discordant"] += int(bits[0] != bits[1])
                a["complete_gain"] += observed
            elif any(bits):
                side = "north" if bits[0] else "south"
                stem = f"{side}_{bits[0] or bits[1]}"
                a[stem + "_rows"] += 1
                a[stem + "_gain"] += observed
                a["single_gain"] += observed
                a["single"] += 1
            else:
                a["neither"] += 1
    assert totals.keys() == stages.keys()
    histories = defaultdict(list)
    for key, (stage, review) in stages.items():
        a = totals[key]
        assert a["paired"] == stage["complete_count"] and a["discordant"] == stage["discordant_count"]
        assert abs(a["complete_gain"] - stage["gain"]) < 1e-8
        histories[key[:3]].append((key[-1], stage, review, a))
    reports = []
    for (clock, arm, origin), history in sorted(histories.items()):
        complete = coarse = lower = upper = 0.
        alt = None
        paths = []
        for block, stage, review, a in sorted(history):
            complete += a["complete_gain"]
            coarse += a["complete_gain"] + a["single_gain"]
            lower += a["low"]
            upper += a["high"]
            assert abs(complete - stage["cumulative_gain"]) < 1e-8
            assert lower - 1e-8 <= coarse <= upper + 1e-8
            original = ("upper" if complete >= BARRIER else "lower" if complete <= -BARRIER
                        else "horizon" if stage["panels_used"] == 4 else None)
            assert original == (review["reason"] if review and review["reason"] != "terminal_censored" else None)
            if alt is None:
                closure = ("upper" if coarse >= BARRIER else "lower" if coarse <= -BARRIER
                           else "horizon" if stage["panels_used"] == 4 else None)
                if closure:
                    alt = {"block": block, "reason": closure, "terminal": stage["terminal"]}
            paths.append(dict(block=block, complete=complete, coarsened=coarse,
                              lower=lower, upper=upper, **a))
        assert review
        status = ("both_terminal_censored" if alt is None and review["reason"] == "terminal_censored"
                  else "open_at_original_stop" if alt is None else "same" if
                  (alt["block"], alt["reason"]) == (block, review["reason"]) else
                  "earlier_" + alt["reason"] if alt["block"] < block else "different_" + alt["reason"])
        reports.append(dict(clock=clock, arm=arm, origin=origin, edit=review["edit"],
                            original=review["reason"], original_installed=review["installed"],
                            terminal=review["terminal"], alternative=alt, status=status, panels=paths))
    return reports


if __name__ == "__main__":
    fixture()
    if (EVAL / "execution_receipt.json").is_file():
        result = analyze()
        output = {"reviews": result, "counts": dict(Counter(r["status"] for r in result))}
        (HERE / "observed_evidence.json").write_text(json.dumps(output, indent=2) + "\n")
        print(len(result), output["counts"])
    else:
        print("Nine missingness fixtures passed. Original execution receipt pending.")

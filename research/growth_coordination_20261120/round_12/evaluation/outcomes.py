"""Score fixed Seattle issue ledgers and attribute accepted calendar corrections on later issues."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import gzip
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np


ARMS = ("replaceable", "permanent", "base", "warm_fixed", "immediate", "bank", "quarter", "cell72")
CLOCKS = ("delayed", "prompt")
GATES = ("permanent", "replaceable")
THRESHOLDS = (0.20, 0.50, 0.80)
AXIS = (0,)*23 + (1,)*11 + (2,)*3
ENTRIES = [None] + [(i, j, d) for i, j in combinations(range(37), 2) if AXIS[i] != AXIS[j]
                     for d in (-1., -.5, .5, 1.)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def total(values):
    return math.fsum(map(float, values))


def count(mask):
    return int(np.count_nonzero(mask))


def losses(p, y):
    return np.where(y == 1, -np.log(p), -np.log1p(-p))


@dataclass
class Rows:
    block: np.ndarray
    month: np.ndarray
    stamps: list
    y: np.ndarray
    p: dict
    shadow: dict
    signs: np.ndarray


def read_rows(path):
    grouped = defaultdict(list)
    with gzip.open(path, "rt", newline="") as source:
        for row in csv.DictReader(source):
            if row["phase"] == "scored":
                grouped[row["clock"]].append(row)
    output = {}
    for clock in CLOCKS:
        raw = grouped[clock]
        stamps = [datetime.fromisoformat(row["timestamp"]) for row in raw]
        if not stamps or any(a >= b for a, b in zip(stamps, stamps[1:])):
            raise ValueError(f"missing or unordered {clock} targets")
        signs = np.array([([int(t.hour >= k) for k in range(1, 24)] + [int(t.month >= k) for k in range(2, 13)]
                          + [int(t.weekday() < 5), int(t.weekday() == 5), int(t.weekday() == 6)]) for t in stamps], dtype=np.int8)*2-1
        p = {a: np.array([float(r["p_"+a]) for r in raw]) for a in ARMS}
        if not all(np.all((values > 0) & (values < 1)) for values in p.values()):
            raise ValueError("a served probability is outside the open unit interval")
        y = np.array([-1 if r["y"] == "" else int(r["y"]) for r in raw], dtype=np.int8)
        if not np.all(np.isin(y, [-1, 0, 1])):
            raise ValueError("invalid settlement")
        output[clock] = Rows(np.array([int(r["block"]) for r in raw]), np.array([r["month"] for r in raw]), stamps, y, p,
                             {g: np.array([float(r["shadow_"+g]) if r["shadow_"+g] else np.nan for r in raw]) for g in GATES}, signs)
    if output["delayed"].stamps != output["prompt"].stamps or not np.array_equal(output["delayed"].y, output["prompt"].y):
        raise ValueError("clock comparison uses different target paths")
    return output


def summary(rows, period):
    y = rows.y[period]
    valid = y >= 0
    pos, neg = y == 1, y == 0
    n = count(valid)
    arms, pairs = {}, {}
    actions, loss = {}, {}
    for a in ARMS:
        p = rows.p[a][period]
        loss[a] = losses(p[valid], y[valid])
        l = total(loss[a])
        thresholds = {}
        for t in THRESHOLDS:
            k = f"{t:.2f}"
            act = p >= t
            actions[a, k] = act
            fp, fn = count(act & neg), count(~act & pos)
            thresholds[k] = dict(issued_alerts=count(act), alerts=count(act & valid), missing_alerts=count(act & ~valid),
                                 false_alarms=fp, misses=fn, true_positives=count(act & pos), true_negatives=count(~act & neg),
                                 unit_cost_errors=fp+fn, weighted_cost=t*fp+(1-t)*fn, exact_threshold=count((p == t) & valid))
        arms[a] = dict(loss_nats=l, nats_per_1000=1000*l/n if n else None, actions=thresholds)
    for a, b in combinations(ARMS, 2):
        delta = total(loss[a]-loss[b])
        changed = rows.p[a][period] != rows.p[b][period]
        thresholds = {}
        for t in THRESHOLDS:
            k = f"{t:.2f}"
            on, off = actions[a,k] & ~actions[b,k], ~actions[a,k] & actions[b,k]
            vals = dict(on_y0=count(on & neg), on_y1=count(on & pos), off_y0=count(off & neg), off_y1=count(off & pos),
                        on_missing=count(on & ~valid), off_missing=count(off & ~valid))
            fp, fn = vals["on_y0"]-vals["off_y0"], vals["off_y1"]-vals["on_y1"]
            thresholds[k] = dict(**vals, action_flips=count((on | off) & valid), issued_action_flips=count(on | off),
                                 delta_false_alarms=fp, delta_misses=fn, delta_alerts=count(on & valid)-count(off & valid),
                                 unit_cost_difference=fp+fn, weighted_cost_difference=t*fp+(1-t)*fn)
        pairs[a+"_minus_"+b] = dict(paired_nats=delta, nats_per_1000=1000*delta/n if n else None,
                                    changed_probabilities=count(changed & valid), changed_issued_probabilities=count(changed),
                                    actions=thresholds)
    return dict(intended=len(y), settled=n, positives=count(pos), negatives=count(neg), missing=count(~valid),
                arms=arms, comparisons=pairs)


def candidate(rows, entry_id):
    q = rows.p["base"]
    if entry_id == 0:
        return q
    i, j, offset = ENTRIES[entry_id]
    shifted = np.log(q)-np.log1p(-q)+offset*rows.signs[:,i]*rows.signs[:,j]
    e = np.exp(-np.abs(shifted))
    return np.where(shifted >= 0, 1./(1.+e), e/(1.+e))


def followup(rows, change, end, get):
    start = change["effective_issue_id"]
    present = (rows.block >= start) & (rows.block < end)
    valid = present & (rows.y >= 0)
    a, b = get(change["nominee_id"]), get(change["incumbent_id"])
    y = rows.y[valid]
    differences = losses(a[valid], y) - losses(b[valid], y)
    equal = a == b
    monthly = []
    cumulative = 0.
    first_payback = None
    for block in np.unique(rows.block[present]):
        mask = rows.block[valid] == block
        contribution = total(differences[mask])
        cumulative = math.fsum((cumulative, contribution))
        month = str(rows.month[rows.block == block][0])
        monthly.append(dict(block=int(block), month=month, valid=count(mask), new_minus_old_nats=contribution, cumulative_nats=cumulative))
        if cumulative < 0 and first_payback is None:
            first_payback = month
    return dict(intended=count(present), valid=count(valid), missing=count(present & ~valid),
                probability_ties=count(equal & valid), issued_probability_ties=count(equal & present),
                distinct_valid_forecasts=count(~equal & valid), new_minus_old_nats=total(differences),
                first_negative_cumulative_month=first_payback, monthly_path=monthly)


def attribution(rows, records, primary_nats):
    blocks = list(map(int, np.unique(rows.block)))
    months = {b: str(rows.month[rows.block == b][0]) for b in blocks}
    issues = {int(rec["block"]): rec for rec in records if rec["kind"] == "issue" and int(rec["block"]) in months}
    if set(months) != set(issues):
        raise ValueError("a scored issue receipt is missing")
    cache = {0: rows.p["base"]}
    def get(entry):
        if entry not in cache:
            cache[entry] = candidate(rows, entry)
        return cache[entry]
    output = {}
    last = blocks[-1]+1
    for arm in GATES:
        reviews = []
        installs = []
        for rec in records:
            release = (rec.get("release") or {}).get(arm)
            if not release or not release.get("review"):
                continue
            review = dict(release["review"])
            origin = int(review["block_id"])
            if origin not in months:
                raise ValueError("review of unscored block")
            mask = rows.block == origin
            valid = mask & (rows.y >= 0)
            served = rows.p[arm][mask]
            shadow = rows.shadow[arm][mask]
            assert np.allclose(served, get(review["incumbent_id"])[mask], rtol=0, atol=2e-15)
            assert np.allclose(shadow, get(review["nominee_id"])[mask], rtol=0, atol=2e-15)
            gain = total(losses(rows.p[arm][valid], rows.y[valid])-losses(rows.shadow[arm][valid], rows.y[valid]))
            assert abs(gain-review["gain"]) < 1e-7 and count(valid) == review["valid_count"]
            assert review["qualified"] == bool(count(valid) and review["gain"] >= review["threshold"])
            assert review["installed"] == bool(review["qualified"] and not review["terminal"])
            review.update(validation_month=months[origin], release_record_block=int(rec["block"]),
                          release_month=None if review["terminal"] else rec.get("month"),
                          terminal_qualification_without_exposure=bool(review["terminal"] and review["qualified"]),
                          gain_recomputed_nats=gain)
            reviews.append(review)
            if review["installed"]:
                eff = int(review["effective_issue_id"])
                assert eff in issues and int(issues[eff]["arms"][arm]["incumbent_id"]) == review["nominee_id"]
                installs.append(dict(review, effective_month=months[eff]))
        for index, event in enumerate(installs):
            next_change = installs[index+1]["effective_issue_id"] if index+1 < len(installs) else last
            event["until_next_change"] = followup(rows, event, next_change, get)
            event["through_horizon"] = followup(rows, event, last, get)
        timeline = []
        previous = 0
        for b in blocks:
            info = issues[b]["arms"][arm]
            ent = int(info["incumbent_id"])
            active = rows.block == b
            assert np.allclose(rows.p[arm][active], get(ent)[active], rtol=0, atol=2.e-15)
            installed = next((i for i in installs if i["effective_issue_id"] == b), None)
            assert (ent != previous) == (installed is not None)
            previous = ent
            timeline.append(dict(block=b, month=months[b], incumbent_id=ent, nominee_id=info["nominee_id"],
                                 pending_review_block=info["pending_review_block"], installed=installed is not None))
        totals = dict(scored_issues=len(blocks), no_change_months=[r["month"] for r in timeline if not r["installed"]],
                      reviews=len(reviews), installations=len(installs), zero_valid_reviews=sum(r["valid_count"] == 0 for r in reviews),
                      qualified=sum(r["qualified"] for r in reviews),
                      terminal_reviews=sum(r["terminal"] for r in reviews),
                      terminal_qualified_uninstalled=sum(r["terminal"] and r["qualified"] for r in reviews),
                      zero_exposure_installations=sum(not e["through_horizon"]["valid"] for e in installs),
                      redundant_on_all_valid_suffix_hours=sum(e["through_horizon"]["valid"] > 0 and not e["through_horizon"]["distinct_valid_forecasts"] for e in installs),
                      unfavorable_on_served_interval=sum(e["until_next_change"]["new_minus_old_nats"] > 0 for e in installs),
                      zero_loss_on_served_interval=sum(e["until_next_change"]["new_minus_old_nats"] == 0 for e in installs),
                      never_recouped_on_served_interval=sum(e["until_next_change"]["first_negative_cumulative_month"] is None for e in installs),
                      never_recouped_through_horizon=sum(e["through_horizon"]["first_negative_cumulative_month"] is None for e in installs))
        output[arm] = dict(reviews=reviews, installations=installs, timeline=timeline, summary=totals)
    a = output["replaceable"]["installations"]
    b = output["permanent"]["installations"]
    assert len(b) <= 1 and bool(b) == bool(a)
    if b:
        for field in ("effective_issue_id", "incumbent_id", "nominee_id", "block_id"):
            assert b[0][field] == a[0][field]
        end_prefix = a[1]["effective_issue_id"] if len(a) > 1 else last
    else:
        end_prefix = last
    before = rows.block < end_prefix
    assert np.array_equal(rows.p["replaceable"][before], rows.p["permanent"][before])
    tail = total(e["through_horizon"]["new_minus_old_nats"] for e in a[1:])
    difference = tail-primary_nats
    assert abs(difference) < 1e-7
    return dict(by_arm=output, primary_identity=dict(shared_first_install=bool(a),
                shared_first_entry_id=a[0]["nominee_id"] if a else None,
                later_changes=max(0,len(a)-1), equal_prefix_intended=count(before),
                equal_prefix_settled=count(before & (rows.y >= 0)), suffix_contribution_nats=tail,
                observed_replaceable_minus_permanent_nats=primary_nats, discrepancy_nats=difference))


def run(directory):
    panel_path, issue_path = directory/"panels.csv.gz", directory/"issues.jsonl.gz"
    raw = read_rows(panel_path)
    issued = defaultdict(list)
    with gzip.open(issue_path, "rt") as source:
        for line in source:
            rec = json.loads(line)
            issued[rec["clock"]].append(rec)
    result = dict(arms=ARMS, thresholds=THRESHOLDS, phase="scored",
                  input_sha256={p.name: digest(p) for p in (panel_path, issue_path)}, clocks={})
    for clock, rows in raw.items():
        overall = summary(rows, np.ones(len(rows.block), dtype=bool))
        months = {str(m): summary(rows, rows.month == m) for m in np.unique(rows.month)}
        years = {str(year): summary(rows, np.array([t.year == year for t in rows.stamps]))
                 for year in sorted({t.year for t in rows.stamps})}
        att = attribution(rows, issued[clock], overall["comparisons"]["replaceable_minus_permanent"]["paired_nats"])
        result["clocks"][clock] = dict(all=overall, months=months, years=years, attribution=att)
    data = (json.dumps(result, allow_nan=False, indent=2)+"\n").encode()
    output = directory/"results.json"
    if output.exists():
        if data != output.read_bytes():
            raise ValueError("existing results differ")
    else:
        output.write_bytes(data)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    run(parser.parse_args().directory)

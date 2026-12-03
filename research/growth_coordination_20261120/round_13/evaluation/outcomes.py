"""Score frozen Spokane issue ledgers; attribute residual growth and single-entry repairs."""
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


ARMS = ("protected", "repair", "anchor", "fixed", "immediate", "bank", "base", "quarter", "cell72")
CLOCKS = ("delayed", "prompt")
GATES = ("protected", "repair")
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
                                    materially_changed_valid=count((np.abs(rows.p[a][period]-rows.p[b][period]) > 1e-12) & valid),
                                    actions=thresholds)
    return dict(intended=len(y), settled=n, positives=count(pos), negatives=count(neg), missing=count(~valid),
                arms=arms, comparisons=pairs)


def signed_product(rows, entry_id):
    if entry_id == 0:
        return None
    i, j, _ = ENTRIES[entry_id]
    return rows.signs[:, i] * rows.signs[:, j]


def forecast(rows, anchor, entry):
    """Reconstruct complete probabilities from original q, an optional protected term and the live slot."""
    q = rows.p["base"]
    if anchor == entry == 0:
        return q
    eta = np.log(q)-np.log1p(-q)
    for identifier in (anchor, entry):
        if identifier:
            eta += ENTRIES[identifier][2] * signed_product(rows, identifier)
    e = np.exp(-np.abs(eta))
    return np.where(eta >= 0, 1/(1+e), e/(1+e))


def first_stamp(rows, mask):
    indices = np.flatnonzero(mask)
    return rows.stamps[indices[0]].isoformat() if len(indices) else None


def effect(rows, a, b, present):
    valid = present & (rows.y >= 0)
    different = a != b
    material = np.abs(a-b) > 1e-12
    y = rows.y[valid]
    delta = losses(a[valid], y)-losses(b[valid], y)
    by_month = []
    cumulative = []
    first_payback = None
    for block in np.unique(rows.block[present]):
        selected = rows.block[valid] == block
        month = str(rows.month[rows.block == block][0])
        contribution = total(delta[selected])
        cumulative.append(contribution)
        running = total(cumulative)
        by_month.append(dict(block=int(block), month=month, valid=count(selected),
                             new_minus_old_nats=contribution, cumulative_nats=running))
        if first_payback is None and running < 0:
            first_payback = month
    return dict(intended=count(present), valid=count(valid), missing=count(present & ~valid),
                probability_ties=count(~different & valid), issued_probability_ties=count(~different & present),
                distinct_valid_forecasts=count(different & valid), materially_changed_valid=count(material & valid),
                materially_changed_issued=count(material & present), first_intended=first_stamp(rows, present),
                first_valid=first_stamp(rows, valid), first_exactly_changed_valid=first_stamp(rows, valid & different),
                first_materially_changed_issued=first_stamp(rows, present & material),
                first_materially_changed_valid=first_stamp(rows, valid & material),
                new_minus_old_nats=total(delta), first_negative_cumulative_month=first_payback, monthly_path=by_month)


def followup(rows, event, end, get):
    present = (rows.block >= event["effective_issue_id"]) & (rows.block < end)
    new, old = event["nominee_id"], event["incumbent_id"]
    result = effect(rows, get(new), get(old), present)
    p1, p0 = signed_product(rows, new), signed_product(rows, old)
    if p1 is not None and p0 is not None:
        result["same_unsigned_pair_id"] = ENTRIES[new][:2] == ENTRIES[old][:2]
        result["equal_pair_product_issued"] = count((p1 == p0) & present)
        result["opposite_pair_product_issued"] = count((p1 == -p0) & present)
    else:
        result.update(same_unsigned_pair_id=None, equal_pair_product_issued=None, opposite_pair_product_issued=None)
    a = event["anchor_id"]
    if event["served_anchor"] and new and a:
        pa, pn = signed_product(rows, a), signed_product(rows, new)
        result["anchor_residual_products_equal_issued"] = count((pa == pn) & present)
        result["anchor_residual_products_opposite_issued"] = count((pa == -pn) & present)
        result["anchor_residual_collinear_on_all_issued"] = bool(count(present) and (np.all(pa[present] == pn[present]) or np.all(pa[present] == -pn[present])))
    else:
        result.update(anchor_residual_products_equal_issued=None, anchor_residual_products_opposite_issued=None,
                      anchor_residual_collinear_on_all_issued=None)
    return result


def attribution(rows, records, primary_nats):
    blocks = list(map(int, np.unique(rows.block)))
    months = {b: str(rows.month[rows.block == b][0]) for b in blocks}
    first, last = blocks[0], blocks[-1]+1
    issues = {int(r["block"]): r for r in records if r["kind"] == "issue" and int(r["block"]) in months}
    if set(months) != set(issues):
        raise ValueError("missing scored issue metadata")
    anchor = int(issues[first]["arms"]["protected"]["anchor_id"])
    fixed = int(issues[first]["arms"]["fixed"]["incumbent_id"])
    assert np.allclose(rows.p["anchor"], forecast(rows, 0, anchor), rtol=0, atol=2e-15)
    assert np.allclose(rows.p["fixed"], forecast(rows, anchor, fixed), rtol=0, atol=2e-15)
    analysis = {}
    for arm in GATES:
        protected = arm == "protected"
        start_slot, base_term = (0, anchor) if protected else (anchor, 0)
        cache = {}
        def get(entry):
            if entry not in cache:
                cache[entry] = forecast(rows, base_term, entry)
            return cache[entry]
        reviews, installs = [], []
        for rec in records:
            release = (rec.get("release") or {}).get(arm)
            if not release or not release.get("review"):
                continue
            review = dict(release["review"])
            origin = int(review["block_id"])
            mask = rows.block == origin
            valid = mask & (rows.y >= 0)
            assert mask.any() and np.allclose(rows.p[arm][mask], get(review["incumbent_id"])[mask], rtol=0, atol=2e-15)
            assert np.allclose(rows.shadow[arm][mask], get(review["nominee_id"])[mask], rtol=0, atol=2e-15)
            gain = total(losses(rows.p[arm][valid], rows.y[valid])-losses(rows.shadow[arm][valid], rows.y[valid]))
            assert abs(gain-review["gain"]) < 1e-7 and count(valid) == review["valid_count"]
            assert review["qualified"] == bool(count(valid) and review["gain"] >= review["threshold"])
            assert review["installed"] == bool(review["qualified"] and not review["terminal"])
            review.update(anchor_id=anchor, served_anchor=protected, validation_month=months[origin], release_record_block=int(rec["block"]),
                          release_month=None if review["terminal"] else rec.get("month"),
                          terminal_qualification_without_exposure=bool(review["terminal"] and review["qualified"]),
                          gain_recomputed_nats=gain)
            reviews.append(review)
            if review["installed"]:
                eff = int(review["effective_issue_id"])
                assert eff in issues and int(issues[eff]["arms"][arm]["incumbent_id"]) == review["nominee_id"]
                installs.append(dict(review, effective_month=months[eff]))
        for index, e in enumerate(installs):
            stop = installs[index+1]["effective_issue_id"] if index+1 < len(installs) else last
            e["until_next_change"] = followup(rows, e, stop, get)
            e["through_horizon"] = followup(rows, e, last, get)
        timeline = []
        previous = start_slot
        for b in blocks:
            meta = issues[b]["arms"][arm]
            ent = int(meta["incumbent_id"])
            assert int(meta["anchor_id"]) == anchor
            mask = rows.block == b
            assert np.allclose(rows.p[arm][mask], get(ent)[mask], rtol=0, atol=2e-15)
            installed = any(e["effective_issue_id"] == b for e in installs)
            assert (ent != previous) == installed
            timeline.append(dict(block=b, month=months[b], anchor_id=anchor, incumbent_id=ent, nominee_id=meta["nominee_id"],
                                 pending_review_block=meta["pending_review_block"], installed=installed,
                                 active_terms=int(base_term!=0)+int(ent!=0)))
            previous = ent
        totals = dict(scored_issues=len(blocks), no_change_months=[r["month"] for r in timeline if not r["installed"]],
                      reviews=len(reviews), installations=len(installs), qualified=sum(r["qualified"] for r in reviews),
                      failed_reviews=sum(not r["qualified"] for r in reviews),
                      zero_valid_reviews=sum(r["valid_count"] == 0 for r in reviews),
                      terminal_reviews=sum(r["terminal"] for r in reviews),
                      terminal_qualified_uninstalled=sum(r["terminal_qualification_without_exposure"] for r in reviews),
                      zero_exposure_installations=sum(not e["through_horizon"]["valid"] for e in installs),
                      redundant_on_all_valid_suffix_hours=sum(e["through_horizon"]["valid"]>0 and not e["through_horizon"]["distinct_valid_forecasts"] for e in installs),
                      materially_redundant_on_served_interval=sum(e["until_next_change"]["valid"]>0 and not e["until_next_change"]["materially_changed_valid"] for e in installs),
                      unfavorable_on_served_interval=sum(e["until_next_change"]["new_minus_old_nats"]>0 for e in installs),
                      zero_loss_on_served_interval=sum(e["until_next_change"]["new_minus_old_nats"]==0 for e in installs),
                      never_recouped_on_served_interval=sum(e["until_next_change"]["first_negative_cumulative_month"] is None for e in installs))
        suffix = total(e["through_horizon"]["new_minus_old_nats"] for e in installs)
        observed = effect(rows, rows.p[arm], rows.p["anchor"], np.ones(len(rows.y), dtype=bool))["new_minus_old_nats"]
        assert abs(suffix-observed) < 1e-7
        analysis[arm] = dict(anchor_id=anchor, initial_slot_id=start_slot, reviews=reviews, installations=installs,
                             timeline=timeline, summary=totals, suffix_nats_vs_anchor=suffix, observed_nats_vs_anchor=observed)
    differential = analysis["protected"]["suffix_nats_vs_anchor"]-analysis["repair"]["suffix_nats_vs_anchor"]
    growth = analysis["protected"]["installations"]
    eff = growth[0]["effective_issue_id"] if growth else last
    equivalent = np.abs(rows.p["protected"]-rows.p["repair"]) <= 1e-12
    prefix_n = next((i for i,x in enumerate(equivalent) if not x), len(equivalent))
    identity = dict(anchor_id=anchor, protected_suffix_nats=analysis["protected"]["suffix_nats_vs_anchor"],
                    repair_suffix_nats=analysis["repair"]["suffix_nats_vs_anchor"], suffix_contribution_nats=differential,
                    observed_protected_minus_repair_nats=primary_nats, discrepancy_nats=differential-primary_nats,
                    materially_equal_prefix_intended=prefix_n, materially_equal_prefix_settled=count(rows.y[:prefix_n]>=0))
    assert abs(identity["discrepancy_nats"]) < 1e-7
    waiting = dict(anchor_id=anchor, commissioned_residual_id=fixed, first_installed_residual_id=growth[0]["nominee_id"] if growth else None,
                   first_effective_month=months.get(eff), matched_first_install=(fixed==growth[0]["nominee_id"]) if growth else None,
                   fixed_minus_protected_before_first_fill=effect(rows, rows.p["fixed"], rows.p["protected"], rows.block<eff),
                   fixed_minus_protected_since_first_fill=effect(rows, rows.p["fixed"], rows.p["protected"], rows.block>=eff))
    if growth:
        actual = growth[0]["nominee_id"]
        counterfactual = forecast(rows, anchor, actual)
        waiting["first_installed_residual_if_commissioned_minus_anchor_pre_install"]=effect(rows,counterfactual,rows.p["anchor"],rows.block<eff)
        waiting["first_installed_residual_if_commissioned_minus_protected_full_window"]=effect(rows,counterfactual,rows.p["protected"],np.ones(len(rows.y),dtype=bool))
    return dict(by_arm=analysis, primary_identity=identity, fixed_warm_contender=waiting)


def run(directory):
    panel_path, issue_path = directory/"panels.csv.gz", directory/"issues.jsonl.gz"
    raw = read_rows(panel_path)
    issued = defaultdict(list)
    with gzip.open(issue_path, "rt") as source:
        for line in source:
            rec = json.loads(line)
            issued[rec["clock"]].append(rec)
    result = dict(analysis="Spokane 2017–2024, mixed-resolution hours withheld",
                  source_amendment_sha256="7687b478964b6584a570e86722a11ae8502a6aa032fecdd9e6151cab33542abb",
                  joint_supplemental_lock_sha256="6b5003256f53475588ae26c5ee3c0d6681f005917128975b120658b837a96c6f",
                  original_registered_analysis=dict(status="unavailable", applies_to="All clocks, arms, target months, years and total",
                      failed_source_receipt_sha256="2bcbf6dfaaa7ea041f916d15ff1435536af69b7add5ab92f363e8a8248babdcc"),
                  arms=ARMS, thresholds=THRESHOLDS, phase="scored",
                  input_sha256={p.name: digest(p) for p in (panel_path, issue_path)}, clocks={})
    for clock, rows in raw.items():
        overall = summary(rows, np.ones(len(rows.block), dtype=bool))
        months = {str(m): summary(rows, rows.month == m) for m in np.unique(rows.month)}
        years = {str(year): summary(rows, np.array([t.year == year for t in rows.stamps]))
                 for year in sorted({t.year for t in rows.stamps})}
        att = attribution(rows, issued[clock], overall["comparisons"]["protected_minus_repair"]["paired_nats"])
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

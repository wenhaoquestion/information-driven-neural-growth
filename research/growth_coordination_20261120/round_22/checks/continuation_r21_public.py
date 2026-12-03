"""Frozen three-issue continuations of the eight original R21 delayed public split reviews.

Run with Python 3.12 and NumPy. Reads issued functions, bases and original assessments.
"""
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from itertools import chain
from pathlib import Path
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
R21 = HERE.parents[1] / "round_21"
EVAL = R21 / "evaluation"
GRID = np.array([-1.5, -1, -.5, -.25, -.125, 0., .125, .25, .5, 1, 1.5])
PAIRS = {"split_vs_parent": ("P", "T"), "parent_vs_incumbent": ("I", "P"),
         "split_vs_incumbent": ("I", "T"), "closure_vs_incumbent": ("I", "action")}


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def array_hash(values, dtype):
    return hashlib.sha256(values.astype(dtype).tobytes()).hexdigest()


def records(path):
    with gzip.open(path, "rt", newline="") as stream:
        if path.name.endswith(".jsonl.gz"):
            yield from map(json.loads, stream)
        else:
            yield from csv.DictReader(stream)


def primary(r):
    return (r["scenario"], r["clock"]) == ("permanent", "delayed")


def features(t):
    dt = datetime.fromisoformat(t)
    day = dt.weekday()
    return [dt.hour >= j for j in range(1, 24)] + [day < 5, day == 5, day == 6]


def audit(t):
    return hashlib.sha256(("R21-west-audit|" + t[:10]).encode()).digest()[0] < 64


def project(tree, m, bits):
    def indices(node):
        if node[0] == 0:
            return node[1]
        return np.where(bits[:, node[1]], indices(node[3]), indices(node[2]))

    b = np.broadcast_to(GRID[indices(tree)], m.shape)
    result = m.copy()
    changed = b != 0
    num = m[changed] * np.exp(b[changed])
    result[changed] = num / ((1. - m[changed]) + num)
    return result.clip(np.nextafter(0., 1.), np.nextafter(1., 0.))


def suffix(start, stop, terminal):
    return [] if terminal else list(range(start, min(start + 3, stop)))


def fixture():
    assert [suffix(k, 4, False) for k in (0, 2, 3, 4)] == [[0, 1, 2], [2, 3], [3], []]
    assert suffix(2, 4, True) == []
    m = np.array([.2, .4, .7])
    b = np.array([[0, 0], [1, 0], [1, 1]])
    tree = [1, 0, [0, 5], [1, 1, [0, 0], [0, 10]]]
    p = project(tree, m, b)
    assert p[0] == m[0] and p[1] < m[1] and p[2] > m[2]
    return {"terminal_zero_and_truncated_suffix": True, "nested_routing": True}


def reviews():
    proposals, closes, issued, closure_events = {}, {}, {}, {}
    for e in records(EVAL / "issues.jsonl.gz"):
        if not primary(e):
            continue
        t = e["block"]
        if e["kind"] == "issue" and t >= 48:
            arm = e["arms"]["a_support"]
            issued[t] = arm["tree"]
            rank = arm["ranking"]
            if rank and rank["strict"] and rank["edit"] == "split":
                assert rank["history_block_ids"] == list(range(t - 5, t - 1))
                proposals[t] = {"I": rank["incumbent_tree"], "P": rank["parent_tree"], "T": rank["winner_tree"]}
        if e["due"] is None or e["due"] < 48:
            continue
        rev = e["release"]["a_support"]["review"]
        if rev:
            closes[rev["origin"]] = rev
            closure_events[rev["origin"]] = (t, e["kind"])
    assert sorted(issued) == list(range(48, 96))
    rows = []
    for origin, trees in proposals.items():
        rev = closes[origin]
        start = rev["block_id"] + 2
        panel_ids = suffix(start, 96, rev["terminal"])
        action = "T" if rev["installed"] else "I"
        assert (rev["reason"] == "upper") == rev["qualified"]
        assert rev["installed"] == (rev["qualified"] and not rev["terminal"])
        if panel_ids:
            assert closure_events[origin] == (start, "issue") and issued[start] == trees[action]
        if rev["installed"]:
            assert start == rev["effective_issue_id"]
        rows.append(dict(origin=origin, closure_release_origin=rev["block_id"], reason=rev["reason"],
                         terminal=rev["terminal"], effective_if_nonterminal=start, installed=rev["installed"],
                         decision=action, trees=trees, panel_ids=panel_ids))
    assert len(rows) == 8
    return rows, issued


def selected_panels(needed):
    commits = {int(r["origin"]): r for r in records(EVAL / "commitments.jsonl.gz")
               if primary(r) and r["kind"] == "issue" and int(r["origin"]) in needed}
    base_rows = defaultdict(list)
    issued_rows = defaultdict(list)
    for name, groups, key in [("bases.csv.gz", base_rows, "m"), ("panels.csv.gz", issued_rows, "m_a_support")]:
        for row in records(EVAL / name):
            if primary(row) and int(row["block"]) in needed:
                groups[int(row["block"])].append((row["timestamp"], float(row[key])))
    assessment = {r["timestamp"]: int(r["west"]) if r["west"] else -1
                  for r in records(EVAL / "source/assessment.csv.gz")}
    panels = {}
    for t in needed:
        timestamps, m = zip(*base_rows[t])
        target_times, issued = zip(*issued_rows[t])
        assert timestamps == target_times and len(set(timestamps)) == len(timestamps)
        m, issued, x = np.array(m), np.array(issued), np.array([features(v) for v in timestamps], bool)
        c = commits[t]
        assert array_hash(m, ">f8") == c["original_m_sha256"]
        assert array_hash(x, "i1") == c["features_sha256"]
        assert array_hash(issued, ">f8") == c["arm_m_sha256"]["a_support"]
        panels[t] = (timestamps, m, x, issued, np.array([assessment[v] for v in timestamps]),
                     np.array([audit(v) for v in timestamps]))
    return panels


def score(y, on_audit, values):
    valid = on_audit & (y >= 0)
    obs = y[valid]
    p = {k: v[valid] for k, v in values.items()}
    loss = {k: np.where(obs == 1, -np.log(p[k]), -np.log1p(-p[k])) for k in ("I", "P", "T")}
    chosen = next(k for k in ("I", "T") if values[k] is values["action"])
    loss["action"] = loss[chosen]
    result = dict(hours=len(y), audit_hours=int(on_audit.sum()), known=len(obs), busy=int(obs.sum()),
                  quiet=int((obs == 0).sum()), missing=int((on_audit & (y < 0)).sum()))
    for k, l in loss.items():
        result["loss_" + k] = math.fsum(l)
    for name, (a, b) in PAIRS.items():
        d = loss[a] - loss[b]
        result[name] = math.fsum(d)
        for label, group in (("busy", obs == 1), ("quiet", obs == 0), ("raised", p[b] > p[a]),
                             ("lowered", p[b] < p[a]), ("unchanged", p[b] == p[a])):
            result[name + "_" + label] = math.fsum(d[group])
            if label in ("raised", "lowered", "unchanged"):
                result[name + "_" + label + "_n"] = int(group.sum())
    assert abs(result["split_vs_parent"] + result["parent_vs_incumbent"] - result["split_vs_incumbent"]) < 1e-11
    return result


def tally(records):
    return {k: sum(row[k] for row in records) for k in records[0]} if records else {}


def run():
    started = perf_counter()
    ex = json.loads((EVAL / "execution_receipt.json").read_text())
    coverage = json.loads((EVAL / "source/coverage.json").read_text())
    names = ["bases.csv.gz", "panels.csv.gz", "issues.jsonl.gz", "commitments.jsonl.gz", "split_service.csv.gz"]
    hashes = {name: file_hash(EVAL / name) for name in names}
    assert all(ex["sha256"][k] == v for k, v in hashes.items())
    hashes["source/assessment.csv.gz"] = file_hash(EVAL / "source/assessment.csv.gz")
    assert hashes["source/assessment.csv.gz"] == coverage["files"]["assessment.csv.gz"]["sha256"]
    reviews_list, issued = reviews()
    needed = set(chain.from_iterable(r["panel_ids"] for r in reviews_list))
    panels = selected_panels(needed)
    first_service = defaultdict(list)
    for s in records(EVAL / "split_service.csv.gz"):
        if primary(s) and s["arm"] == "a_support" and s["source"] == "confirmed":
            first_service[int(s["origin"]), int(s["block"])].append((s["timestamp"],float(s["m_tree"]),float(s["m_parent"])))
    # Independent first-service held-out calculations from Round 21's original split review audit.
    prior_file = R21 / "checks/heldout_parent_public.json"
    prior = json.loads(prior_file.read_text())
    recorded = {r["origin"]: r for r in prior["reviews"] if primary(r) and r["arm"] == "a_support"}
    assert set(recorded) == {r["origin"] for r in reviews_list}
    hour_visits = 0
    for r in reviews_list:
        checked = recorded[r["origin"]]
        assert (r["reason"], r["installed"]) == (checked["reason"], checked["installed"])
        r["panels"] = []
        for h, t in enumerate(r["panel_ids"], 1):
            times, m, bits, actual, y, mask = panels[t]
            values = {s: project(tree, m, bits) for s, tree in r["trees"].items()}
            values["action"] = values[r["decision"]]
            matches = np.array_equal(actual, values["action"])
            if h == 1:
                assert matches
                if r["installed"]:
                    st, st_t, st_p = zip(*first_service[r["origin"], t])
                    assert st == times and np.array_equal(st_t, values["T"]) and np.array_equal(st_p, values["P"])
            row = score(y, mask, values)
            if h == 1 and r["installed"]:
                for a, b in [("split_vs_parent", "shape"), ("split_vs_parent_busy", "shape_high"), ("split_vs_parent_quiet", "shape_low")]:
                    assert math.isclose(row[a], checked["service"]["held"][b], abs_tol=1e-11)
            r["panels"].append(dict(horizon=h, block=t, month=times[0][:7], actual_equals_frozen_action=matches,
                                    actual_tree_equals_frozen_action=issued[t] == r["trees"][r["decision"]], scores=row))
            hour_visits += len(m)
    groups = {}
    for key, group in (("all", reviews_list), ("installed", [r for r in reviews_list if r["installed"]]),
                       ("rejected", [r for r in reviews_list if not r["installed"]])):
        rows = [p for r in group for p in r["panels"]]
        counts = Counter(p["block"] for p in rows)
        unique = [panels[t] for t in counts]
        times = set(chain.from_iterable(p[0] for p in unique))
        assert len(times) == sum(len(p[0]) for p in unique)
        groups[key] = dict(reviews=len(group), closure_reasons=dict(Counter(r["reason"] for r in group)),
            available_horizons=dict(Counter(len(r["panel_ids"]) for r in group)), horizon_visits=len(rows),
            unique_months=len(counts), unique_hours=len(times),
            unique_audit_hours=sum(int(p[5].sum()) for p in unique),
            unique_held_known=sum(int((p[5] & (p[4]>=0)).sum()) for p in unique),
            unique_held_busy=sum(int((p[5] & (p[4]==1)).sum()) for p in unique),
            unique_held_quiet=sum(int((p[5] & (p[4]==0)).sum()) for p in unique),
            unique_held_missing=sum(int((p[5] & (p[4]<0)).sum()) for p in unique),
            calendar_month_multiplicity={panels[t][0][0][:7]: n for t,n in sorted(counts.items())},
            frozen_action_differs_from_issued=sum(not p["actual_equals_frozen_action"] for p in rows),
            all_horizons=tally([p["scores"] for p in rows]),
            by_horizon={h:tally([p["scores"] for p in rows if p["horizon"] == h]) for h in (1,2,3)})
    out = dict(scope="R21 permanent/delayed A-support only, original ln(10) stops", fixture=fixture(),
               inputs_sha256=hashes, prior_heldout_check_sha256=file_hash(prior_file),
               protocol_sha256=file_hash(HERE / "continuation_protocol.md"), script_sha256=file_hash(Path(__file__)),
               first_issue_issued_checks=len(reviews_list), first_service_tree_and_parent_exact_checks=len(first_service),
               groups=groups, reviews=reviews_list, cost=dict(commissioning=0, fits=0, searches=0,
                   three_frozen_functions_hour_visits=3*hour_visits,
                   three_heldout_function_losses=3*groups["all"]["all_horizons"]["known"],
                   decision_function_reused=True, wall_seconds=perf_counter()-started))
    (HERE / "continuation_r21_public.json").write_text(json.dumps(out, indent=2, allow_nan=False)+"\n")
    for k,v in groups.items():
        s = v["all_horizons"]
        print(k, v["reviews"], v["unique_held_known"], [(h, round(v["by_horizon"][h]["split_vs_parent"],4)) for h in (1,2,3)],
              *(round(s[x],4) for x in PAIRS))
    return out


if __name__ == "__main__":
    run()

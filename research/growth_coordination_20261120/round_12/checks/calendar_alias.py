"""Identify correction equivalence and score witnessed alternatives on sealed Seattle panels."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
sys.path.insert(0, str(EVAL))
from calendar_base import PREDICATES, calendar_panel, month_index
from source.issue_grid import _bits, iter_calendar


ARMS = ("permanent", "replaceable")
DECAY = 2**(-0.25)
TOL = 1e-9


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def histogram(sizes):
    return dict(sorted(Counter(map(int, sizes)).items()))


def correction_twice(z, entry):
    if entry is None:
        return np.zeros(len(z), dtype=np.int8)
    i, j, d = entry
    return int(2*d) * z[:, i] * z[:, j]


def subset_sizes(months):
    # k is a threshold in 2..12. Its constant positive and constant negative
    # profiles merge because both coefficient signs are in the dictionary.
    groups = [b-a for a, b in zip(months, months[1:])]
    groups.append(months[0]-1 + 12-months[-1])
    result = Counter({1: 277})
    for g in groups:
        if g:
            result[g] += 104
    return dict(sorted(result.items()))


def geometry(entries):
    classes = {}
    summary = {}
    alternate_calendar = defaultdict(list)
    for stamp, bits in iter_calendar(2025, 2026):
        alternate_calendar[stamp.month].append((stamp.isoformat(), bits))
    for month in range(1, 13):
        panel = calendar_panel(month_index(2025, month))
        independent = alternate_calendar[month]
        assert [s.isoformat() for s in panel.stamps] == [r[0] for r in independent]
        assert np.array_equal(panel.bits, [r[1] for r in independent])
        z = np.unique(2*panel.bits-1, axis=0)
        assert len(z) == 72
        signatures = np.array([correction_twice(z, e) for e in entries])
        _, groups, counts = np.unique(signatures, axis=0, return_inverse=True, return_counts=True)
        classes[month] = groups.ravel()
        summary[month] = dict(intended=len(panel.stamps), distinct_states=len(z),
                              classes=len(counts), size_histogram=histogram(counts))
    by_mask = {0: np.zeros(len(entries), dtype=int)}
    totals, examples = Counter(), {}
    for mask in range(1, 4096):
        month = mask.bit_length()
        parent = mask ^ (1 << (month-1))
        # Collision-free two-field keys. Renumber after every refinement.
        keys = by_mask[parent]*381 + classes[month]
        _, groups, sizes = np.unique(keys, return_inverse=True, return_counts=True)
        by_mask[mask] = groups
        months = [m for m in range(1,13) if mask & (1 << (m-1))]
        assert histogram(sizes) == subset_sizes(months)
        totals[len(sizes)] += 1
        if months in ([1, 12], [1, 2], [1, 6], list(range(1, 13))):
            examples[",".join(map(str,months))] = histogram(sizes)
    return classes, dict(months=summary, subset_count=4095, number_of_classes_distribution=dict(totals),
                         example_month_subsets=examples, full_year_classes=int(by_mask[4095].max()+1))


class Block:
    def __init__(self, values):
        stamps = [datetime.fromisoformat(r["timestamp"]) for r in values]
        self.month = stamps[0].month
        self.stamps = [s.isoformat() for s in stamps]
        self.z = 2*np.asarray([_bits(s) for s in stamps], dtype=np.int8)-1
        self.y = np.array([int(r["y"]) if r["y"] else -1 for r in values])
        self.valid = self.y >= 0
        self.q = np.array([float(r["p_base"]) for r in values])
        assert np.all((self.q > 0) & (self.q < 1))
        self.eta = np.log(self.q)-np.log1p(-self.q)
        self.served = {a: np.array([float(r["p_"+a]) for r in values]) for a in ARMS}
        self.shadow = {a: np.array([float(r["shadow_"+a]) if r["shadow_"+a] else np.nan
                                    for r in values]) for a in ARMS}
        assert len(set(self.stamps)) == len(values)
        self.loss_cache = {}

    def offsets(self, entry):
        return correction_twice(self.z, entry) / 2.

    def probabilities(self, entry):
        return 1/(1+np.exp(-self.eta-self.offsets(entry)))

    def loss(self, eid, entries):
        if eid not in self.loss_cache:
            z = (1-2*self.y[self.valid])*(self.eta+self.offsets(entries[eid]))[self.valid]
            self.loss_cache[eid] = float(np.logaddexp(0., z).sum())
        return self.loss_cache[eid]


def load_panels(path):
    result = defaultdict(dict)
    with gzip.open(path, "rt") as f:
        group = None
        values = []
        for row in csv.DictReader(f):
            key = row["clock"], int(row["block"])
            if group != key:
                if group:
                    result[group[0]][group[1]] = Block(values)
                group = key
                values = []
            values.append(row)
        result[group[0]][group[1]] = Block(values)
    for clock in result:
        assert set(result[clock]) == set(range(108))
        for t in range(96, 108):
            stamps = calendar_panel(month_index(2025, t-95)).stamps
            assert result[clock][t].stamps == [s.isoformat() for s in stamps]
    return result


def future(ids, choice, blocks, entries):
    delta = {}
    for a in ids:
        different = valid_different = 0
        gap = 0.
        monthly = []
        for b in blocks:
            unequal = b.offsets(entries[a]) != b.offsets(entries[choice])
            different += int(unequal.sum())
            valid_different += int((unequal & b.valid).sum())
            step = b.loss(a, entries) - b.loss(choice, entries)
            gap += step
            monthly.append([b.month, int(unequal.sum()), int((unequal & b.valid).sum()), step])
        delta[int(a)] = dict(different_issued=different, different_settled=valid_different,
                             alternative_minus_nominee_nats=gap, month_issued_settled_delta=monthly)
    gaps = [v["alternative_minus_nominee_nats"] for v in delta.values()]
    return dict(months=[b.month for b in blocks], issued=sum(len(b.q) for b in blocks),
                settled=sum(int(b.valid.sum()) for b in blocks), alternatives=delta,
                changed_predictions=sum(v["different_issued"] > 0 for v in delta.values()),
                better=sum(v < -TOL for v in gaps), tied=sum(abs(v) <= TOL for v in gaps),
                worse=sum(v > TOL for v in gaps), min_nats=min(gaps, default=None), max_nats=max(gaps, default=None))


def reviews(clock, issues, panels, classes, entries):
    issues_by_t = {r["block"]:r for r in issues if r["kind"] == "issue"}
    maximum_prior_error = maximum_gain_error = maximum_p_error = 0.
    results = []
    for arm in ARMS:
        items = []
        for r in issues:
            close = (r["release"][arm] or {}).get("review")
            if close:
                items.append((r, close))
        served_starts = [r["block"] for r, close in items if close["installed"]]
        for r, close in items:
            t, winner, incumbent = [close[k] for k in ("block_id","nominee_id","incumbent_id")]
            b = panels[t]
            issue = issues_by_t[t]
            recorded = issue["arms"][arm]
            assert recorded["nominee_id"] == winner and recorded["incumbent_id"] == incumbent
            ids = [int(i) for i in np.flatnonzero(classes[b.month] == classes[b.month][winner])]
            eligible_states = np.unique(b.z[b.valid], axis=0)
            target = correction_twice(eligible_states, entries[winner])
            settled_ids = [i for i,e in enumerate(entries)
                           if np.array_equal(target, correction_twice(eligible_states,e))]
            assert set(ids) <= set(settled_ids)
            historic = {}
            for a in ids:
                score = 0.
                for k in range(issue["due"] + 1):
                    prior = panels[k]
                    score = score*DECAY + (prior.loss(0,entries)-prior.loss(a,entries))
                historic[a] = score
                prob_err = float(np.abs(b.probabilities(entries[a])-b.shadow[arm]).max())
                gain_err = abs(b.loss(incumbent,entries)-b.loss(a,entries)-close["gain"])
                assert prob_err <= 2e-14 and gain_err <= 1e-9
                maximum_p_error = max(maximum_p_error, prob_err)
                maximum_gain_error = max(maximum_gain_error, gain_err)
            max_prior_gap = abs(historic[winner]-recorded["nominee_score"])
            assert max_prior_gap < 1e-8 and max(historic.values())-historic[winner] < 1e-8
            maximum_prior_error = max(maximum_prior_error, max_prior_gap)
            others = [a for a in ids if a != winner]
            margins = [historic[winner]-historic[a] for a in others]
            details = dict(clock=clock,arm=arm,nomination_month=b.month,nominee_id=winner,
                           nominee=entries[winner],incumbent_id=incumbent,all_class_ids=ids,
                           settled_class_ids=settled_ids,valid_count=int(b.valid.sum()),
                           prior_score_by_id=historic,closest_prior_score_margin=min(margins,default=None),
                           prior_ties_at_12_decimals=sum(round(historic[a],12)==round(historic[winner],12) for a in others),
                           validation_gain_nats=close["gain"],approved=close["qualified"],
                           installed=close["installed"],terminal=close["terminal"])
            if not close["terminal"]:
                start = r["block"]
                assert start-t == {"prompt":1,"delayed":2}[clock]
                details["next_issue"] = future(others,winner,[panels[start]],entries)
                if close["installed"]:
                    end = min((b for b in served_starts if b>start),default=108)
                    serving = [panels[k] for k in range(start,end)]
                    for held in serving:
                        err = float(np.abs(held.served[arm]-held.probabilities(entries[winner])).max())
                        assert err < 2e-14
                        maximum_p_error = max(maximum_p_error,err)
                    details["actually_served"] = future(others,winner,serving,entries)
            results.append(details)
    return dict(reviews=results, largest_archived_probability_error=maximum_p_error,
                largest_confirmed_gain_error=maximum_gain_error, largest_historical_score_error=maximum_prior_error)


def main():
    lock = json.loads((HERE/"calendar_alias_lock.json").read_text())
    assert digest(HERE/"calendar_alias_protocol.md") == lock["sha256"]["checks/calendar_alias_protocol.md"]
    seal = json.loads((EVAL/"execution_receipt.json").read_text())
    paths = ["panels.csv.gz","issues.jsonl.gz","domain.json"]
    for name in paths:
        assert digest(EVAL/name) == seal["sha256"][name]
    domain = json.loads((EVAL/"domain.json").read_text())
    assert domain["predicates"] == list(PREDICATES)
    entries = domain["entries"]
    assert len(entries)==1421 and entries[0] is None
    classes, grid = geometry(entries)
    panels = load_panels(EVAL/"panels.csv.gz")
    with gzip.open(EVAL/"issues.jsonl.gz", "rt") as f:
        issues = [json.loads(line) for line in f]
    output = dict(protocol_sha256=digest(HERE/"calendar_alias_protocol.md"), analysis_sha256=digest(Path(__file__)),
                  input_sha256={n:seal["sha256"][n] for n in paths}, geometry=grid, by_clock={})
    for c, blocks in panels.items():
        output["by_clock"][c] = reviews(c,[r for r in issues if r["clock"] == c],blocks,classes,entries)
    (HERE/"calendar_alias_results.json").write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print("PASS",grid["subset_count"],grid["full_year_classes"],
          {k:len(v["reviews"]) for k,v in output["by_clock"].items()})


if __name__ == "__main__":
    main()

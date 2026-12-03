"""Audit a frozen public flat path and four counterfactual nomination libraries."""
import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
import gzip
import hashlib
from itertools import combinations, groupby, product
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "evaluation"
AXES = (range(23), range(23, 26), (26,))
PAIRS = sorted(p for a, b in combinations(AXES, 2) for p in product(a, b))
TRIPLES = list(product(*AXES))
ENTRIES = [None, *(list(term) + [d] for term in PAIRS + TRIPLES for d in (-1., -.5, .5, 1.))]
FLAT = (0, *range(1 + 4 * len(PAIRS), len(ENTRIES)))
CLOCKS = {"delayed": 2, "prompt": 1}
ARMS = ("flat", "parent", "shifted", "ranked")
TARGET = range(96, 108)
CELL = np.arange(144)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def signs():
    hour = CELL // 6
    day = (CELL // 2) % 3
    north = CELL % 2 == 0
    bits = np.column_stack([*(hour >= h for h in range(1, 24)), *(day == d for d in range(3)), north])
    return 2 * bits.astype(np.int8) - 1


def shifts():
    z = signs()
    out = np.zeros((144, len(ENTRIES)))
    for j, entry in enumerate(ENTRIES[1:], 1):
        out[:, j] = np.prod(z[:, entry[:-1]], axis=1) * entry[-1]
    return out


SHIFT = shifts()


def libraries(anchor, ranked):
    def family(p):
        if not p:
            return (0,)
        return (0, *(j for j in FLAT[1:] if set(p).issubset(ENTRIES[j][:-1])))
    parent = ENTRIES[anchor][:-1] if anchor else ()
    warm = ENTRIES[ranked][:-1] if ranked else ()
    shift = {v: group[(i + 1) % len(group)] for group in AXES for i, v in enumerate(group)}
    rotated = tuple(sorted(shift[v] for v in parent))
    return {"flat": FLAT, "parent": family(parent), "shifted": family(rotated), "ranked": family(warm)}


@dataclass
class Panel:
    q: np.ndarray
    counts: np.ndarray  # cell by (zero, one, missing)
    flat: np.ndarray
    shadow: np.ndarray | None
    key_hash: str = ""

    def eta(self, anchor, ids):
        base = np.log(self.q) - np.log1p(-self.q) + SHIFT[:, anchor]
        return base[:, None] + SHIFT[:, ids]

    def history_loss(self, anchor):
        eta = self.eta(anchor, FLAT)
        weights = self.counts
        return (np.logaddexp(0, eta) * weights[:, :1] +
                np.logaddexp(0, -eta) * weights[:, 1:2]).sum(axis=0)


def choose(losses, family, incumbent):
    ids = sorted(set(family) | {incumbent})
    rounded = np.round([losses[j] for j in ids], 10)
    best = int(np.argmin(rounded))
    raw_winner = ids[best]
    strict = rounded[best] < rounded[ids.index(incumbent)]
    chosen = raw_winner if strict else incumbent
    return dict(chosen=chosen, canonical=raw_winner, strict=bool(strict), eligibility=len(ids),
                family_size=len(family), incumbent_in_family=incumbent in family,
                ties_at_min=int(np.sum(rounded == rounded[best])),
                rounded_selected=float(np.round(losses[chosen], 10)), selected_loss=float(losses[chosen]))


def paired(panel, anchor, flat, other, cells):
    # Negative log likelihood evaluated under both completions of each shared label.
    e = panel.eta(anchor, [flat, other])[cells]
    d0 = np.logaddexp(0, e[:, 0]) - np.logaddexp(0, e[:, 1])
    d1 = np.logaddexp(0, -e[:, 0]) - np.logaddexp(0, -e[:, 1])
    n0, n1, miss = panel.counts[cells].T
    settled = int((n0+n1).sum())
    observed = math.fsum(n0*d0 + n1*d1)
    changed = SHIFT[cells, flat] != SHIFT[cells, other]
    return dict(issued=int((n0+n1+miss).sum()), valid=settled, positive=int(n1.sum()), missing=int(miss.sum()),
                changed_issued=int((n0+n1+miss)[changed].sum()), changed_valid=int((n0+n1)[changed].sum()),
                observed=observed if settled else None, sum_known=observed,
                lower=observed + math.fsum(miss*np.minimum(d0,d1)),
                upper=observed + math.fsum(miss*np.maximum(d0,d1)))


def aliases(family, candidate, counts):
    if candidate in family:
        return []
    occupied = counts.sum(axis=1) > 0
    return [j for j in family if np.array_equal(SHIFT[occupied, j], SHIFT[occupied, candidate])]


def panel_from_rows(rows):
    q = np.full(144, np.nan)
    served = np.full(144, np.nan)
    shadow = np.full(144, np.nan)
    counts = np.zeros((144, 3), dtype=int)
    key = hashlib.sha256()
    prev = None
    for i, row in enumerate(rows):
        stamp = row["timestamp"]
        dt = datetime.fromisoformat(stamp)
        direction = row["direction"]
        assert direction == ("north", "south")[i % 2]
        if i % 2:
            assert prev == stamp
        else:
            assert prev is None or prev < stamp
        prev = stamp
        c = (3 * dt.hour + max(0, dt.weekday()-4)) * 2 + i % 2
        assert c == int(row["cell"])
        label = int(row["y"]) if row["y"] else 2
        assert label in (0, 1, 2)
        counts[c, label] += 1
        key.update(f"{stamp}|{direction}|{label}\n".encode())
        for field, array in (("p_base", q), ("p_flat", served), ("shadow_flat", shadow)):
            if row[field]:
                p = float(row[field])
                assert 0 < p < 1 and (np.isnan(array[c]) or array[c] == p)
                array[c] = p
    assert len(rows) % 2 == 0 and counts.sum() == len(rows)
    assert np.isfinite(q).all() and np.isfinite(served).all()
    assert np.isnan(shadow).all() or np.isfinite(shadow).all()
    return Panel(q, counts, served, shadow if np.isfinite(shadow).all() else None, key.hexdigest())


def sources():
    receipt_path = DATA / "execution_receipt.json"
    if not receipt_path.exists():
        raise SystemExit("Waiting for the completed public execution receipt.")
    receipt = json.loads(receipt_path.read_bytes())
    assert receipt["identical_passes"] == 3 and set(receipt["forecast_fingerprints"]) == set(CLOCKS)
    inputs = {n: receipt["sha256"][n] for n in
              ("panels.csv.gz", "issues.jsonl.gz", "domain.json", "commission.json", "neighbor_losses.csv.gz")}
    for name, expected in inputs.items():
        assert sha(DATA/name) == expected, name
    for name in ("protocol_lock", "implementation_lock"):
        f = name + ".json"
        assert sha(DATA/f) == receipt[name + "_sha256"]
        inputs[f] = sha(DATA/f)
    inputs["execution_receipt.json"] = sha(receipt_path)
    inputs["common_history.md"] = sha(HERE/"common_history.md")
    inputs["common_history_public_protocol.md"] = sha(HERE/"common_history_public_protocol.md")
    inputs["common_history_public.py"] = sha(Path(__file__))
    assert json.loads((DATA/"domain.json").read_bytes())["entries"] == ENTRIES
    cuts = json.loads((DATA/"commission.json").read_bytes())
    recs, numbers, panels = {}, {}, {}
    with gzip.open(DATA/"issues.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            if r["kind"] == "issue" and r["block"] in TARGET:
                k = (r["clock"], r["block"])
                assert k not in recs
                recs[k] = r
    with gzip.open(DATA/"neighbor_losses.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            if r["policy"] == "flat":
                states = numbers.setdefault((r["clock"], int(r["block"])), {})
                j = int(r["residual_id"])
                assert j not in states
                states[j] = float(r["loss_nats"])
    with gzip.open(DATA/"panels.csv.gz", "rt", newline="") as f:
        for k, group in groupby(csv.DictReader(f), lambda a:(a["clock"], int(a["block"]))):
            if k[1] >= min(TARGET) - 5:
                assert k not in panels
                panels[k] = panel_from_rows(list(group))
    for t in range(min(TARGET)-5,max(TARGET)+1):
        assert panels["delayed", t].key_hash == panels["prompt", t].key_hash
    assert len(recs) == 24
    return inputs, cuts, recs, numbers, panels


def summed(rows):
    if not rows:
        return {"opportunities": 0, "issued": 0, "valid": 0, "observed": None, "sum_known": 0., "lower": 0., "upper": 0.}
    total = {k: sum(b[k] for b in rows) for k in rows[0] if k != "observed"}
    return dict(opportunities=len(rows), observed=total["sum_known"] if total["valid"] else None, **total)


def clock_audit(clock, cut, recs, neighbors, panels):
    delay = CLOCKS[clock]
    a = cut["flat"]["anchor_id"]
    ranked = cut["flat"]["ranked_parent_id"]
    lib = libraries(a, ranked)
    for arm in ARMS:
        assert list(lib[arm]) == cut[arm]["eligible_residual_ids"]
    chronology = []
    cache = {}
    max_score_error = max_p_error = 0.
    states_checked = lookups = violations = native_opps = 0
    history_seconds = decision_seconds = score_seconds = 0.
    pending = None
    for t in TARGET:
        rec = recs[clock, t]
        if pending is not None and t == pending + delay:
            pending = None
        flat = rec["arms"]["flat"]
        incumbent = flat["incumbent_id"]
        assert rec["due"] == t-delay and flat["anchor_id"] == a and flat["ranked_parent_id"] == ranked
        p = panels[clock, t]
        base_eta = p.eta(a, [incumbent])[:, 0]
        served_error = float(np.max(np.abs(1 / (1 + np.exp(-base_eta)) - p.flat)))
        max_p_error = max(max_p_error, served_error)
        assert served_error < 3e-15
        row = dict(month=rec["month"], issue_block=t, released_through=rec["due"], incumbent=incumbent,
                   original_issue_hash=rec["panel_sha256"], paired_target_hash=p.key_hash,
                   issued=int(p.counts.sum()), target_valid=int(p.counts[:,:2].sum()))
        archive = flat["ranking"]
        assert (archive is None) == (pending is not None)
        if pending is not None:
            assert flat["pending_review_block"] == pending and p.shadow is None and (clock,t) not in neighbors
            chronology.append(dict(**row, opportunity=False, pending_from=pending))
            continue
        native_opps += 1
        tic = perf_counter()
        history = list(range(t-delay-3, t-delay+1))
        assert history == archive["history_block_ids"]
        for h in history:
            if h not in cache:
                cache[h] = panels[clock,h].history_loss(a)
        scores = dict(zip(FLAT, np.sum([cache[h] for h in history], axis=0), strict=True))
        historical_valid = sum(int(panels[clock,h].counts[:,:2].sum()) for h in history)
        assert archive["history_valid_rows"] == historical_valid and archive["incumbent_id"] == incumbent
        published = neighbors[clock,t]
        assert set(scores) == set(published) and len(scores) == archive["neighborhood_size"]
        max_score_error = max(max_score_error, max(abs(v-published[j]) for j,v in scores.items()))
        assert max_score_error < 2e-8
        history_seconds += perf_counter()-tic
        tic = perf_counter()
        choices = {k:choose(scores, family, incumbent) for k,family in lib.items()}
        for arm, family in lib.items():
            alternatives = [j for j in family if j != incumbent]
            best_alternative = min(alternatives, key=lambda j:(np.round(scores[j], 10),j), default=None)
            choices[arm]["best_different_family_id"] = best_alternative
            choices[arm]["best_different_minus_incumbent_nats"] = (
                float(scores[best_alternative] - scores[incumbent]) if best_alternative is not None else None)
        answer = choices["flat"]
        assert (answer["canonical"], answer["strict"]) == (archive["winner_id"], archive["strict"])
        assert flat["nominee_id"] == (answer["chosen"] if answer["strict"] else None)
        if answer["strict"]:
            pending = t
        assert flat["pending_review_block"] == pending
        decision_seconds += perf_counter()-tic
        tic = perf_counter()
        nominal = answer["chosen"]
        if answer["strict"]:
            original = p.shadow
            assert original is not None
            eta = p.eta(a, [nominal])[:, 0]
            error = float(np.max(abs(1 / (1 + np.exp(-eta)) - original)))
            assert error < 3e-15
            max_p_error = max(max_p_error, error)
        else:
            assert p.shadow is None
        direction = {"combined":CELL, "north":CELL[::2], "south":CELL[1::2]}
        metrics = {}
        for k in ARMS[1:]:
            b = choices[k]
            gap = answer["rounded_selected"] - b["rounded_selected"]
            violations += int(gap>0)
            m = {d:paired(p,a,nominal,b["chosen"],c) for d,c in direction.items()}
            for key in ("issued", "valid", "changed_issued", "sum_known", "lower", "upper"):
                assert abs(m["north"][key] + m["south"][key] - m["combined"][key]) < 1e-9
            metrics[k] = dict(by_direction=m, flat_minus_restricted_historical_nats=gap,
                              flat_choice_outside=nominal not in lib[k],
                              flat_choice_aliases_in_family=aliases(lib[k], nominal, p.counts))
        states_checked += len(scores)
        lookups += sum(v["eligibility"] for v in choices.values())
        row.update(opportunity=True, history=history, history_valid=historical_valid,
                   original_history_paired_target_hashes=[panels[clock,h].key_hash for h in history],
                   original_history_valid=[int(panels[clock,h].counts[:,:2].sum()) for h in history],
                   selected=choices, flat_nominated=answer["strict"], comparisons=metrics)
        chronology.append(row)
        score_seconds += perf_counter()-tic
    assert native_opps == sum(k[0] == clock for k in neighbors) and not violations
    opp = [x for x in chronology if x["opportunity"]]
    totals = {}
    for k in ARMS[1:]:
        def aggregate(items):
            return {d:summed([r["comparisons"][k]["by_direction"][d] for r in items]) for d in ("combined","north","south")}
        def filter_by(f): return [r for r in opp if f(r)]
        totals[k] = dict(all=aggregate(opp),
                         flat_proposed=aggregate(filter_by(lambda r:r["flat_nominated"])),
                         flat_retained=aggregate(filter_by(lambda r:not r["flat_nominated"])),
                         restricted_proposed=aggregate(filter_by(lambda r:r["selected"][k]["strict"])),
                         restricted_retained=aggregate(filter_by(lambda r:not r["selected"][k]["strict"])),
                         times_choices_differ=sum(r["comparisons"][k]["by_direction"]["combined"]["changed_issued"]>0 for r in opp),
                         flat_edits_outside_family=sum(r["flat_nominated"] and r["comparisons"][k]["flat_choice_outside"] for r in opp),
                         flat_edits_outside_with_issued_alias=sum(r["flat_nominated"] and bool(r["comparisons"][k]["flat_choice_aliases_in_family"]) for r in opp),
                         incumbent_outside_retained=sum(not r["selected"][k]["incumbent_in_family"] and not r["selected"][k]["strict"] for r in opp))
    return dict(anchor_id=a, ranked_pair_id=ranked, libraries=lib, chronology=chronology, totals=totals,
                opportunities=native_opps, flat_edits=sum(r["flat_nominated"] for r in opp),
                no_valid_opportunities=[r["month"] for r in opp if not r["target_valid"]],
                history_dominance_violations=violations, maximum_archived_history_loss_discrepancy=max_score_error,
                maximum_flat_probability_discrepancy=max_p_error, costs=dict(
                    distinct_history_blocks_prepared=len(cache), grouped_144_cell_candidate_losses_per_block=len(FLAT)*144,
                    unique_flat_candidate_objectives_checked=states_checked,
                    library_plus_incumbent_entries_ranked=lookups, history_reconstruction_and_check_seconds=history_seconds,
                    library_decision_and_flat_choice_check_seconds=decision_seconds,
                    issue_scoring_and_reconciliation_seconds=score_seconds,
                    grouped_score_cache_bytes=sum(z.nbytes for z in cache.values())))


def main():
    inputs, cuts, recs, neighbors, panels = sources()
    clocks = {c:clock_audit(c,cuts[c],recs,neighbors,panels) for c in CLOCKS}
    write(HERE/"common_history_public_results.json", dict(
        input_sha256=inputs, sign="flat minus restricted, negative favors flat",
        observed_scope="Shared flat ranking opportunities, same issue before confirmation.",clocks=clocks))
    for c,r in clocks.items():
        print(c, r["opportunities"], r["totals"]["parent"]["all"]["combined"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    main()

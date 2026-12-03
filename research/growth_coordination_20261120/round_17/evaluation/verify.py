"""Independent reconstruction of Thomas Street pedestrian forecasts and delayed, fixed-function validation.

Run from the project root with .venv/bin/python -B
research/growth_coordination_20261120/round_17/evaluation/verify.py. With --fixtures-only it reads no source observations.
"""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import io
import itertools
import json
import math
from pathlib import Path
import statistics
import sys
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
ROOT = HERE.parents[3]
PREVIOUS = ROUND.parent / "round_16/evaluation/verify.py"


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


assert (
    digest(PREVIOUS)
    == "dd45db2555a2175c8f468f3fa74a9b79d1a40f681de34235ddd507556afea40c"
)
spec = importlib.util.spec_from_file_location("r17_prior_independent", PREVIOUS)
r16 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r16
spec.loader.exec_module(r16)
r15, r13, r12 = r16.r15, r16.r13, r16.r12
close, subset = r13.close, r13.subset
CLOCKS = r16.CLOCKS
WARM = 24
SCORE = 24
GATES = ("fit8", "coarse8", "fit1", "coarse1", "fine8", "pair8")
LABELS = (
    *GATES,
    "base",
    "anchor",
    "fixed_fit",
    "immediate",
    "bank",
    "quarter",
    "cell144",
)
TRIPLES = r16.TRIPLES
PAIRS = r16.PAIRS
COARSE = (-1.0, -0.5, 0.5, 1.0)
FINE = (-1.0, -0.5, -0.25, -0.125, 0.125, 0.25, 0.5, 1.0)
EMPTY = ((), 0.0)
THRESHOLD = math.log(10)


def phi(signs, terms):
    return (
        np.column_stack([np.prod(signs[:, p], axis=1, dtype=np.int8) for p in terms])
        if terms
        else np.empty((len(signs), 0), np.int8)
    )


def offset(signs, state):
    g, v = state
    return (
        v * np.prod(signs[:, g], axis=1, dtype=np.int8) if g else np.zeros(len(signs))
    )


def shifted(q, delta):
    return q / (q + (1 - q) * np.exp(-delta)) if np.any(delta) else q.copy()


def issued(m, anchor, s):
    return shifted(m.base, anchor + offset(m.signs, s))


def sigmoid(x):
    return np.exp(-np.logaddexp(0.0, -x))


class Objective:
    """Positive and negative counts for each original calendar-cell logit within each block."""

    def __init__(self, window, terms, anchor, discount=False):
        self.terms = terms
        self.window = window
        self.anchor = anchor
        zz = []
        eta = []
        y1 = []
        y0 = []
        self.n = 0
        for i, m in enumerate(window):
            mask = m.counts.sum(axis=1) > 0
            self.n += int(m.counts.sum())
            w = r16.DECAY ** (len(window) - 1 - i) if discount else 1.0
            zz.append(phi(m.signs[mask], terms))
            eta.extend((np.log(m.base) - np.log1p(-m.base) + anchor)[mask])
            y0.extend(w * m.counts[mask, 0])
            y1.extend(w * m.counts[mask, 1])
        self.z = np.vstack(zz) if zz else np.empty((0, len(terms)), np.int8)
        self.eta = np.asarray(eta)[:, None]
        self.n0 = np.asarray(y0)[:, None]
        self.n1 = np.asarray(y1)[:, None]
        self.total = self.n0 + self.n1
        self.base = float(
            np.sum(
                self.n0 * np.logaddexp(0.0, self.eta)
                + self.n1 * np.logaddexp(0.0, -self.eta)
            )
        )

    def losses(self, beta):
        v = self.eta + self.z * np.asarray(beta)
        return np.sum(
            self.n0 * np.logaddexp(0.0, v) + self.n1 * np.logaddexp(0.0, -v), axis=0
        )

    def one(self, s):
        if not s[0]:
            return self.base
        col = self.terms.index(s[0])
        v = self.eta[:, 0] + self.z[:, col] * s[1]
        return math.fsum(
            self.n0[:, 0] * np.logaddexp(0.0, v) + self.n1[:, 0] * np.logaddexp(0.0, -v)
        )

    def derivative(self, beta):
        v = self.eta + self.z * beta
        return np.sum(self.z * (self.total * sigmoid(v) - self.n1), axis=0)

    def fit(self):
        m = len(self.terms)
        if not self.n:
            return np.zeros(m), dict(left=np.zeros(m), right=np.zeros(m), iterations=0)
        lo = -np.ones(m)
        hi = np.ones(m)
        left = self.derivative(lo)
        right = self.derivative(hi)
        hi[left >= 0] = -1.0
        lo[right <= 0] = 1.0
        interior = (left < 0) & (right > 0)
        # Each midpoint shrinks its sign bracket; width starts at two.
        nit = 0
        if interior.any():
            while float(np.max(hi - lo)) > 1e-12:
                mid = (hi + lo) * 0.5
                d = self.derivative(mid)
                lo = np.where(interior & (d < 0), mid, lo)
                hi = np.where(interior & (d >= 0), mid, hi)
                nit += 1
        val = 0.5 * (hi + lo)
        return val, dict(left=left, right=right, iterations=nit)

    def rank(self, resolution, current):
        table = {EMPTY: self.base}
        optima = None
        endpoints = None
        if resolution == "fit":
            optima, endpoints = self.fit()
            losses = self.losses(optima)
            for i, term in enumerate(self.terms):
                if optima[i] != 0:
                    table[(term, float(optima[i]))] = float(losses[i])
        else:
            for beta in COARSE if resolution == "coarse" else FINE:
                losses = self.losses(beta)
                for j, term in enumerate(self.terms):
                    table[(term, beta)] = float(losses[j])
        if current not in table:
            table[current] = self.one(current)
        winner = min(table, key=lambda s: (round(table[s], 10), s))
        if round(table[current], 10) == round(table[winner], 10):
            winner = current
        strict = bool(self.n and round(table[winner], 10) < round(table[current], 10))
        return dict(
            table=table,
            inc=current,
            winner=winner,
            strict=strict,
            valid=self.n,
            history=[m.t for m in self.window],
            optima=optima,
            endpoints=endpoints,
        )

    def bank(self):
        scores = np.empty(1 + 8 * len(self.terms))
        scores[0] = self.base
        for j, b in enumerate(FINE):
            scores[1 + j :: 8] = self.losses(b)
        weights = -scores - np.log(max(1, 8 * len(self.terms)))
        weights[0] = -scores[0]
        weights = np.exp(weights - weights.max())
        weights /= weights.sum()
        return weights, scores


@dataclass
class Review:
    origin: int
    old: tuple
    new: tuple
    shadow: dict
    applied: list
    total: float = 0.0
    labels: int = 0
    decision: str | None = None
    close: int | None = None
    terminal: bool = False
    effect: int | None = None


class Pathway:
    def __init__(self, arm, anchor, terms, cut):
        self.arm = arm
        self.anchor = anchor
        self.terms = terms
        self.cut = cut
        self.current = EMPTY
        self.active = None
        self.steps = []
        self.reviews = []
        self.settlements = []
        self.changed = []
        self.horizon = 8 if arm.endswith("8") else 1
        self.resolution = (
            "fit"
            if arm.startswith(("fit", "pair")) or arm == "immediate"
            else "fine"
            if arm == "fine8"
            else "coarse"
        )

    def issue(self, t, month, objective, cached):
        prev = self.current
        r = None
        shadow = None
        tested = None
        if self.active is None:
            key = (self.terms, self.resolution, self.current)
            if key not in cached:
                cached[key] = objective.rank(self.resolution, self.current)
            r = cached[key]
            if r["strict"]:
                if self.arm == "immediate":
                    self.current = r["winner"]
                    self.changed.append(
                        dict(at=t, origin=t, old=prev, new=self.current)
                    )
                else:
                    self.active = Review(t, self.current, r["winner"], {}, [])
                    self.reviews.append(self.active)
        p = issued(month, self.anchor, self.current)
        active = self.active
        if active and len(active.shadow) < self.horizon:
            tested = active.new
            shadow = issued(month, self.anchor, tested)
            active.shadow[t] = (p, shadow)
        self.steps.append(
            dict(
                t=t,
                before=prev,
                served=self.current,
                rank=r,
                shadow=tested,
                shadow_p=shadow,
                active=active.origin if active else None,
                shadow_index=len(active.shadow) if tested is not None else None,
            )
        )
        return p

    def release(self, t, month, terminal):
        review = next((r for r in self.reviews if month.t in r.shadow), None)
        if review is None:
            return
        p, q = review.shadow[month.t]
        li = r15.table_loss(p, month.counts)
        ln = r15.table_loss(q, month.counts)
        gain = li - ln
        v = int(month.counts.sum())
        apply = self.active is review
        outcome = None
        if apply:
            review.applied.append(month.t)
            review.total += gain
            review.labels += v
            if review.labels and review.total >= THRESHOLD:
                outcome = "positive"
            elif review.labels and review.total <= -THRESHOLD:
                outcome = "negative"
            elif len(review.applied) == self.horizon:
                outcome = "timeout"
            elif terminal and len(review.applied) == len(review.shadow):
                outcome = "terminal_censored"
            if outcome:
                review.close = t
                review.decision = outcome
                review.terminal = terminal
                if outcome == "positive" and not terminal:
                    self.current = review.new
                    review.effect = t
                    self.changed.append(
                        dict(at=t, origin=review.origin, old=review.old, new=review.new)
                    )
                self.active = None
        self.settlements.append(
            dict(
                origin=review.origin,
                panel=month.t,
                applied=apply,
                valid=v,
                old_nats=li,
                new_nats=ln,
                gain=gain,
                cumulative=review.total,
                evidence=len(review.applied),
                end=outcome,
                terminal=terminal,
                t=t,
            )
        )


def replay(months, lag, cut=WARM, pairs=PAIRS, triples=TRIPLES):
    z = months[0].signs
    arrived = months[: cut - lag + 1]
    cs = r16.signed_rows(z, pairs)
    warm = r16.warm_table(arrived, cs, np.zeros(len(z), np.int8))
    a = r16.warm_select(warm)
    anchor = 0.5 * cs[:, a]
    ag = r16.entries(pairs)[a][0] if a else None
    pairs = list(g for g in pairs if g != ag)
    triples = tuple(triples)
    pairs = tuple(pairs)
    fixed_obj = Objective(arrived, triples, anchor, True)
    fixed_search = fixed_obj.rank("fit", EMPTY)
    fixed = fixed_search["winner"] if fixed_search["strict"] else EMPTY
    paths = {
        k: Pathway(k, anchor, pairs if k == "pair8" else triples, cut)
        for k in (*GATES, "immediate")
    }
    forecasts = []
    bank_days = []
    bank_shift = np.column_stack(
        (
            np.zeros(len(z)),
            np.repeat(phi(z, triples), 8, axis=1) * np.tile(FINE, len(triples)),
        )
    )
    for t, m in enumerate(months):
        due = t - lag
        if due >= cut:
            for h in paths.values():
                h.release(t, months[due], False)
        ps = {"base": m.base, "quarter": m.quarter, "cell144": m.pooled}
        if t < cut:
            ps.update({k: m.base for k in LABELS if k not in ps})
        else:
            window = months[max(0, due - 3) : due + 1]
            objs = {s: Objective(window, s, anchor) for s in (pairs, triples)}
            cache = {}
            for k, h in paths.items():
                ps[k] = h.issue(t, m, objs[h.terms], cache)
            ps["anchor"] = issued(m, anchor, EMPTY)
            ps["fixed_fit"] = issued(m, anchor, fixed)
            weights, scores = objs[triples].bank()
            denom = m.base[:, None] + (1 - m.base[:, None]) * np.exp(
                -(anchor[:, None] + bank_shift)
            )
            ps["bank"] = (m.base[:, None] / denom) @ weights
            bank_days.append(dict(weights=weights, loss=scores))
        forecasts.append(ps)
    for m in months[-lag:]:
        for h in paths.values():
            h.release(m.t + lag, m, True)
    return SimpleNamespace(
        months=months,
        raw=warm,
        a=a,
        anchor=anchor,
        fixed=fixed,
        fixed_search=fixed_search,
        paths=paths,
        bank=bank_days,
        forecasts=forecasts,
        arrived=[m.t for m in arrived],
        pending=list(range(len(arrived), cut)),
    )


def fixtures():
    term = ((0, 1, 2),)
    signs = 2 * np.array(list(itertools.product((0, 1), repeat=3)), np.int8) - 1
    q = np.full(len(signs), 0.5)
    prod = phi(signs, term)[:, 0]
    n = 2000

    def block(k, beta, missing=False):
        pos = np.rint(n * sigmoid(beta * prod)).astype(int)
        cnt = np.column_stack((n - pos, pos))
        if missing:
            cnt[:] = 0
        return r15.Month(k, k, q, q, q, signs, cnt)

    for strength in (-6.0, -0.625, 0.28, 5.0):
        m = block(0, strength)
        obj = Objective([m], term, np.zeros(len(signs)))
        actual, test = obj.fit()
        # Symmetric balanced rows give the closed-form fit logit of the aligned success fraction.
        f = np.rint(n * sigmoid(strength)) / n
        expected = np.clip(math.log(f) - math.log1p(-f), -1, 1)
        close(actual[0], expected, 1e-12)
        if -1 < expected < 1:
            assert test["iterations"] == 41
        else:
            assert test["iterations"] == 0
    # A positive and negative first-stage crossing under lag two each leave an already-issued shadow.
    for truth, reason in ((1.0, "positive"), (-1.0, "negative")):
        h = Pathway("fit8", np.zeros(8), term, 0)
        for t in range(4):
            m = block(t, 1.0 if t < 2 else truth)
            if t >= 2:
                h.release(t, block(t - 2, truth), False)
            objective = Objective([block(9, 1.0)], term, h.anchor)
            h.issue(t, m, objective, {})
        assert h.reviews[0].decision == reason and h.settlements[1]["applied"] is False
    # Complete H missing releases cause timeout, and a terminal crossing has no new service.
    for stop, missing in ((1, False), (8, True)):
        h = Pathway("fit8", np.zeros(8), term, 0)
        for t in range(stop):
            m = block(t, 1.0, missing)
            h.issue(t, m, Objective([block(9, 1.0)], term, h.anchor), {})
            h.release(t + 1, m, t == stop - 1)
        assert (
            h.current == EMPTY
            and h.reviews[0].decision == ("timeout" if missing else "positive")
            and h.reviews[0].terminal
        )
    months = [block(t, 0.625 if t < 16 else -0.25, t in (3, 10)) for t in range(30)]
    for lag in (1, 2):
        run = replay(months, lag, 6, ((0, 1), (0, 2), (1, 2)), term)
        for k in ("fit1", "fit8", "pair8", "bank", "fine8", "coarse8", "coarse1"):
            assert all(np.all((0 < x[k]) & (x[k] < 1)) for x in run.forecasts)
        coarse = r16.replay(
            months, lag, 6, ((0, 1, 2),), ((0, 1), (0, 2), (1, 2)), term
        )
        for p, z in zip(run.forecasts, coarse.forecasts, strict=True):
            np.testing.assert_allclose(p["coarse1"], z["flat"], rtol=0, atol=1e-14)
        assert all(abs(math.fsum(b["weights"]) - 1) < 1e-14 for b in run.bank)
    return True


read = r16.read
budget_bounds = r16.budget_bounds


def source_masks(directory, blocks):
    with gzip.open(directory / "bounds_inputs.csv.gz", "rt", newline="") as f:
        rr = csv.DictReader(f)
        n = 0
        for b in blocks[WARM:]:
            for i, y in enumerate(b.outcome):
                subset(
                    next(rr),
                    dict(
                        timestamp=b.dates[i].isoformat(),
                        direction=b.direction[i],
                        y=str(y) if y >= 0 else "",
                        reason=b.reasons[i],
                    ),
                )
                n += 1
        assert next(rr, None) is None
    return n


def group_outcomes(out, y, p, slots, uniform):
    rates = r13.period_metrics(y, p)
    n = len(y)
    valid = y >= 0
    v = int(valid.sum())
    subset(
        out,
        {
            k: rates[k]
            for k in ("settled", "positives", "negatives", "missing", "intended")
        },
    )
    subset(out, dict(realized_score_available=v > 0))
    assert set(out["arms"]) == set(LABELS)
    for a, ref in rates["arms"].items():
        given = out["arms"][a]
        loss = ref["loss_nats"]
        r13.compare_numbers(
            given,
            dict(
                loss_nats=loss if v else None,
                sum_available_loss_nats=loss,
                nats_per_1000=ref["nats_per_1000"],
            ),
        )
        for cut, d in ref["actions"].items():
            q = dict(
                issued_alerts=d["issued_alerts"],
                settled_alerts=d["alerts"],
                missing_alerts=d["missing_alerts"],
                false_alarms=d["false_alarms"],
                misses=d["misses"],
                true_positives=d["true_positives"],
                true_negatives=d["true_negatives"],
                weighted_cost=d["weighted_cost"] if v else None,
            )
            r13.compare_numbers(given["actions"][cut], q)
        chosen = slots[a]
        m = int(chosen.sum())
        hits = int(((y == 1) & chosen).sum())
        unknown = int((~valid & chosen).sum())
        r13.compare_numbers(
            given["schedule"],
            dict(
                shifts=m,
                known_shifts=m - unknown,
                unknown=unknown,
                known_hits=hits,
                lower_hits=hits,
                upper_hits=hits + unknown,
                forecast_expected_hits=math.fsum(p[a][chosen]),
            ),
        )
    comps = out["comparisons"]
    assert len({frozenset(k.split("_minus_")) for k in comps}) == len(comps) == 78
    for name, obs in comps.items():
        a, b = name.split("_minus_")
        z = rates["comparisons"][name]
        first, second = slots[a], slots[b]
        x, y2 = p[a], p[b]
        dz0 = np.log1p(-y2[~valid]) - np.log1p(-x[~valid])
        dz1 = np.log(y2[~valid]) - np.log(x[~valid])
        delta = z["paired_nats"]
        lo = delta + math.fsum(np.minimum(dz0, dz1))
        hi = delta + math.fsum(np.maximum(dz0, dz1))
        r13.compare_numbers(
            obs,
            dict(
                paired_nats=delta if v else None,
                sum_available_delta_nats=delta,
                nats_per_1000=z["nats_per_1000"],
                changed_probabilities=z["changed_probabilities"],
                changed_issued_probabilities=z["changed_issued_probabilities"],
                materially_changed_valid=int((valid & (abs(x - y2) > 1e-12)).sum()),
                full_panel_lower_nats=lo,
                full_panel_upper_nats=hi,
            ),
        )
        for cut, d in z["actions"].items():
            want = {
                q: d[q]
                for q in (
                    "on_y0",
                    "on_y1",
                    "off_y0",
                    "off_y1",
                    "on_missing",
                    "off_missing",
                    "action_flips",
                    "issued_action_flips",
                    "delta_false_alarms",
                    "delta_misses",
                )
            }
            r13.compare_numbers(
                obs["actions"][cut],
                dict(
                    **want,
                    weighted_cost_difference=d["weighted_cost_difference"]
                    if v
                    else None,
                ),
            )
        hit, lower, upper = budget_bounds(
            y, np.flatnonzero(first), np.flatnonzero(second)
        )
        left = first & ~second
        right = second & ~first
        subset(
            obs["schedule"],
            dict(
                shared=int((first & second).sum()),
                shared_unknown=int((first & second & ~valid).sum()),
                only_first=int(left.sum()),
                only_second=int(right.sum()),
                first_only_unknown=int((left & ~valid).sum()),
                second_only_unknown=int((right & ~valid).sum()),
                known_difference=hit,
                lower=lower,
                upper=upper,
                known_selected_union=int(((first | second) & valid).sum()),
            ),
        )
    random_attain = math.fsum(uniform[y == 1])
    random_unknown = math.fsum(uniform[~valid])
    r13.compare_numbers(
        out["random_schedule"],
        dict(
            expected_shifts=math.fsum(uniform),
            expected_known_hits=random_attain,
            expected_unknown_shifts=random_unknown,
            lower_expected_hits=random_attain,
            upper_expected_hits=random_attain + random_unknown,
        ),
    )
    primary = comps["fit8_minus_coarse8"]
    r13.compare_numbers(
        out["primary_bounds"],
        dict(
            accepted_only_nats=primary["paired_nats"],
            sum_available_delta_nats=primary["sum_available_delta_nats"],
            lower_nats=primary["full_panel_lower_nats"],
            upper_nats=primary["full_panel_upper_nats"],
        ),
    )
    return dict(
        primary=out["primary_bounds"],
        budget=primary["schedule"],
        known=v,
        intended=n,
        all_unknown=v == 0,
    )


def check_outcome_groups(directory, blocks, paths):
    report = json.loads((directory / "results.json").read_bytes())
    all_schedules = {}
    verified = {}
    assert report["source_panel_sha256"] == digest(
        directory / "panels.csv.gz"
    ) and report["protocol_sha256"] == digest(HERE / "OUTCOMES_PROTOCOL.md")
    for c in CLOCKS:
        got = report["clocks"][c]
        p_all = {a: [] for a in LABELS}
        chosen = {a: [] for a in LABELS}
        uniform = []
        month_ix = []
        ys = []
        count = 0
        orders = {}
        for t, b in enumerate(blocks[WARM:], WARM):
            n = len(b.dates)
            k = n // 2 // 10
            uniform += [k / n] * n
            month_ix += [r12.name(b.mid)] * n
            ys.extend(b.outcome)
            orders[t] = {}
            for a in LABELS:
                p = paths[c][t][a]
                p_all[a].extend(p)
                order = r16.schedule(
                    p, b.dates, [x.removesuffix("bound") for x in b.direction], k
                )
                mask = np.zeros(n, bool)
                mask[list(order)] = 1
                chosen[a].extend(mask)
                orders[t][a] = order
        all_schedules[c] = orders
        p_all = {a: np.asarray(v) for a, v in p_all.items()}
        chosen = {a: np.asarray(v) for a, v in chosen.items()}
        un = np.asarray(uniform)
        month_ix = np.asarray(month_ix)
        y = np.asarray(ys)
        drs = np.arange(len(y)) % 2

        def group(ref, mask):
            nonlocal count
            count += 1
            return group_outcomes(
                ref,
                y[mask],
                {a: p[mask] for a, p in p_all.items()},
                {a: s[mask] for a, s in chosen.items()},
                un[mask],
            )

        whole = np.ones(len(y), bool)
        ref = group(got["all"], whole)
        for yr in ("2024", "2025"):
            mask = np.char.startswith(month_ix, yr)
            group(got["years"][yr], mask)
            for j, d in enumerate(("northbound", "southbound")):
                group(got["years_by_direction"][yr][d], mask & (drs == j))
        for j, d in enumerate(("northbound", "southbound")):
            group(got["directions"][d], drs == j)
        mont = []
        for m in np.unique(month_ix):
            mask = month_ix == m
            mont.append(group(got["months"][m], mask))
            for j, d in enumerate(("northbound", "southbound")):
                group(got["months_by_direction"][m][d], mask & (drs == j))
        for k in ("lower_nats", "upper_nats", "sum_available_delta_nats"):
            close(ref["primary"][k], math.fsum(m["primary"][k] for m in mont), 2e-8)
        verified[c] = dict(
            overall=ref,
            periods=count,
            zero_settled_months=[
                m for m in got["months"] if not got["months"][m]["settled"]
            ],
            pairs=78,
        )
    return report, all_schedules, verified


def decisions(directory, doc, paths, blocks, orders):
    count = 0
    witness = 0
    with gzip.open(directory / "schedule.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for (c, m, a), records in itertools.groupby(
            reader, lambda r: (r["clock"], r["month"], r["arm"])
        ):
            t = WARM + (int(m[:4]) - 2024) * 12 + int(m[-2:]) - 1
            b = blocks[t]
            for rank, (r, j) in enumerate(
                zip(records, orders[c][t][a], strict=True), 1
            ):
                stamp = b.dates[j].isoformat()
                dr = b.direction[j]
                y = b.outcome[j]
                count += 1
                tie = hashlib.sha256(
                    f"BGT-R15-allocation-v1|{stamp}|{dr.removesuffix('bound')}".encode()
                ).hexdigest()
                subset(
                    r,
                    dict(
                        issue_time=b.dates[0].isoformat(),
                        rank=str(rank),
                        timestamp=stamp,
                        direction=dr,
                        y="" if y < 0 else str(y),
                        tie_sha256=tie,
                    ),
                )
                assert float(r["p"]) == paths[c][t][a][j]
    total_slots = sum(len(b.dates) // 20 for b in blocks[WARM:])
    assert count == 2 * len(LABELS) * total_slots
    with gzip.open(directory / "bounds_witness.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for c in CLOCKS:
            for t, b in enumerate(blocks[WARM:], WARM):
                for j in np.flatnonzero(b.outcome < 0):
                    x, z = paths[c][t]["fit8"][j], paths[c][t]["coarse8"][j]
                    d0 = math.log1p(-z) - math.log1p(-x)
                    d1 = math.log(z) - math.log(x)
                    r = next(reader)
                    subset(
                        r,
                        dict(
                            clock=c,
                            month=r12.name(b.mid),
                            timestamp=b.dates[j].isoformat(),
                            direction=b.direction[j],
                            min_label=str(int(d1 < d0)),
                            max_label=str(int(d1 > d0)),
                        ),
                    )
                    for k, v in (
                        ("p_fit8", x),
                        ("p_coarse8", z),
                        ("delta_if_y0", d0),
                        ("delta_if_y1", d1),
                        ("min_delta", min(d0, d1)),
                        ("max_delta", max(d0, d1)),
                    ):
                        close(float(r[k]), v, 1e-14)
                    witness += 1
        assert next(reader, None) is None
    for k, n in (("schedule.csv.gz", count), ("bounds_witness.csv.gz", witness)):
        subset(doc[k], dict(rows=n, sha256=digest(directory / k)))
    cost = read(directory / "schedule_costs.json")
    assert cost["panel_sha256"] == digest(directory / "panels.csv.gz")
    rows = sum(len(b.dates) for b in blocks[WARM:])
    for c in CLOCKS:
        for a, rec in cost["clocks"][c].items():
            shared = a == "shared_keys"
            subset(
                rec,
                dict(
                    calls=SCORE,
                    digests=rows * int(shared),
                    direction_probability_rows=rows * int(not shared),
                    within_hour_comparisons=rows // 2 * int(not shared),
                    hour_candidates_sorted=rows // 2 * int(not shared),
                    shifts=total_slots * int(not shared),
                ),
            )
            assert (
                len(rec["pass_ns"]) == 3
                and rec["median_ns"] == statistics.median(rec["pass_ns"])
                and 0
                <= rec["peak_temporary_bytes_above_endpoints"]
                <= rec["peak_traced_bytes_above_entry"]
            )
    return dict(
        selected_slots=count,
        two_year_slots_per_policy=total_slots,
        missing_witness_rows=witness,
        attaining_labels=2 * witness,
        allocation_timing_passes=3,
        allocation_traced_passes=1,
    )


def calendar_resources(directory, work, blocks, paths):
    # Counters and bytes follow from physically issued rows, first releases and the exact sufficient counts.
    doc = json.loads((directory / "base_costs.json").read_bytes())
    subset(
        doc,
        dict(
            timing_passes=3,
            traced_passes=1,
            ledger_sha256=digest(directory / "panels.csv.gz"),
            base_costs_source_sha256=digest(HERE / "base_costs.py"),
        ),
    )
    for rec, b in zip(work["calendar_grids"], blocks, strict=True):
        n = len(b.dates)
        mo = b.mid % 12 + 1
        wall = n // 2 + int(mo in (3, 11))
        subset(
            rec,
            dict(
                month=r12.name(b.mid),
                intended=n,
                wall_hours=wall,
                ambiguous_wall_hours=int(mo == 11),
                nonexistent_wall_hours=int(mo == 3),
                fold_candidates_constructed=2 * wall,
                intended_direction_hours=n,
                intended_physical_hours=n // 2,
                shared_hour_predicate_evaluations=26 * (n // 2),
                direction_predicate_values=n,
                calendar_predicate_values=27 * n,
                cell_assignments=n,
                calendar_array_bytes=28 * n,
            ),
        )
    for clock, gap in CLOCKS.items():
        nblocks = len(blocks)
        points = {
            "last_warm_issue": (WARM, WARM - gap),
            "cut_after_due_release_before_first_scored_head_issue": (
                WARM + 1,
                WARM + 1 - gap,
            ),
            "first_scored_issue_after_commission": (WARM + 1, WARM + 1 - gap),
            "last_scored_issue": (nblocks, nblocks - gap),
            "after_terminal": (nblocks, nblocks),
        }
        for label, (issued, released) in points.items():
            actual = work["clocks"][clock][label]["calendar"]
            nr = sum(len(b.dates) for b in blocks[:released])
            ni = sum(len(b.dates) for b in blocks[:issued])
            settled = sum(int(b.counts.sum()) for b in blocks[:released])
            pos = sum(int(b.counts[:, 1].sum()) for b in blocks[:released])
            common = dict(
                release_blocks=released,
                release_case_rows=nr,
                valid_labels=settled,
                positive_labels=pos,
                issue_blocks=issued,
                cell_probability_evaluations=144 * issued,
            )
            for a, g in (("cell144", 1), ("quarter", 5), ("seasonal", 13)):
                extra = int(g != 1)
                subset(
                    actual["by_policy"][a],
                    dict(
                        **common,
                        state_cells=144 * g,
                        state_array_bytes=16 * 144 * g,
                        count_additions=2 * (1 + extra) * settled,
                        issued_probabilities=ni,
                        smoothed_probability_evaluations=144 * issued * extra,
                        probability_gathers=ni,
                        issue_output_bytes=8 * ni,
                    ),
                )
            subset(
                actual["shared"],
                dict(
                    **common,
                    state_cells=17 * 144,
                    state_array_bytes=17 * 144 * 16,
                    count_additions=6 * settled,
                    label_validity_checks=nr,
                    intended_rows=ni,
                    prior_multiplications=144 * issued,
                    smoothed_probability_evaluations=288 * issued,
                    probability_gathers=3 * ni,
                    issue_output_bytes=24 * ni,
                ),
            )
        for a, g in (("cell144", 1), ("quarter", 5), ("base", 13)):
            actual = doc["clocks"][clock][a]
            actual_work = actual["work"]
            common_bytes = 16 * 144 * g
            grouped = {s: Counter() for s in ("warm", "scored", "terminal")}
            queued = []
            peak = peak_warm = 0
            fingerprint = hashlib.sha256()
            for t, b in enumerate(blocks):
                s = "warm" if t < WARM else "scored"
                n = len(b.dates)
                valid = int(b.counts.sum())
                pos = int(b.counts[:, 1].sum())
                grouped[s].update(
                    issues=1,
                    issued_rows=n,
                    issued_probability_bytes=8 * n,
                    cell_id_bytes_written=n,
                    cell_probability_evaluations=144,
                    smoothed_probability_evaluations=144 * int(g != 1),
                )
                grouped["terminal" if t + gap >= nblocks else s].update(
                    releases=1,
                    released_rows=n,
                    valid_labels=valid,
                    positives=pos,
                    count_additions=(2 if g == 1 else 4) * valid,
                    cell_id_bytes_read=n,
                )
                queued = (queued + [n])[-gap:]
                peak = max(peak, sum(queued))
                if t < WARM:
                    peak_warm = peak
                fingerprint.update(paths[clock][t][a].astype(">f8").tobytes())
            subset(
                actual_work,
                dict(
                    state_count_array_bytes=common_bytes,
                    peak_warm_retained_numeric_bytes=common_bytes + peak_warm,
                    peak_total_retained_numeric_bytes=common_bytes + peak,
                    before_terminal_retained_numeric_bytes=common_bytes + sum(queued),
                    after_terminal_retained_numeric_bytes=common_bytes,
                    issued_sha256_be_f64=fingerprint.hexdigest(),
                ),
            )
            for phase, expected in grouped.items():
                assert not set(expected) - set(actual_work[phase]) and all(
                    expected[k] == v for k, v in actual_work[phase].items()
                )
            assert all(
                median == statistics.median(p[k] for p in actual["timing_pass_ns"])
                for k, median in actual["median_ns"].items()
            )
    return dict(
        grid_months=len(blocks),
        standalone_arms=6,
        joint_checkpoints=10,
        base_costs_sha256=digest(directory / "base_costs.json"),
    )


def recorded_costs(directory, src, execution):
    timing = json.loads((directory / "timing.json").read_bytes())
    props = json.loads((directory / "allocations.json").read_bytes())
    subset(
        props,
        dict(
            panel_sha256=digest(directory / "panels.csv.gz"),
            work_sha256=digest(directory / "work.json"),
            script_sha256=digest(HERE / "profile_native.py"),
        ),
    )
    assert len(timing["passes"]) == 3
    for c, gap in CLOCKS.items():
        for a in (
            "calendar_joint",
            *(m for m in LABELS if m not in ("quarter", "cell144")),
        ):
            calls = Counter(commission=1)
            rows = Counter(commission=0)
            for t, b in enumerate(src.blocks):
                phase = "warm" if t < WARM else "scored"
                n = len(b.dates)
                for op in (
                    ("cut" if a != "calendar_joint" and t == WARM else phase)
                    + "_issue",
                    ("terminal" if t + gap >= len(src.blocks) else phase) + "_release",
                ):
                    calls[op] += 1
                    rows[op] += n
            for p in timing["passes"]:
                z = p["clocks"][c]
                assert calls == z["calls"][a] and rows == z["cases"][a]
                if a != "calendar_joint":
                    assert (
                        0
                        <= z["cut_commission_subset_ns"][a]
                        <= z["elapsed_ns"][a]["cut_issue"]
                    )
            for op in calls:
                durations = [
                    p["clocks"][c]["elapsed_ns"][a][op] for p in timing["passes"]
                ]
                assert (
                    min(durations) > 0
                    and statistics.median(durations) == timing["medians"][c][a][op]
                )
            if a != "calendar_joint":
                for op, record in props["clock_mode_operations"][c][a].items():
                    assert (
                        record["calls"]
                        == calls["commission" if op == "constructor" else op]
                    )
                    assert (
                        0
                        <= record["peak_above_both_endpoints"]
                        <= record["peak_above_entry"]
                        <= record["peak_total_traced"]
                    )
    files = json.loads((directory / "audit_storage.json").read_bytes())["files"]
    total = 0
    decoded = 0
    for name, v in files.items():
        target = directory / name
        size = target.stat().st_size
        if name.endswith(".gz"):
            with gzip.open(target, "rb") as f:
                actual = sum(len(chunk) for chunk in iter(lambda: f.read(1048576), b""))
            assert v == {"gzip_bytes": size, "uncompressed_bytes": actual}
        else:
            actual = size
            assert v == {"plain_bytes": size}
        total += size
        decoded += actual
    assert set(files) == set(execution["sha256"]) - {"audit_storage.json"}
    return dict(
        native_timing_passes=3,
        profiled_head_replays=22,
        stored_artifact_bytes=total,
        uncompressed_bytes=decoded,
        profile_sha256=digest(directory / "allocations.json"),
    )


DIRECTIONS = ("northbound", "southbound")
FIELDS = (
    "time",
    "thomas_st_overpass",
    "pedestrian_northbound",
    "pedestrian_southbound",
    "bicyclist_northbound",
    "bicyclist_southbound",
)
PHYSICAL = ((), *PAIRS, *TRIPLES)
INDEX = {p: i for i, p in enumerate(PHYSICAL)}


def source():
    folder = HERE / "source"
    receipt = read(folder / "source_receipt.json")
    cov = read(folder / "coverage.json")
    mapping = read(folder / "field_mapping.json")
    assert (
        digest(folder / "source_lock.json") == receipt["source_lock_sha256"]
        and digest(HERE / "protocol_lock.json")
        == receipt["evaluation_protocol_lock_sha256"]
    )
    assert digest(folder / "catalog.json") == mapping["catalog_sha256"] and set(
        mapping["fields"]
    ) == set(FIELDS)
    available = receipt["status"] != "unavailable"
    groups = defaultdict(set)
    mixed = set()
    copies = Counter()
    tokens = set()
    rows = 0
    if available:
        path = folder / receipt["preserved_file"]
        raw = gzip.decompress(path.read_bytes())
        assert (
            digest(path) == receipt["gzip_sha256"]
            and hashlib.sha256(raw).hexdigest() == receipt["raw_response_sha256"]
            and len(raw) == receipt["raw_response_bytes"]
        )
        uri = urlparse(receipt["query_url"])
        assert (
            uri.hostname in ("data.seattle.gov", "cos-data.seattle.gov")
            and uri.path == "/resource/t8i6-tipf.csv"
        )
        assert parse_qs(uri.query) == {
            "$select": [",".join(FIELDS)],
            "$where": [
                "time >= '2022-01-01T00:00:00' AND time < '2026-01-01T00:00:00'"
            ],
            "$order": ["time"],
            "$limit": ["100000"],
        }
        rr = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        assert tuple(next(rr)) == FIELDS
        for row in rr:
            rows += 1
            assert len(row) == 6
            dt = datetime.fromisoformat(row[0])
            assert dt.tzinfo is None and 2022 <= dt.year <= 2025
            tokens.add(row[0])
            wall = dt.replace(minute=0, second=0, microsecond=0)
            if dt != wall or any(c != "0" for c in row[0].partition(".")[2]):
                mixed.add(wall)
            else:
                groups[wall].add(tuple(row[1:]))
                copies[wall] += 1
        assert rows == receipt["source_records"] and rows < 100000
        base = [(n, len(groups[t])) for t, n in copies.items() if t not in mixed]
        subset(
            cov["transport"],
            dict(
                raw_records=rows,
                distinct_timestamp_tokens=len(tokens),
                distinct_wall_hours=len(set(groups) | mixed),
                unsupported_wall_hours=len(mixed),
                native_repeated_wall_hours=sum(n > 1 for n, _ in base),
                exact_duplicate_native_rows=sum(n - k for n, k in base),
                conflicting_native_wall_hours=sum(k > 1 for _, k in base),
            ),
        )
    start = datetime(2022, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=r12.SEATTLE).astimezone(timezone.utc)
    physical = defaultdict(list)
    for i in range((end - start) // r12.HOUR):
        dt = (start + i * r12.HOUR).astimezone(r12.SEATTLE)
        physical[dt.replace(tzinfo=None)].append(dt)
    data = defaultdict(list)
    stats = defaultdict(lambda: defaultdict(Counter))
    runs = defaultdict(list)
    bits = ((r15.sign_cells() + 1) // 2).tolist()
    digests = {
        k: {m: hashlib.sha256() for m in ("warm", "deployment", "all")}
        for k in ("sample", "reasons")
    }
    for wall, valid in sorted(physical.items()):
        if len(valid) > 1:
            continue
        dt = valid[0]
        mid = r12.month_id(dt.year, dt.month)
        name = r12.name(mid)
        phase = "warm" if dt.year < 2024 else "deployment"
        g = groups.get(wall, set())
        h = stats[name]["hours"]
        h["intended_hours"] += 1
        why = (
            "source_unavailable"
            if not available
            else "unsupported_resolution"
            if wall in mixed
            else "absent"
            if not g
            else "conflict"
            if len(g) != 1
            else None
        )
        vals = None if why else tuple(map(r12.integer, next(iter(g))))
        if vals is not None:
            if all(x is not None for x in vals):
                mix = vals[0] != sum(vals[1:])
                why = "combined_mismatch" if mix else None
                h["complete_five_numeric"] += 1
                h["complete_five_mismatch" if mix else "complete_five_agree"] += 1
            else:
                h["incomplete_five_numeric"] += 1
                for n, v in zip(("combined", *FIELDS[2:]), vals, strict=True):
                    h["unavailable_" + n] += int(v is None)
        usable = []
        for j, d in enumerate(DIRECTIONS):
            value = vals[j + 1] if why is None else None
            reason = why or (
                "accepted" if value is not None else "invalid_pedestrian_direction"
            )
            usable.append(value is not None)
            y = None if value is None else int(value >= 25)
            cell = (3 * dt.hour + max(0, dt.weekday() - 4)) * 2 + j
            data[mid].append((dt, d, cell, -1 if y is None else y, reason))
            tab = stats[name][d]
            tab.update(
                intended=1,
                settled=int(y is not None),
                missing=int(y is None),
                positive=int(y == 1),
                explicit_zero=int(value == 0),
            )
            if y is None:
                tab[reason] += 1
            for mode, record in (
                ("sample", [dt.isoformat(), d, bits[cell], y]),
                ("reasons", [dt.isoformat(), d, y, reason]),
            ):
                b = (json.dumps(record, separators=(",", ":")) + "\n").encode()
                digests[mode][phase].update(b)
                digests[mode]["all"].update(b)
            status = "missing" if y is None else "observed_zero" if value == 0 else None
            if status:
                group = runs[phase, d, status]
                if group and dt.timestamp() - group[-1][1].timestamp() == 3600:
                    group[-1][1] = dt
                    group[-1][2] += 1
                else:
                    group.append([dt, dt, 1])
        h[
            {
                (True, True): "both_valid",
                (True, False): "north_only",
                (False, True): "south_only",
                (False, False): "both_missing",
            }[tuple(usable)]
        ] += 1
    blocks = []
    all_periods = defaultdict(lambda: defaultdict(Counter))
    for mid, rows_ in sorted(data.items()):
        ts, ds, cell, y, reasons = zip(*rows_, strict=True)
        cell = np.asarray(cell)
        y = np.asarray(y)
        counts = np.column_stack(
            [np.bincount(cell[y == v], minlength=144) for v in (0, 1)]
        )
        blocks.append(r15.Block(mid, ts, ds, cell, y, reasons, counts))
        name = r12.name(mid)
        h = stats[name]["hours"]
        gap = int(name[-2:] == "03")
        fold = int(name[-2:] == "11")
        h.update(
            wall_hours=h["intended_hours"] + gap + fold, nonexistent=gap, ambiguous=fold
        )
        for period in (name, name[:4], "warm" if name[:4] < "2024" else "deployment"):
            for group, cnt in stats[name].items():
                all_periods[period][group].update(cnt)
    for group in ("months", "phases", "years"):
        for period, values in cov[group].items():
            for k, vals in values.items():
                assert all(
                    all_periods[period][k][c] == v for c, v in vals.items()
                ) and set(all_periods[period][k]) <= set(vals)
    checks = {k: {m: h.hexdigest() for m, h in v.items()} for k, v in digests.items()}
    for k in checks:
        assert checks[k]["all"] == cov[k + "_sha256"] and all(
            checks[k][m] == v for m, v in cov["phase_" + k + "_sha256"].items()
        )
    with gzip.open(folder / "direction_runs.csv.gz", "rt", newline="") as f:
        got = {
            tuple(
                r[k] for k in ("phase", "direction", "status", "start", "end", "hours")
            )
            for r in csv.DictReader(f)
        }
    ref = {
        (*k, t.isoformat(), u.isoformat(), str(n))
        for k, series in runs.items()
        for t, u, n in series
    }
    assert ref == got
    assert (
        len(blocks) == 48
        and sum(len(m.dates) for m in blocks[:WARM]) == 35032
        and sum(len(m.dates) for m in blocks[WARM:]) == 35080
    )
    return blocks, dict(
        original_rows=rows,
        raw_sha256=receipt.get("raw_response_sha256"),
        source_hashes=checks,
        checked_runs=len(ref),
        phase=cov["phases"],
    )


def pair_state(rec, prefix, state, atol=3e-12):
    id_, coef = rec[prefix + "_id"], rec[prefix + "_coef"]
    if state is None:
        assert id_ is None and coef is None, (prefix, id_, coef)
    else:
        assert id_ == INDEX[state[0]], (prefix, id_, state)
        close(coef, state[1], atol)


def act(before, after):
    return (
        "fill"
        if not before[0]
        else "delete"
        if not after[0]
        else "refit"
        if before[0] == after[0]
        else "swap"
    )


def commission(directory, runs, blocks):
    records = read(directory / "commission.json")
    result = {}
    for c, run in runs.items():
        maxerr = 0.0
        n = 0
        for a, rec in records[c].items():
            if a == "base":
                assert rec is None
                continue
            p = r16.warm_select(run.raw, False)
            terms = (
                run.paths[a].terms
                if a in run.paths
                else TRIPLES
                if a in ("bank", "fixed_fit")
                else ()
            )
            subset(
                rec,
                dict(
                    anchor_id=run.a,
                    ranked_parent_id=p,
                    arrived_warm_block_ids=run.arrived,
                    pending_warm_block_ids=run.pending,
                    arrived_warm_valid_rows=sum(
                        int(blocks[t].counts.sum()) for t in run.arrived
                    ),
                ),
            )
            expected = [INDEX[g] for g in terms]
            assert rec["eligible_physical_ids"] in (expected, [0, *expected]), (
                a,
                rec["eligible_physical_ids"],
                expected,
            )
            err = max(abs(run.raw - np.array(rec["original_scores_at_cut"])))
            assert err < 2e-8
            maxerr = max(maxerr, err)
            n += len(run.raw)
            if a == "fixed_fit":
                pair_state(rec, "selected_residual", run.fixed)
            else:
                assert rec["selected_residual_id"] is None
        result[c] = dict(
            anchor_id=run.a,
            ranked_pair=p,
            fixed_id=INDEX[run.fixed[0]],
            fixed_coefficient=run.fixed[1],
            original_warm_scores=n,
            max_warm_score_error=maxerr,
            warm_arrivals=len(run.arrived),
            warm_pending=run.pending,
        )
    return result


def compare_panels(directory, blocks, runs):
    paths = {c: [] for c in CLOCKS}
    stats = Counter()
    errors = Counter()
    hashes = {}
    weights = defaultdict(list)
    with gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as f:
        for rec in csv.DictReader(f):
            weights[rec["clock"], int(rec["block"])].append(float(rec["weight"]))
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as f:
        reader = csv.DictReader(f)
        for (c, t), group in itertools.groupby(
            reader, lambda r: (r["clock"], int(r["block"]))
        ):
            b = blocks[t]
            run = runs[c]
            rows = list(group)
            h = hashlib.sha256()
            p = {}
            shadow = {}
            assert len(rows) == len(b.dates) and len(paths[c]) == t
            for i, r in enumerate(rows):
                subset(
                    r,
                    dict(
                        timestamp=b.dates[i].isoformat(),
                        issue_time=b.dates[0].isoformat(),
                        direction=b.direction[i],
                        cell=str(b.cells[i]),
                        month=r12.name(b.mid),
                        phase="warm" if t < WARM else "scored",
                        y="" if b.outcome[i] < 0 else str(b.outcome[i]),
                    ),
                )
            for field in rows[0]:
                if field.startswith("p_"):
                    a = field[2:]
                    kind = "served"
                    expect = run.forecasts[t][a]
                elif field.startswith("shadow_"):
                    old = field.startswith("shadow_inc_")
                    a = field[11:] if old else field[7:]
                    kind = "incumbent_shadow" if old else "nominee_shadow"
                    s = run.paths[a].steps[t - WARM] if t >= WARM else None
                    expect = (
                        None
                        if s is None or s["shadow"] is None
                        else run.forecasts[t][a]
                        if old
                        else s["shadow_p"]
                    )
                else:
                    continue
                if expect is None:
                    assert all(r[field] == "" for r in rows)
                    continue
                observed = np.array([float(r[field]) for r in rows])
                delta = float(np.max(abs(observed - expect[b.cells])))
                assert delta < 3e-12, (c, t, field, delta)
                errors[field] = max(errors[field], delta)
                stats[kind] += len(rows)
                if kind == "served":
                    p[a] = observed
                elif kind == "incumbent_shadow":
                    assert np.array_equal(observed, p[a])
                elif kind == "nominee_shadow":
                    shadow[a] = observed
            for arr in p.values():
                h.update(arr.astype(">f8").tobytes())
            if t >= WARM:
                h.update(np.asarray(weights[c, t], dtype=">f8").tobytes())
            for a in GATES:
                if a in shadow:
                    for arr in (shadow[a], p[a]):
                        h.update(arr.astype(">f8").tobytes())
            assert set(p) == set(LABELS)
            paths[c].append(p)
            hashes[c, t] = h.hexdigest()
    assert all(len(v) == len(blocks) for v in paths.values())
    return paths, dict(verified_values=stats, max_abs_probability_error=errors), hashes


def tables(directory, runs):
    total = 0
    seen = set()
    largest = coeff = 0.0
    locations = Counter()
    with gzip.open(directory / "candidate_losses.csv.gz", "rt", newline="") as f:
        for (c, t, a), group in itertools.groupby(
            csv.DictReader(f), lambda r: (r["clock"], int(r["block"]), r["policy"])
        ):
            run = runs[c]
            assert (c, t, a) not in seen
            seen.add((c, t, a))
            ref = (
                run.fixed_search
                if a == "fixed_fit"
                else run.paths[a].steps[t - WARM]["rank"]
            )
            assert ref is not None
            by_tuple = defaultdict(list)
            for (g, beta), loss in ref["table"].items():
                by_tuple[INDEX[g]].append((beta, loss))
            actual = defaultdict(list)
            for row in group:
                current = int(row["tuple_id"])
                actual[current].append(
                    (float(row["coefficient"]), float(row["loss_nats"]))
                )
            assert actual.keys() == by_tuple.keys(), (c, t, a)
            for j in sorted(actual):
                for (v, x), (beta, target) in zip(
                    sorted(actual[j]), sorted(by_tuple[j]), strict=True
                ):
                    diff = abs(v - beta)
                    err = abs(x - target)
                    assert diff < 3e-12 and err < 2e-8, (c, t, a, j, diff, err)
                    largest = max(largest, err)
                    coeff = max(coeff, diff)
                    total += 1
            if ref["optima"] is not None:
                for beta, dl, dr in zip(
                    ref["optima"],
                    ref["endpoints"]["left"],
                    ref["endpoints"]["right"],
                    strict=True,
                ):
                    locations[
                        "no_valid"
                        if not ref["valid"]
                        else "left"
                        if dl >= 0
                        else "right"
                        if dr <= 0
                        else "interior"
                    ] += 1
                    assert not ref["valid"] or (
                        (dl >= 0 and beta == -1)
                        or (dr <= 0 and beta == 1)
                        or (dl < 0 < dr and -1 <= beta <= 1)
                    )
    want = {
        (c, s["t"], a)
        for c, r in runs.items()
        for a, h in r.paths.items()
        for s in h.steps
        if s["rank"] is not None
    }
    assert {k for k in seen if k[2] != "fixed_fit"} == want
    bank_rows = 0
    bank_err = 0.0
    with gzip.open(directory / "bank_weights.csv.gz", "rt", newline="") as f:
        rr = csv.DictReader(f)
        for c, run in runs.items():
            for t, day in enumerate(run.bank, WARM):
                catalog = [EMPTY, *[(g, beta) for g in TRIPLES for beta in FINE]]
                for i, ((term, beta), weight) in enumerate(
                    zip(catalog, day["weights"], strict=True)
                ):
                    row = next(rr)
                    subset(
                        row,
                        dict(
                            clock=c,
                            block=str(t),
                            month=r12.name(run.months[t].mid),
                            expert_index=str(i),
                            tuple_id=str(INDEX[term]),
                        ),
                    )
                    assert float(row["coefficient"]) == beta
                    diff = abs(float(row["weight"]) - weight)
                    assert diff < 2e-10, (c, t, i, diff)
                    bank_rows += 1
                    bank_err = max(bank_err, diff)
        assert next(rr, None) is None
    return dict(
        searches=len(want),
        candidate_entries=total,
        max_candidate_loss_error=largest,
        max_coefficient_error=coeff,
        fitted_by_boundary=locations,
        checked_bank_weights=bank_rows,
        max_weight_error=bank_err,
    )


def issues(directory, blocks, runs, cal, hashes):
    counts = Counter()
    reviews = Counter()
    used = Counter()
    discard = Counter()
    trace = []
    fps = {c: hashlib.sha256() for c in CLOCKS}
    cuts = read(directory / "commission.json")

    def compact(obj):
        return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()

    with gzip.open(directory / "issues.jsonl.gz", "rt") as f:
        for line in f:
            row = json.loads(line)
            c = row["clock"]
            t = row["block"]
            gap = CLOCKS[c]
            r = runs[c]
            ord_ = row["kind"] == "issue"
            trace.append((c, row["kind"], t))
            due = (t - gap if t >= gap else None) if ord_ else t
            assert row["due"] == due and row["month"] == r12.name(blocks[t].mid)
            if ord_ and t == WARM:
                fps[c].update(compact(cuts[c]))
            fps[c].update(compact(row))
            if ord_:
                assert hashes[c, t] == row["panel_sha256"]
                subset(
                    row,
                    dict(
                        phase="warm" if t < WARM else "scored",
                        issue_time=blocks[t].dates[0].isoformat(),
                        pending_origins=list(
                            range(0 if due is None else due + 1, t + 1)
                        ),
                    ),
                )
                subset(row["history"], cal[c][t])
                for a, d in row["arms"].items():
                    h = r.paths.get(a)
                    s = h.steps[t - WARM] if h and t >= WARM else None
                    inc = (
                        s["served"]
                        if s
                        else r.fixed
                        if a == "fixed_fit" and t >= WARM
                        else None
                        if a == "bank" and t >= WARM
                        else EMPTY
                    )
                    pair_state(d, "incumbent", inc)
                    anchor = r.a if a != "base" and t >= WARM else None
                    assert d["anchor_id"] == anchor
                    new = None if not s or s["active"] != t else s["shadow"]
                    pair_state(d, "nominee", new)
                    pair_state(d, "shadow", s["shadow"] if s else None)
                    assert d["pending_review_block"] == (s["active"] if s else None)
                    if s and s["shadow"] is not None:
                        subset(
                            d,
                            dict(
                                review_origin=s["active"],
                                shadow_index=s["shadow_index"],
                            ),
                        )
                    else:
                        assert d["review_origin"] is None and d["shadow_index"] is None
                    rank = s["rank"] if s else None
                    logged = d["ranking"]
                    if rank is None:
                        assert logged is None
                    else:
                        before = s["before"]
                        winner = rank["winner"]
                        pair_state(logged, "incumbent", before)
                        pair_state(logged, "winner", winner)
                        subset(
                            logged,
                            dict(
                                block_id=t,
                                history_block_ids=rank["history"],
                                history_valid_rows=rank["valid"],
                                neighborhood_size=len(rank["table"]),
                                strict=rank["strict"],
                            ),
                        )
                        for k, state in (("incumbent", before), ("winner", winner)):
                            close(logged[k + "_loss"], rank["table"][state], 2e-8)
                            close(
                                logged[k + "_rounded_loss"],
                                round(rank["table"][state], 10),
                                2e-8,
                            )
                    if a == "immediate" and s and s["served"] != s["before"]:
                        note = d["immediate_edit"]
                        pair_state(note, "old", s["before"])
                        pair_state(note, "new", s["served"])
                        subset(
                            note,
                            dict(
                                action=act(s["before"], s["served"]),
                                effective_issue_id=t,
                            ),
                        )
                    else:
                        assert d["immediate_edit"] is None
            for a, v in row["release"].items():
                if due is None:
                    assert v is None
                    continue
                b = blocks[due]
                subset(
                    v,
                    dict(
                        block_id=due,
                        row_count=len(b.dates),
                        valid_count=int(b.counts.sum()),
                        terminal=not ord_,
                    ),
                )
                step = (
                    next((e for e in r.paths[a].settlements if e["panel"] == due), None)
                    if a in r.paths
                    else None
                )
                if step is None:
                    assert v["review"] is None and v["progress"] is None
                    continue
                h = r.paths[a]
                rev = next(q for q in h.reviews if q.origin == step["origin"])
                progress = v["progress"]
                note = v["review"]
                ap = step["applied"]
                subset(
                    progress,
                    dict(
                        origin=rev.origin,
                        block_id=due,
                        used=ap,
                        discarded=not ap,
                        shadow_index=list(rev.shadow).index(due) + 1,
                    ),
                )
                pair_state(progress, "incumbent", rev.old)
                pair_state(progress, "nominee", rev.new)
                if ap:
                    used[c, a] += 1
                    for k, v_ in (
                        ("incumbent_loss", step["old_nats"]),
                        ("challenger_loss", step["new_nats"]),
                        ("gain", step["gain"]),
                        ("cumulative_gain", step["cumulative"]),
                    ):
                        close(progress[k], v_, 2e-8)
                    subset(
                        progress,
                        dict(
                            panels_used=step["evidence"],
                            cumulative_valid=sum(
                                int(blocks[x].counts.sum())
                                for x in rev.applied[: step["evidence"]]
                            ),
                        ),
                    )
                else:
                    discard[c, a] += 1
                    assert all(
                        progress[k] is None
                        for k in (
                            "incumbent_loss",
                            "challenger_loss",
                            "gain",
                            "cumulative_gain",
                        )
                    )
                if step["end"] is None:
                    assert note is None
                    continue
                reason = {
                    "positive": "upper",
                    "negative": "lower",
                    "timeout": "horizon",
                    "terminal_censored": "terminal_censored",
                }[rev.decision]
                counts[c, a, reason] += 1
                reviews[reason] += 1
                confirm = rev.decision == "positive"
                install = confirm and ord_
                subset(
                    note,
                    dict(
                        origin=rev.origin,
                        block_id=due,
                        cumulative_valid=rev.labels,
                        panels_used=len(rev.applied),
                        shadow_issues=len(rev.shadow),
                        issued_issue_ids=list(rev.shadow),
                        threshold=THRESHOLD,
                        discarded_issue_ids=sorted(set(rev.shadow) - set(rev.applied)),
                        reason=reason,
                        qualified=confirm,
                        installed=install,
                        effective_issue_id=rev.effect,
                        terminal=rev.terminal,
                        action=act(rev.old, rev.new) if install else None,
                    ),
                )
                close(note["cumulative_gain"], rev.total, 2e-8)
    N = len(blocks)
    assert trace == [
        (c, typ, t)
        for c, gap in CLOCKS.items()
        for typ, t in [
            *[("issue", t) for t in range(N)],
            *[("terminal", t) for t in range(N - gap, N)],
        ]
    ]
    fps = {c: h.hexdigest() for c, h in fps.items()}
    assert fps == read(directory / "execution_receipt.json")["forecast_fingerprints"]
    return dict(
        forecast_fingerprints=fps,
        reviews_by_reason=reviews,
        applied_shadows=sum(used.values()),
        discarded_shadows=sum(discard.values()),
        by_clock={
            c: {
                a: dict(
                    used=used[c, a],
                    discarded=discard[c, a],
                    reasons={reason: counts[c, a, reason] for reason in reviews},
                    installations=len(r.paths[a].changed),
                )
                for a in GATES
            }
            for c, r in runs.items()
        },
    )


def audit_fits(directory, runs):
    peak = loss_err = 0.0
    seen = set()
    num = 0
    cost_num = 0
    for artifact in ("candidate_fits.csv.gz", "warm_fit_losses.csv.gz"):
        with gzip.open(directory / artifact, "rt", newline="") as f:
            for (c, t, a), group in itertools.groupby(
                csv.DictReader(f), lambda x: (x["clock"], int(x["block"]), x["policy"])
            ):
                run = runs[c]
                fix = a == "fixed_fit"
                r = run.fixed_search if fix else run.paths[a].steps[t - WARM]["rank"]
                terms = TRIPLES if fix else run.paths[a].terms
                assert r and r["optima"] is not None and (artifact, c, t, a) not in seen
                seen.add((artifact, c, t, a))
                if artifact == "candidate_fits.csv.gz":
                    for i, (g, row) in enumerate(zip(terms, group, strict=True)):
                        beta = float(row["coefficient"])
                        delta = abs(beta - r["optima"][i])
                        assert int(row["tuple_id"]) == INDEX[g] and delta < 3e-12
                        s = (g, r["optima"][i]) if r["optima"][i] != 0 else EMPTY
                        err = abs(float(row["loss_nats"]) - r["table"][s])
                        assert err < 2e-8
                        peak = max(peak, delta)
                        loss_err = max(loss_err, err)
                        num += 1
                else:
                    assert fix
                    for (state, expected_loss), row in zip(
                        sorted(r["table"].items()), group, strict=True
                    ):
                        assert int(row["tuple_id"]) == INDEX[state[0]]
                        close(float(row["coefficient"]), state[1], 3e-12)
                        close(float(row["loss_nats"]), expected_loss, 2e-8)
                        cost_num += 1
    want = {
        ("candidate_fits.csv.gz", c, s["t"], a)
        for c, r in runs.items()
        for a, h in r.paths.items()
        for s in h.steps
        if s["rank"] and s["rank"]["optima"] is not None
    }
    for c in CLOCKS:
        for artifact in ("candidate_fits.csv.gz", "warm_fit_losses.csv.gz"):
            want.add((artifact, c, WARM, "fixed_fit"))
    assert want == seen
    return dict(
        physical_optima=num,
        warm_candidate_losses=cost_num,
        max_abs_error_coefficient=peak,
        max_loss_error=loss_err,
    )


def native_costs(directory, blocks, runs):
    snapshots = (
        "last_warm_issue",
        "cut_after_due_release_before_first_scored_head_issue",
        "first_scored_issue_after_commission",
        "last_scored_issue",
        "after_terminal",
    )
    rec = read(directory / "work.json")
    summary = {}
    rows = [len(b.dates) for b in blocks]
    valid = [int(b.counts.sum()) for b in blocks]
    N = len(rows)
    for c, run in runs.items():
        gap = CLOCKS[c]
        summary[c] = {}
        for a in (*GATES, "immediate", "base", "anchor", "fixed_fit", "bank"):
            h = run.paths.get(a)
            fixed = a == "fixed_fit"
            bank = a == "bank"
            base = a == "base"
            cut = False
            queue = {}
            window = []
            archive = []
            vectors = []
            current = EMPTY
            foo = {"warm": Counter(), "scored": Counter(), "cut_work": Counter()}
            nterms = h.terms if h else TRIPLES if fixed or bank else ()
            count = len(nterms)
            static = 16 * len(PAIRS) + 8 * 381 * int(not base)
            sizebank = 1 + 8 * count
            pk = static
            pp = pr = ph = pa = pc = pb = workspace = 0

            def memory():
                return (
                    sum(queue.values()),
                    36 * sum(rows[k] for k in window),
                    36 * sum(rows[k] for k in archive),
                    8 * sizebank * len(vectors),
                )

            def peak():
                nonlocal pk, pp, pr, ph, pa, pb
                p, hb, ab, bb = memory()
                pk = max(pk, static + p + hb + ab + bb)
                pp = max(pp, p)
                ph = max(ph, hb)
                pa = max(pa, ab)
                pb = max(pb, bb)
                pr = max(pr, sum(rows[i] for i in queue))

            def coarse(k, scope, n, m, degree, anch):
                nonlocal workspace
                k[scope + "_candidate_rows"] += n * (4 * m + 1)
                if not n:
                    return
                for field, total in (
                    ("base_losses", n),
                    ("anchor_products", n * bool(anch)),
                    ("pair_products", n * m),
                    ("sign_multiplications", n * m * (degree - 1)),
                    ("offset_losses", 4 * n),
                    ("contraction_terms", 2 * n * m),
                ):
                    k[scope + "_" + field] += total
                workspace = max(
                    workspace,
                    n * (60 + bool(anch))
                    + n * m
                    + 48 * n
                    + 16
                    + 16 * m
                    + 8 * (1 + 4 * m),
                )

            def fine(k, n):
                nonlocal workspace
                m = count
                k["fine_grid_valid_entries"] += n * (1 + 8 * m)
                if not n:
                    return
                k.update(
                    fine_base_losses=n,
                    fine_anchor_products=n * bool(run.a),
                    fine_case_products=n * m,
                    fine_sign_multiplications=2 * n * m,
                    fine_offset_losses=8 * n,
                    fine_projection_terms=4 * m * n,
                )
                workspace = max(workspace, 148 * n + n * m + 40 + 96 * m)

            def fitted(k, r, discount):
                nonlocal workspace
                n = r["valid"]
                m = count
                k.update(fit_calls=1, fit_valid_rows=n, fit_physical_tuples=m)
                if not n:
                    return
                k.update(
                    fit_anchor_products=n * bool(run.a),
                    fit_base_losses=n,
                    fit_incumbent_loss_rows=n * bool(r["inc"][0]),
                )
                if not m:
                    return
                v = np.concatenate(
                    [
                        (
                            np.log(run.months[t].base)
                            - np.log1p(-run.months[t].base)
                            + run.anchor
                        )[blocks[t].counts.sum(axis=1) > 0]
                        for t in r["history"]
                    ]
                )
                G = len(np.unique(v))
                low = r["endpoints"]["left"] >= 0
                high = (~low) & (r["endpoints"]["right"] <= 0)
                inside = ~(low | high)
                ev = 2 * m + 41 * int(inside.sum())
                chunk = max(1, min(m, 262144 // max(n, G)))
                k.update(
                    fit_grouped_logits=G,
                    fit_sign_multiplications=n * m * (len(nterms[0]) - 1),
                    fit_y_sign_products=n * m,
                    fit_weighted_signed_reductions=n * m,
                    fit_group_tuple_cells=G * m,
                    fit_column_groups=math.ceil(m / chunk),
                    fit_lower_terms=int(low.sum()),
                    fit_upper_terms=int(high.sum()),
                    fit_interior_terms=int(inside.sum()),
                    fit_derivative_evaluations=ev,
                    fit_derivative_group_cells=G * ev,
                    fit_bisect_steps=41 * int(inside.sum()),
                    fit_objective_cells=G * m,
                )
                workspace = max(
                    workspace,
                    68 * n
                    + 40 * G
                    + n * chunk
                    + 8 * chunk
                    + 24 * G * chunk
                    + 16 * m
                    + 8 * n * int(discount),
                )

            def bank_add(k, u):
                v = valid[u]
                fine(k, v)
                k.update(
                    bank_score_blocks=1,
                    bank_score_valid_rows=v,
                    bank_vectors_appended=1,
                )
                if len(vectors) == 4:
                    vectors.pop(0)
                    k["bank_vectors_evicted"] += 1
                vectors.append(u)

            def check(label):
                ob = rec["clocks"][c][label]["arms"][a]
                pe, hi, ar, bv = memory()
                for key, meter in foo.items():
                    assert set(meter) <= set(ob[key]), (
                        a,
                        key,
                        set(meter) - set(ob[key]),
                    )
                    for field, num in ob[key].items():
                        assert meter[field] == num, (
                            c,
                            a,
                            label,
                            key,
                            field,
                            num,
                            meter[field],
                        )
                subset(
                    ob,
                    dict(
                        anchor_id=run.a if cut and not base else None,
                        incumbent_id=INDEX[current[0]],
                        eligible_physical_ids=[INDEX[t] for t in nterms] if cut else [],
                        history_block_ids=window,
                        bank_history_ids=vectors,
                        pending_blocks=list(queue),
                        pending_rows=sum(rows[i] for i in queue),
                        pending_payload_bytes=pe,
                        peak_pending_payload_bytes=pp,
                        peak_pending_rows=pr,
                        peak_cut_numeric_bytes=pc,
                        history_numeric_bytes=hi,
                        peak_history_numeric_bytes=ph,
                        archive_bytes=ar,
                        peak_archive_bytes=pa,
                        bank_vector_bytes=bv,
                        peak_bank_vector_bytes=pb,
                        bank_entries=sizebank if cut and bank else 0,
                        static_array_bytes=static,
                        state_array_bytes=static + pe + hi + ar + bv,
                        peak_state_array_bytes=pk,
                        peak_group_workspace_bytes=workspace,
                        terminal=label == snapshots[-1],
                    ),
                )
                close(ob["incumbent_coef"], current[1], 3e-12)

            def release(t, terminal):
                nonlocal current
                n = rows[t]
                v = valid[t]
                k = foo["warm" if t < WARM else "scored"]
                if not cut and not base:
                    coarse(k, "raw", v, len(PAIRS), 2, 0)
                    k.update(raw_score_blocks=1, score_decay_entries=381)
                    if fixed:
                        archive.append(t)
                        k.update(
                            warm_archive_blocks=1,
                            warm_archive_rows=n,
                            warm_archive_bytes=36 * n,
                        )
                if bank and cut:
                    bank_add(k, t)
                elif h or bank:
                    if len(window) == 4:
                        u = window.pop(0)
                        k.update(
                            window_evicted_blocks=1, window_evicted_bytes=36 * rows[u]
                        )
                    window.append(t)
                    k.update(
                        window_appended_blocks=1,
                        window_appended_rows=n,
                        window_appended_bytes=36 * n,
                    )
                step = (
                    next((e for e in h.settlements if e["panel"] == t), None)
                    if h
                    else None
                )
                if step:
                    pref = "used" if step["applied"] else "discarded"
                    for col, val in (("panels", 1), ("rows", n), ("valid_rows", v)):
                        k[pref + "_shadow_" + col] += val
                    if step["applied"]:
                        k.update(review_loss_rows=2 * v, zero_valid_reviews=int(v == 0))
                    if step["end"]:
                        pos = step["end"] == "positive"
                        installed = pos and not terminal
                        k.update(
                            reviews=1,
                            qualified_reviews=int(pos),
                            installations=int(installed),
                            terminal_qualified_uninstalled=int(pos and terminal),
                        )
                        k[
                            {
                                "positive": "upper_crossings",
                                "negative": "lower_crossings",
                                "timeout": "horizon_stops",
                                "terminal_censored": "terminal_censored",
                            }[step["end"]]
                        ] += 1
                        if installed:
                            review = next(
                                x for x in h.reviews if x.origin == step["origin"]
                            )
                            k[
                                {
                                    "fill": "fills",
                                    "refit": "refits",
                                    "delete": "deletions",
                                    "swap": "swaps",
                                }[act(current, review.new)]
                            ] += 1
                            current = review.new
                k.update(
                    release_blocks=1,
                    released_rows=n,
                    valid_rows=v,
                    missing_rows=n - v,
                    terminal_releases=int(terminal),
                )
                del queue[t]
                peak()

            for t in range(N):
                if t >= gap:
                    release(t - gap, False)
                if t == WARM:
                    check(snapshots[1])
                    cut = True
                    if not base:
                        static += 8 * count * (len(nterms[0]) if count else 0)
                        k = foo["cut_work"]
                        k["original_ranking_entries"] = 381
                        if fixed:
                            r = run.fixed_search
                            assert archive == run.arrived
                            k.update(
                                archive_reread_blocks=len(archive),
                                archive_reread_rows=sum(rows[u] for u in archive),
                                archive_reread_valid=r["valid"],
                                archive_reread_bytes=36 * sum(rows[u] for u in archive),
                                archive_released_bytes=36
                                * sum(rows[u] for u in archive),
                                ranked_representations=len(r["table"]),
                                ranked_entries=len(r["table"]),
                            )
                            fitted(k, r, True)
                            peak()
                            pc = static + sum(memory())
                            archive.clear()
                            current = run.fixed
                        elif bank:
                            static += 8 * sizebank
                            for u in window:
                                bank_add(k, u)
                            peak()
                            pc = static + sum(memory())
                            window.clear()
                        else:
                            pc = static + sum(memory())
                k = foo["warm" if t < WARM else "scored"]
                n = rows[t]
                incoming = 35 * n * int(h is not None or bank or t < WARM and not base)
                if t >= WARM:
                    k.update(
                        served_anchor_products=n * int(not base and bool(run.a)),
                        forecast_sign_multiplications=n * int(not base and bool(run.a)),
                    )
                    if h:
                        s = h.steps[t - WARM]
                        r = s["rank"]
                        assert current == s["before"]
                        if r is not None:
                            assert r["history"] == window
                            nrow = sum(rows[u] for u in window)
                            k.update(
                                history_searches=1,
                                history_reread_blocks=len(window),
                                history_reread_rows=nrow,
                                history_reread_valid_rows=r["valid"],
                                history_reread_bytes=36 * nrow,
                                ranked_representations=len(r["table"]),
                                ranked_entries=len(r["table"]),
                            )
                            if h.resolution == "fit":
                                fitted(k, r, False)
                            elif h.resolution == "fine":
                                fine(k, r["valid"])
                            else:
                                coarse(k, "history", r["valid"], count, 3, run.a)
                        current = s["served"]
                        if a == "immediate" and s["before"] != current:
                            k["immediate_edits"] += 1
                        if s["active"] == t:
                            k["nominations"] += 1
                        if s["shadow"] is not None:
                            z = s["shadow"][0]
                            k.update(
                                shadow_panels=1,
                                shadow_rows=n,
                                shadow_rows_issued=n,
                                shadow_residual_products=n * bool(z),
                                forecast_sign_multiplications=n * max(0, len(z) - 1),
                            )
                            incoming += 16 * n
                        elif s["active"] is not None:
                            k["shadow_issues_rejected_at_cap"] += 1
                    elif bank:
                        k.update(
                            bank_weight_rebuilds=1,
                            bank_history_weight_reads=sizebank * len(vectors),
                            bank_weights_normalized=sizebank,
                            bank_expert_case_rows=n * sizebank,
                            bank_offset_probability_rows=8 * n,
                            bank_weight_contractions=16 * n * count,
                            bank_issue_sign_multiplications=2 * n * count,
                        )
                    if not bank:
                        g = current[0]
                        k.update(
                            served_nonempty_term_rows=n
                            * (int(bool(run.a) and not base) + bool(g)),
                            served_residual_products=n * bool(g),
                            forecast_sign_multiplications=n * max(0, len(g) - 1),
                        )
                queue[t] = incoming
                k.update(
                    issue_blocks=1,
                    issued_rows=n,
                    base_probability_reads=n,
                    validated_input_signs=27 * n,
                    pending_payload_bytes_written=incoming,
                )
                peak()
                if t == WARM - 1:
                    check(snapshots[0])
                if t == WARM:
                    check(snapshots[2])
            check(snapshots[3])
            for u in range(N - gap, N):
                release(u, True)
            check(snapshots[4])
            summary[c][a] = dict(
                peak_numeric_bytes=pk,
                peak_workspace_bytes=workspace,
                peak_bank_vector_bytes=pb,
                peak_pending_bytes=pp,
                peak_archive_bytes=pa,
                peak_history_bytes=ph,
            )
    return summary


def prior_equivalence(runs, blocks):
    result = {}
    for c, r in runs.items():
        old = r16.replay(r.months, CLOCKS[c], cut=WARM)
        h = old.paths["flat"]
        new = r.paths["coarse1"]

        def state(local):
            if local is None:
                return None
            if local == 0:
                return EMPTY
            g, b = h.ids[local]
            return (g, COARSE[b])

        assert old.a == r.a
        maximum = 0.0
        for t, (previous, current) in enumerate(
            zip(old.forecasts, r.forecasts, strict=True)
        ):
            d = float(np.max(np.abs(previous["flat"] - current["coarse1"])))
            maximum = max(maximum, d)
            assert d < 1e-15
            if t < WARM:
                continue
            a = h.steps[t - WARM]
            b = new.steps[t - WARM]
            assert state(a.served) == b["served"] and state(a.nominee) == (
                b["shadow"] if b["active"] == t else None
            )
            assert a.open_origin == b["active"]
            assert (a.ranking is None) == (b["rank"] is None)
            if a.ranking is not None:
                rank = b["rank"]
                assert (
                    a.ranking["window"] == rank["history"]
                    and a.ranking["strict"] == rank["strict"]
                )
                assert set(rank["table"]) == {state(i) for i in range(len(h.ids))}
                for i, loss in enumerate(a.ranking["loss"]):
                    close(float(loss), rank["table"][state(i)], 2e-8)
                if a.ranking["strict"]:
                    assert state(a.ranking["best"]) == rank["winner"]

        assert len(h.reviews) == len(new.reviews)
        for a, b in zip(h.reviews, new.reviews, strict=True):
            subset(
                a,
                dict(
                    origin=b.origin,
                    qualified=b.decision == "positive",
                    installed=b.effect is not None,
                    terminal=b.terminal,
                    effective=b.effect,
                ),
            )
            close(a["gain"], b.total, 2e-8)
        result[c] = dict(
            checked_all_units=sum(len(b.dates) for b in blocks),
            checked_scored_units=sum(len(b.dates) for b in blocks[WARM:]),
            candidate_windows=sum(s.ranking is not None for s in h.steps),
            ranked_states=sum(len(s.ranking["loss"]) for s in h.steps if s.ranking),
            reviews=len(h.reviews),
            max_probability_difference=maximum,
        )
    return result


def custody(directory):
    registration = HERE / "protocol_lock.json"
    base = HERE / "source/source_lock.json"
    source_impl = base.parent / "implementation_lock.json"
    proto = ROUND / "prototype/model_lock.json"
    seal = HERE / "implementation_lock.json"
    locks = (base, registration, source_impl, proto, seal)
    for lock in locks:
        for name, expected in read(lock)["sha256"].items():
            assert digest(ROOT / name) == expected, (lock, name)
    locked = read(seal)
    assert (
        digest(seal)
        == "d27cbfec790a36dc6a103dfc21eb47c77535ec976e838d7896607b26bebf2c62"
    )
    assert (
        digest(registration) == locked["registration_sha256"]
        and digest(source_impl) == locked["source_lock_sha256"]
        and digest(proto) == locked["model_lock_sha256"]
    )
    assert (
        digest(ROUND / "prototype/shared_model.zip") == locked["model_package_sha256"]
    )
    archive = HERE / "execution_files.zip"
    assert digest(archive) == locked["package_sha256"]
    with ZipFile(archive) as z:
        for name, expected in locked["sha256"].items():
            if not name.endswith(".gz"):
                assert hashlib.sha256(z.read(name)).hexdigest() == expected
    rec = read(directory / "execution_receipt.json")
    subset(
        rec,
        dict(
            identical_passes=3,
            implementation_lock_sha256=digest(seal),
            protocol_lock_sha256=digest(registration),
        ),
    )
    for n, val in rec["sha256"].items():
        assert digest(directory / n) == val
    src = read(base.parent / "source_receipt.json")
    timeline = [
        read(base)["locked_utc"],
        read(registration)["locked_utc"],
        src["request_setup_utc"],
        src["response_file_mtime_utc"],
        src["preserved_utc"],
        read(source_impl)["locked_utc"],
        locked["locked_utc"],
        rec["started_utc"],
        rec["finished_utc"],
    ]
    dates = list(map(datetime.fromisoformat, timeline))
    assert (
        dates == sorted(dates)
        and datetime.fromisoformat(read(proto)["locked_utc"]) <= dates[-3]
    )
    repeat = read(directory / "reproduction.json")
    assert repeat["verified"] and repeat["original_execution_receipt_sha256"] == digest(
        directory / "execution_receipt.json"
    )
    other = repeat["second_execution_receipt"]
    assert (
        other["identical_passes"] == 3
        and other["forecast_fingerprints"] == rec["forecast_fingerprints"]
        and set(rec["deterministic"]) <= set(repeat["byte_identical_sha256"])
    )
    for key, val in repeat["byte_identical_sha256"].items():
        assert digest(directory / key) == val and (
            key not in rec["deterministic"]
            or other["sha256"][key] == rec["sha256"][key] == val
        )
    return rec, dict(
        locks={str(p.relative_to(ROUND)): digest(p) for p in locks},
        registered_inputs=len(locked["sha256"]),
        verified_input_digests=sum(len(read(p)["sha256"]) for p in locks),
        original_execution_sha256=digest(directory / "execution_receipt.json"),
        reproduction_sha256=digest(directory / "reproduction.json"),
        byte_identical_artifacts=len(repeat["byte_identical_sha256"]),
        results_sha256=digest(directory / "results.json"),
    )


def verify_service(directory, runs, blocks):
    meta = read(directory / "mechanism.json")
    for key in ("input_sha256", "output_sha256"):
        for n, v in meta[key].items():
            assert digest(directory / n) == v
    heads = (*GATES, "immediate", "fixed_fit", "anchor", "base")

    def effects(r, from_, to, old, new):
        before = []
        after = []
        settled = changed = valid_changed = n = 0
        first = None
        for t in range(from_, to):
            m = r.months[t]
            b = blocks[t]
            previous = issued(m, r.anchor, old)
            v = issued(m, r.anchor, new)
            delta = np.abs(previous[b.cells] - v[b.cells]) > 1e-12
            n += len(b.dates)
            settled += int(m.counts.sum())
            changed += int(delta.sum())
            valid_changed += int((delta & (b.outcome >= 0)).sum())
            if first is None and delta.any():
                i = int(np.flatnonzero(delta)[0])
                first = (b.dates[i].isoformat(), b.direction[i])
            before.append(r15.table_loss(previous, m.counts))
            after.append(r15.table_loss(v, m.counts))
        a = math.fsum(before)
        b = math.fsum(after)
        return dict(
            months=to - from_,
            intended=n,
            settled=settled,
            missing=n - settled,
            old_nats=a,
            new_nats=b,
            gain_nats=a - b,
            changed_issued=changed,
            changed_valid=valid_changed,
            first_changed_stamp=first[0] if first else "",
            first_changed_direction=first[1] if first else "",
        )

    def fields(rec, expected):
        for k, v in expected.items():
            if isinstance(v, float):
                close(float(rec[k]), v, 2e-8)
            else:
                assert rec[k] == str(v), (k, rec[k], v)

    def csv_rows(name):
        with (directory / name).open(newline="") as f:
            return list(csv.DictReader(f))

    periods = csv_rows("state_runs.csv")
    rr = csv_rows("review_service.csv")
    stages = csv_rows("stage_service.csv")
    totals = Counter()
    for c, r in runs.items():
        for a in heads:
            h = r.paths.get(a)
            states = (
                [s["served"] for s in h.steps]
                if h
                else [r.fixed if a == "fixed_fit" else EMPTY] * SCORE
            )
            loc = [
                WARM + i for i, v in enumerate(states) if i == 0 or v != states[i - 1]
            ]
            events = {ev["at"]: ev for ev in h.changed} if h else {}
            gains = []
            loss = []
            sel = [p for p in periods if (p["clock"], p["arm"]) == (c, a)]
            for rec, t, end in zip(sel, loc, (*loc[1:], WARM + SCORE), strict=True):
                old = states[t - WARM - 1] if t > WARM else EMPTY
                cur = states[t - WARM]
                kind = (
                    "commission"
                    if t not in events
                    else "immediate"
                    if a == "immediate"
                    else "gated"
                )
                fields(
                    rec,
                    dict(
                        residual_id=INDEX[cur[0]],
                        residual_coef=cur[1],
                        previous_id=INDEX[old[0]],
                        previous_coef=old[1],
                        start_block=t,
                        end_block=end - 1,
                        cause=kind,
                    ),
                )
                for prefix, j in (("service", end), ("suffix", WARM + SCORE)):
                    ef = effects(r, t, j, old, cur)
                    fields(rec, {prefix + "_" + k: v for k, v in ef.items()})
                    if prefix == "service":
                        loss.append(ef["new_nats"])
                    else:
                        gains.append(ef["gain_nats"])
                totals["state_runs"] += 1
            agg = meta["clocks"][c]["arms"][a]
            close(agg["telescope_gain_nats"], math.fsum(gains), 2e-8)
            close(agg["observed_nats"], math.fsum(loss), 2e-8)
            if not h:
                continue
            for rec in (v for v in rr if (v["clock"], v["arm"]) == (c, a)):
                t = int(rec["origin_block"])
                s = h.steps[t - WARM]
                rank = s["rank"]
                old = rank["inc"]
                new = rank["winner"]
                assert rank["strict"]
                fields(
                    rec,
                    dict(
                        old_id=INDEX[old[0]],
                        old_coef=old[1],
                        new_id=INDEX[new[0]],
                        new_coef=new[1],
                        history_blocks=" ".join(map(str, rank["history"])),
                        historical_gain_nats=rank["table"][old] - rank["table"][new],
                    ),
                )
                if a != "immediate":
                    q = next(x for x in h.reviews if x.origin == t)
                    unused = set(q.shadow) - set(q.applied)
                    fields(
                        rec,
                        dict(
                            validation_gain_nats=q.total,
                            valid_used=q.labels,
                            stages_used=len(q.applied),
                            stages_discarded=len(unused),
                            discarded_uncredited_gain_nats=math.fsum(
                                next(
                                    x["gain"] for x in h.settlements if x["panel"] == v
                                )
                                for v in unused
                            ),
                        ),
                    )
                totals["review_service_rows"] += 1
            for rec, s in zip(
                (v for v in stages if (v["clock"], v["arm"]) == (c, a)),
                h.settlements,
                strict=True,
            ):
                fields(
                    rec,
                    dict(
                        origin_block=s["origin"],
                        issue_block=s["panel"],
                        intended=len(blocks[s["panel"]].dates),
                        settled=s["valid"],
                        used=s["applied"],
                        discarded=not s["applied"],
                        original_old_nats=s["old_nats"],
                        original_new_nats=s["new_nats"],
                        original_gain_nats=s["gain"],
                    ),
                )
                totals["stages"] += 1
    assert (
        totals
        == dict(
            state_runs=len(periods),
            review_service_rows=sum(
                len(h.reviews) if a != "immediate" else len(h.changed)
                for r in runs.values()
                for a, h in r.paths.items()
            ),
            stages=len(stages),
        )
        and len(rr) == totals["review_service_rows"]
    )
    return dict(totals)


def validate(directory):
    assert fixtures()
    execution, chain = custody(directory)
    blocks, src = source()
    src["checked_scored_masks"] = source_masks(directory, blocks)
    domain = read(directory / "domain.json")
    assert domain["axes"] == [23, 3, 1] and set(domain["policies"]) == set(LABELS)
    assert domain["physical_terms"] == [None, *map(list, PHYSICAL[1:])] and domain[
        "entries"
    ] == [None, *[[*p, b] for p in PAIRS for b in COARSE]]
    assert domain["bank_states"] == [
        [0, 0.0],
        *[[INDEX[t], b] for t in TRIPLES for b in FINE],
    ]
    runs = {}
    hist = {}
    for c, lag in CLOCKS.items():
        months, hist[c] = r15.calendar(blocks, lag)
        runs[c] = replay(months, lag)
    p, served, hashes = compare_panels(directory, blocks, runs)
    doc, orders, loss = check_outcome_groups(directory, blocks, p)
    return dict(
        status="passed",
        verifier_sha256=digest(Path(__file__)),
        prior_independent_sha256=digest(PREVIOUS),
        custody=chain,
        source=src,
        method="Preserved raw directional counts and UTC hour grid, independent monthly count replay, original issue-base cell totals, bounded convex derivatives and bisection, exhaustive discrete candidates, direct per-expert likelihood, independent opposing-boundary sequential tests, original row-by-row losses and attained budget and label bounds.",
        commissioning=commission(directory, runs, blocks),
        issued=served,
        issues=issues(directory, blocks, runs, hist, hashes),
        search=tables(directory, runs),
        fitted=audit_fits(directory, runs),
        coarse_h1_round16_flat=prior_equivalence(runs, blocks),
        service=verify_service(directory, runs, blocks),
        outcomes=loss,
        budget=decisions(directory, doc, p, blocks, orders),
        model_work=native_costs(directory, blocks, runs),
        calendar_work=calendar_resources(
            directory, read(directory / "work.json"), blocks, p
        ),
        recorded_resources=recorded_costs(
            directory, SimpleNamespace(blocks=blocks), execution
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=HERE)
    parser.add_argument(
        "--fixtures-only",
        action="store_true",
        help="Run analytical and pipeline fixtures without source or output access.",
    )
    parser.add_argument(
        "--output", type=Path, help="Write JSON receipt (stdout by default)."
    )
    opt = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without Python assertion suppression.")
    result = {"synthetic": fixtures()} if opt.fixtures_only else validate(opt.directory)
    encoded = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if opt.output:
        opt.output.write_text(encoded)
    else:
        sys.stdout.write(encoded)


if __name__ == "__main__":
    main()

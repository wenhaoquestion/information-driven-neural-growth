"""Independent transition, schedule, work and causality checks on unregistered fixtures."""

import hashlib
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

import numpy as np


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
PREVIOUS = COORD / "round_06/prototype"
J, B, N = 8, 64, 2561
RECEIPT = {}

sys.path.append(str(PREVIOUS))
from search_bank import ARMS, SearchBank, warm_root, window_id
from cost_bank import CostBank
from fixed_bank import FixedBank
from batched import replay


def unit_mass(log_mass):
    mass = np.exp(log_mass - np.max(log_mass, axis=-1, keepdims=True))
    return mass / mass.sum(axis=-1, keepdims=True)


def prior(n):
    return np.array([.5] + [.5/n]*n)


def streams():
    """A separate fixture with active windows, skipped residents and long square gaps."""
    rng = np.random.default_rng(9077104)
    warm, deployment = [], []
    for t in range(-143, N):
        x = tuple(int(v) for v in rng.integers(0, 2, size=J))
        base = float(rng.uniform(.25, .75))
        signal = 5 if t < 0 else (t//B) % J
        y = x[signal] ^ int(rng.random() < .06)
        (warm if t < 0 else deployment).append((base, x, y))
    return warm, deployment


def windows(schedule, n, j=J, b=B):
    """Enumerate actual visit intervals directly, independent of a modulo-based implementation."""
    eligible = [None] * n
    r = 0
    while True:
        first = (r if schedule == "dense" else r*r)*j*b
        if first >= n:
            return eligible
        for feature in range(j):
            lo, hi = first + feature*b, min(n, first + (feature+1)*b)
            for idx in range(lo, hi):
                eligible[idx] = feature
        r += 1


class Oracle:
    """Independent Bayes filter with normalized side tables and an explicit slot transition."""

    def __init__(self, warm_leaf, ids):
        self.ids = list(ids)
        self.inc = unit_mass(warm_leaf.weights.copy())
        self.tables = {feature: unit_mass(warm_leaf.searches[feature]) for feature in ids}
        self.log_mix = np.log(prior(len(ids)))
        self.probe = None
        self.shadow = self.scores = None
        self.last_components = None

    def start(self, candidate):
        self.probe = candidate
        self.shadow = np.full((2, 5), .2)
        self.scores = np.zeros(len(self.ids) + 1)

    def predict(self, base, bits):
        shifted = np.array([1/(1+math.exp(-d)*(1/base-1)) for d in range(-2, 3)])
        tables = [self.inc] + [self.tables[i][bits[i]] for i in self.ids]
        if self.probe is not None:
            tables.append(self.shadow[bits[self.probe]])
        parts = np.array([w @ shifted for w in tables])
        self.last_components = shifted, tables, parts
        return float(unit_mass(self.log_mix) @ parts[:len(self.ids)+1])

    def learn(self, y):
        shifted, tables, p = self.last_components
        like = shifted if y else 1 - shifted
        parts = p if y else 1 - p
        self.log_mix += np.log(parts[:len(self.ids)+1])
        for table in tables:
            table *= like
            table /= table.sum()
        if self.probe is not None:
            self.scores += np.log(parts[1:])

    def share(self):
        # The matrix explicitly sums probability over every incoming slot.
        # For an append, the pre-transition basis has one fewer slot, so a
        # newly added column receives its share mass only.
        old = unit_mass(self.log_mix)
        draw = prior(len(self.ids))
        trans = .95 * np.eye(len(old), len(draw)) + .05 * draw[None, :]
        self.log_mix = np.log(old @ trans)

    def close(self, kind, transition):
        # Independent first-slot scan in the registered absolute numerical tie band.
        worst = min(self.scores[:-1])
        weakest = next(i for i, score in enumerate(self.scores[:-1]) if score - worst <= 1e-12)
        won = self.scores[-1] - self.scores[weakest] >= math.log(10)
        if won:
            if kind == "append":
                self.ids.append(self.probe)
            else:
                del self.tables[self.ids[weakest]]
                self.ids[weakest] = self.probe
            self.tables[self.probe] = self.shadow
        if transition == "share":
            self.share()
        elif won:
            self.log_mix = np.log(prior(len(self.ids)))
        self.shadow = self.scores = self.probe = None
        return won


class Reads:
    """Log exactly which feature entries were fetched, including repeated reads."""

    def __init__(self, x):
        self.x, self.ids = x, []

    def __len__(self):
        return len(self.x)

    def __getitem__(self, i):
        if isinstance(i, slice):
            raise AssertionError("unaccounted slice access to the complete dictionary")
        i = int(i)
        self.ids.append(i)
        return self.x[i]


def warm_ranking(warm_leaf):
    # Integrate two product-Bernoulli side likelihoods independently; priors
    # common to all candidates cancel when ranking by route warm evidence.
    scores = []
    for sides in warm_leaf.searches:
        evidence = 0.
        for weights in sides:
            m = max(weights)
            evidence += m + math.log(sum(math.exp(v-m) for v in weights)/len(weights))
        scores.append(evidence)
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))


def run_scalar(warm, mode, rows, block=B):
    bank = SearchBank(warm, mode, block=block)
    p = []
    events = []
    previous = None
    for base, x, y in rows:
        prediction, ticket = bank.forecast(base, x)
        p.append(prediction)
        bank.update(base, x, y, ticket)
        if bank.last_event is not None and bank.last_event != previous:
            events.append(dict(bank.last_event))
            previous = events[-1]
    return np.array(p), bank.accounting(), events


def retained_arrays(model):
    seen = set()
    def size(obj):
        ref = id(obj)
        if ref in seen:
            return 0
        seen.add(ref)
        if isinstance(obj, np.ndarray):
            return obj.nbytes
        if isinstance(obj, dict):
            return sum(size(value) for value in obj.values())
        if isinstance(obj, (list, tuple)):
            return sum(size(value) for value in obj)
        if hasattr(obj, "__dict__"):
            return size(vars(obj))
        return 0
    return size(model)


class SearchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.warm_rows, cls.rows = streams()
        cls.warm = warm_root(J, cls.warm_rows)
        cls.ranking = warm_ranking(cls.warm.nodes[0])

    def test_full_bayes_and_round_six_parity(self):
        old = CostBank(self.warm, "adaptive", budget=4)
        ref = FixedBank(self.warm)
        legacy = SearchBank(self.warm, "legacy", block=B)
        full = SearchBank(self.warm, "full_bayes", block=B)
        maxerr = [0., 0.]
        for q, x, y in self.rows:
            a, ta = old.forecast(q, x)
            b, tb = legacy.forecast(q, x)
            c, tc = ref.forecast(q, x)
            d, td = full.forecast(q, x)
            maxerr[0] = max(maxerr[0], abs(a-b))
            maxerr[1] = max(maxerr[1], abs(c-d))
            old.update(q, x, y, ta)
            legacy.update(q, x, y, tb)
            ref.update(q, y, tc)
            full.update(q, x, y, td)
        self.assertLess(max(maxerr), 3e-12)
        RECEIPT["original_banks_max_forecast_error"] = dict(zip(("round_six", "full"), maxerr))

    def test_warm_fixed_trackers(self):
        errors = {}
        for prefix, count in (("three",3), ("four",4), ("full",J)):
            for rule in ("share", "bayes"):
                mode = prefix + "_" + rule
                model = SearchBank(self.warm, mode, block=B)
                ids = self.ranking[:count] if count < J else list(range(J))
                oracle = Oracle(self.warm.nodes[0], ids)
                error = 0.
                for t, (q, x, y) in enumerate(self.rows[:713], start=1):
                    predicted, ticket = model.forecast(q, x)
                    error = max(error, abs(predicted-oracle.predict(q, x)))
                    oracle.learn(y)
                    model.update(q, x, y, ticket)
                    if rule == "share" and t % B == 0:
                        oracle.share()
                self.assertLess(error, 3e-12, mode)
                errors[mode] = error
        RECEIPT["fixed_tracker_oracle_max_forecast_errors"] = errors

    def test_sparse_oracle(self):
        observations = {}
        for schedule in ("dense", "square"):
            clock = windows(schedule, N)
            for suffix in ("share", "reset", "append_once", "append_all"):
                mode = f"{schedule}_{suffix}"
                model = SearchBank(self.warm, mode, block=B)
                oracle = Oracle(self.warm.nodes[0], self.ranking[:3])
                error = 0.
                work = {"candidate_forecasts": 0, "proposal_forecasts": 0,
                        "proposal_reviews": 0, "promotions": 0}
                idle_rows = skipped = 0
                for t, (base, bits, y) in enumerate(self.rows):
                    candidate = clock[t]
                    if (t % B == 0 and candidate is not None and candidate not in oracle.ids
                            and not (suffix == "append_once" and len(oracle.ids) == 4)):
                        oracle.start(candidate)
                    scheduled = oracle.probe is not None
                    if candidate is None:
                        idle_rows += 1
                    elif candidate in oracle.ids:
                        skipped += 1
                    work["candidate_forecasts"] += len(oracle.ids) + int(scheduled)
                    work["proposal_forecasts"] += int(scheduled)
                    p, ticket = model.forecast(base, bits)
                    error = max(error, abs(p-oracle.predict(base, bits)))
                    oracle.learn(y)
                    model.update(base, bits, y, ticket)
                    if (t+1) % B == 0 and scheduled:
                        if mode == "square_share" and t+1 == 2112:
                            resident = oracle.scores[:-1]
                            tied = np.flatnonzero(resident <= resident.min()+1e-12)
                            self.assertGreaterEqual(len(tied), 2)
                            slot = oracle.ids[tied[0]]
                            self.assertEqual(model.last_event["outgoing"], slot)
                            RECEIPT["square_review_2112_numerical_tie"] = {
                                "resident_ids": list(oracle.ids), "resident_log_scores": resident.tolist(),
                                "weakest_slots_within_tolerance": tied.tolist(), "selected_feature": slot,
                            }
                        won = oracle.close("append" if suffix.startswith("append") else "replace",
                                           "reset" if suffix == "reset" else "share")
                        work["promotions"] += int(won)
                        work["proposal_reviews"] += 1
                report = model.accounting()
                self.assertLess(error, 3e-12, mode)
                for metric, expected in work.items():
                    self.assertEqual(report[metric], expected, (mode, metric))
                self.assertEqual(report["candidate_updates"], work["candidate_forecasts"])
                self.assertEqual(report["proposal_updates"], work["proposal_forecasts"])
                self.assertGreater(skipped, 0)
                self.assertGreater(work["promotions"], 0, mode)
                if suffix == "append_once":
                    self.assertEqual(len(oracle.ids), 4)
                    self.assertEqual(work["promotions"], 1)
                if schedule == "square":
                    self.assertEqual(idle_rows, 1025)
                observations[mode] = {**work, "max_probability_error": error,
                                      "off_schedule_rows": idle_rows, "resident_window_rows": skipped,
                                      "final_residents": oracle.ids}
        RECEIPT["independent_mixture_and_schedule"] = observations

    def test_registered_slot_calendar(self):
        j, block, t = 16, 64, 16384
        totals = {}
        for kind in ("dense", "square"):
            expected = windows(kind, t, j, block)
            self.assertListEqual([window_id(j, block, idx, kind) for idx in range(t)], expected)
            totals[kind] = sum(feature is not None for feature in expected)
        self.assertEqual(totals, {"dense": 16384, "square": 4096})
        RECEIPT["scheduled_rows_before_resident_skips"] = totals

    def test_observed_resident_and_shadow_memory(self):
        peaks = {}
        for mode in ARMS:
            model = SearchBank(self.warm, mode)
            peak = retained_arrays(model)
            self.assertEqual(peak, model.accounting()["state_array_bytes"], mode)
            for t, (q, x, y) in enumerate(self.rows[:1157], start=1):
                _, tk = model.forecast(q, x)
                model.update(q, x, y, tk)
                if t % B in (0, 1):
                    measured = retained_arrays(model)
                    peak = max(peak, measured)
                    report = model.accounting()
                    self.assertEqual(measured, report["state_array_bytes"], mode)
                    self.assertEqual(peak, report["peak_state_array_bytes"], mode)
            peaks[mode] = peak
        RECEIPT["observed_peak_retained_array_bytes_1157_visits"] = peaks

    def test_branch_local_clocks_and_isolation(self):
        left = warm_root(J, self.warm_rows[::2])
        right = warm_root(J, self.warm_rows[1::2])
        tree = SimpleNamespace(j=J, nodes=[(0,1), left.nodes[0], right.nodes[0]])
        counts = {}
        for mode in ("dense_share", "square_share", "square_append_once"):
            main = SearchBank(tree, mode)
            route_models = [SearchBank(w, mode) for w in (left, right)]
            maxdiff = 0.
            for t, (q, old_x, y) in enumerate(self.rows):
                side = int(t % 5 == 0)
                x = (side, *old_x[1:])
                branch = route_models[side]
                p, ticket = main.forecast(q, x)
                p0, branch_ticket = branch.forecast(q, x)
                maxdiff = max(maxdiff, abs(p - p0))
                main.update(q, x, y, ticket)
                branch.update(q, x, y, branch_ticket)
            self.assertLess(maxdiff, 2e-13)
            outer = main.accounting()
            leaves = [m.accounting() for m in route_models]
            for k in ("proposal_reviews", "proposal_forecasts", "candidate_updates", "share_transitions"):
                self.assertEqual(outer[k], sum(m[k] for m in leaves))
            for side in range(2):
                self.assertEqual(outer["selected"][str(side+1)], leaves[side]["selected"]["0"])
            counts[mode] = {"max_forecast_error": maxdiff, "visits": [m["update_calls"] for m in leaves],
                            "reviews": [m["proposal_reviews"] for m in leaves]}
        RECEIPT["routed_independent_clocks"] = counts

    def test_actual_feature_queries_and_tickets(self):
        model = SearchBank(self.warm, "square_share")
        clock = windows("square", N)
        touched = expected_total = duplicate_queries = 0
        for t, (q, x, y) in enumerate(self.rows):
            selected = model.accounting()["selected"]["0"]
            expected = set(selected)
            if clock[t] is not None:
                expected.add(clock[t])
            trace = Reads(x)
            p, ticket = model.forecast(q, trace)
            read_on_forecast = trace.ids.copy()
            self.assertEqual(set(read_on_forecast), expected)
            touched += len(read_on_forecast)
            expected_total += len(expected)
            # A shadow and every dormant feature can change without affecting
            # the served probability before its closing label.
            if t in (5, 199, 1280, N-1):
                altered = tuple(bit if i in selected else 1-bit for i,bit in enumerate(x))
                self.assertEqual(model.forecast(q, altered)[0], p)
                duplicate_queries += len(expected)
            trace.ids.clear()
            model.update(q, trace, y, ticket)
            self.assertTrue(set(trace.ids).issubset(expected))
            if t in (5, 199):
                with self.assertRaises(ValueError):
                    model.update(q, trace, y, ticket)
        self.assertEqual(touched, expected_total)
        self.assertEqual(model.accounting()["candidate_forecasts"], touched + duplicate_queries)
        RECEIPT["actual_candidate_reads_per_original_forecast_series"] = touched

    def test_batched_equivalence_and_future_label_blindness(self):
        bases = np.array([q for q, _, _ in self.rows])
        bits = np.array([x for _, x, _ in self.rows], dtype=np.int8)
        labels = np.array([y for _, _, y in self.rows], dtype=np.int8)
        flip = 542  # Inside a 64-label block
        changed = labels[:723].copy()
        changed[flip:] = 1-changed[flip:]
        metrics = ("forecast_calls", "update_calls", "candidate_forecasts", "candidate_updates",
                   "proposal_forecasts", "proposal_updates", "proposal_reviews", "promotions",
                   "share_transitions", "served_candidate_forecasts", "served_candidate_updates",
                   "selected")
        errors = {}
        for mode in ARMS:
            seq, work, events = run_scalar(self.warm, mode, self.rows)
            p, counted, fast_events = replay(self.warm, mode, bases, bits, labels, block=B)
            error = float(np.max(np.abs(seq-p)))
            self.assertLess(error, 5e-11, mode)
            for key in metrics:
                self.assertEqual(work[key], counted[key], (mode,key))
            self.assertEqual(events, fast_events, mode)
            interrupted, _, _ = replay(self.warm, mode, bases[:723], bits[:723], changed, block=B)
            np.testing.assert_allclose(interrupted[:flip+1], p[:flip+1], rtol=0, atol=4e-13)
            again, again_work, again_events = replay(self.warm, mode, bases, bits, labels, block=B)
            np.testing.assert_array_equal(p, again)
            self.assertEqual(counted, again_work)
            self.assertEqual(fast_events, again_events)
            errors[mode] = error
        RECEIPT["scalar_batched_max_forecast_error"] = errors
        RECEIPT["batched_deterministic_and_blind_through_first_changed_label"] = True


if __name__ == "__main__":
    keep = "--receipt" in sys.argv
    if keep:
        sys.argv.remove("--receipt")
    result = unittest.main(exit=False).result
    if keep and result.wasSuccessful():
        sources = [Path(__file__).resolve(), HERE/"search_bank.py", HERE/"batched.py",
                   PREVIOUS/"cost_bank.py", COORD/"round_03/checks/fixed_bank.py"]
        root = HERE.parents[3]
        report = {"status": "PASS", "tests": result.testsRun,
                  "fixture": {"seed":9077104, "features":J, "warm_rows":143, "scored_rows":N,
                              "block":B}, "checks": RECEIPT,
                  "sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                             for path in sources}}
        (HERE/"verification.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    sys.exit(int(not result.wasSuccessful()))

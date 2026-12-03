"""Regression fixtures for causal selection, charged work, replay, and legacy parity."""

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
OLD_BANK = COORD / "round_03/checks/fixed_bank.py"
BRANCH = COORD.parent / "continuation_20261120/application/shared_offset/branch.py"
sys.path[:0] = [str(OLD_BANK.parent), str(BRANCH.parent)]
from fixed_bank import FixedBank
from branch import Leaf
from cost_bank import CostBank, warm_root


def known_signal_rows(n, j, signal, seed):
    """A strong high-index bit and unrelated nuisances; labels are in the fixture only."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        bits = tuple(int(v) for v in rng.integers(2, size=j))
        base = float(rng.uniform(.3, .7))
        yield base, bits, bits[signal] ^ int(rng.random() < .06)


def source_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


RECEIPTS = {}


def subsets(model):
    return {int(route): tuple(ids) for route, ids in model.accounting()["selected"].items()}


def original_leaf(j, rows):
    """Build original leaf buffers directly using Bernoulli likelihood ratios."""
    offsets = np.arange(-2., 3.)
    leaf = Leaf.new(0, j, np.zeros(5))
    for base, bits, y in rows:
        shifted = 1 / (1 + (1 / base - 1) * np.exp(-offsets))
        factor = np.log(shifted / base) if y else np.log((1 - shifted) / (1 - base))
        leaf.weights += factor
        for i, side in enumerate(bits):
            leaf.searches[i, side] += factor
    return leaf


def rank_by_predictive_loss(rows, j):
    """Sequentially integrate the five offset probabilities on each observed side."""
    masses = np.full((j, 2, 5), .2)
    losses = np.zeros(j)
    for base, bits, y in rows:
        predictions = [1 / (1 + (1 / base - 1) * math.exp(-d)) for d in range(-2, 3)]
        like = np.array(predictions) if y else 1 - np.array(predictions)
        for i, side in enumerate(bits):
            posterior = masses[i, side]
            likelihood = float(posterior @ like)
            losses[i] -= math.log(likelihood)
            posterior *= like / likelihood
    return tuple(sorted(range(j), key=lambda i: (losses[i], i)))


class CostBankTests(unittest.TestCase):
    def test_warm_selection_and_subset_forecasts(self):
        j, k = 9, 4
        rows = list(known_signal_rows(384, j, 8, 983014))
        warm = warm_root(j, iter(rows))
        rank = rank_by_predictive_loss(rows, j)
        self.assertEqual(rank[0], 8)
        fixed = CostBank(warm, "fixed", budget=k)
        adaptive = CostBank(warm, "adaptive", budget=k)
        self.assertEqual(set(subsets(fixed)[0]), set(rank[:k]))
        self.assertEqual(set(subsets(adaptive)[0]), set(rank[:k-1]))
        restricted = [(q, tuple(b[i] for i in rank[:k]), y) for q, b, y in rows]
        bank = FixedBank(SimpleNamespace(j=k, nodes=[original_leaf(k, restricted)]))
        discrepancy = 0.
        for base, bits, y in known_signal_rows(120, j, 8, 983015):
            p, tk = fixed.forecast(base, bits)
            pred, ref_ticket = bank.forecast(base, [bits[i] for i in rank[:k]])
            discrepancy = max(discrepancy, abs(p - pred))
            fixed.update(base, bits, y, tk)
            bank.update(base, y, ref_ticket)
        self.assertLess(discrepancy, 1e-12)
        self.assertEqual(set(subsets(fixed)[0]), set(rank[:k]))
        RECEIPTS["fixed_subset"] = {
            "dictionary": j, "selected_by_independent_warm_loss": list(rank[:k]),
            "max_probability_error_against_projected_legacy_bank": discrepancy,
        }

    def test_tie_order_and_past_only_activation(self):
        j, k, block = 7, 4, 64
        warm = warm_root(j, [])
        fixed = CostBank(warm, "fixed", budget=k)
        bank = CostBank(warm, "adaptive", budget=k, block=block)
        fixed_set = set(range(k))
        warm_set = set(range(k - 1))
        self.assertEqual(set(subsets(fixed)[0]), fixed_set)
        self.assertEqual(set(subsets(bank)[0]), warm_set)
        block_rows = []
        for t in range(block):
            y = t % 2
            bits = tuple(0 if i in warm_set else y for i in range(j))
            counterfactual = tuple(0 if i in warm_set else 1 - y for i in range(j))
            p, ticket = bank.forecast(.5, bits)
            self.assertEqual(bank.forecast(.5, counterfactual)[0], p)
            self.assertEqual(set(subsets(bank)[0]), warm_set)
            bank.update(.5, bits, y, ticket)
            block_rows.append((.5, bits, y))
        accounting = bank.accounting()
        served = set(subsets(bank)[0])
        self.assertEqual(accounting["promotions"], 1)
        self.assertEqual(accounting["proposal_reviews"], 1)
        self.assertEqual(len(served - warm_set), 1)
        self.assertEqual(len(warm_set - served), 1)
        incoming, = served - warm_set
        outgoing, = warm_set - served
        self.assertEqual(bank.last_promotion["incoming"], incoming)
        self.assertEqual(bank.last_promotion["outgoing"], outgoing)
        # The new mixture starts fresh while its component calibration remembers
        # every one of the 64 preceding labels, including the challenger's side.
        ids = sorted(served)
        projected = [(q, tuple(x[i] for i in ids), y) for q, x, y in block_rows]
        reference = FixedBank(SimpleNamespace(j=len(ids), nodes=[original_leaf(len(ids), projected)]))
        change_error = 0.
        for side in (0, 1):
            next_bits = tuple(side if i == incoming else 0 for i in range(j))
            got = bank.forecast(.37, next_bits)[0]
            expect = reference.forecast(.37, [next_bits[i] for i in ids])[0]
            change_error = max(change_error, abs(got - expect))
        self.assertLess(change_error, 1e-12)
        RECEIPTS["activation"] = {
            "first_change_after_labels": block, "initially_served": sorted(warm_set),
            "newly_served": sorted(served - warm_set),
            "intra_block_forecasts_excluded_challenger": True,
            "admitted_side_carry_and_prior_reset_max_error": change_error,
        }

    def test_full_and_saturated_with_existing_routes(self):
        j = 7
        rows = list(known_signal_rows(100, j, 6, 74218))
        routed = [[r for r in rows if r[1][0] == side] for side in range(2)]
        warm = SimpleNamespace(j=j, nodes=[(0, 1)] + [original_leaf(j, part) for part in routed])
        ref = FixedBank(warm)
        banks = {
            "full": CostBank(warm, "full", budget=4),
            "fixed_saturated": CostBank(warm, "fixed", budget=j),
            "adaptive_saturated": CostBank(warm, "adaptive", budget=j),
        }
        errors = dict.fromkeys(banks, 0.)
        for q, bits, y in known_signal_rows(150, j, 4, 352894):
            pred, ref_ticket = ref.forecast(q, bits)
            for name, bank in banks.items():
                p, ticket = bank.forecast(q, bits)
                errors[name] = max(errors[name], abs(pred - p))
                bank.update(q, bits, y, ticket)
            ref.update(q, y, ref_ticket)
        self.assertEqual(errors["full"], 0.)
        self.assertLess(max(errors.values()), 1e-12)
        for bank in banks.values():
            report = bank.accounting()
            self.assertEqual(report["candidate_forecasts"], j * 150)
            self.assertEqual(report["proposal_reviews"], 0)
            self.assertEqual(report["proposal_forecasts"], 0)
        RECEIPTS["legacy_parity"] = {"routes": 2, "visits": 150, "maximum_error": errors}

    def test_route_local_selection_and_warm_state_isolation(self):
        j, k = 9, 4
        parts = [list(known_signal_rows(192, j, signal, 62140 + signal)) for signal in (7, 8)]
        leaves = [original_leaf(j, part) for part in parts]
        warm = SimpleNamespace(j=j, nodes=[(0, 1)] + leaves)
        fingerprints = [(leaf.weights.tobytes(), leaf.searches.tobytes()) for leaf in leaves]
        expected = {r: set(rank_by_predictive_loss(part, j)[:k]) for r, part in enumerate(parts, 1)}
        bank = CostBank(warm, "fixed", budget=k)
        self.assertNotEqual(expected[1], expected[2])
        self.assertEqual({r: set(ids) for r, ids in subsets(bank).items()}, expected)
        for q, x, y in parts[0][:30]:
            _, tk = bank.forecast(q, x)
            bank.update(q, x, y, tk)
        self.assertEqual(fingerprints, [(leaf.weights.tobytes(), leaf.searches.tobytes()) for leaf in leaves])

    def test_work_budget_and_routed_reviews(self):
        j, k, block = 8, 4, 8
        warm = SimpleNamespace(j=j, nodes=[(0, 1), original_leaf(j, []), original_leaf(j, [])])
        banks = {mode: CostBank(warm, mode, budget=k, block=block)
                 for mode in ("adaptive", "fixed", "full")}
        rows = list(known_signal_rows(101, j, 6, 602781))
        visits = [sum(bits[0] == side for _, bits, _ in rows) for side in range(2)]
        totals = {}
        for mode, bank in banks.items():
            for q, bits, y in rows:
                before = bank.accounting()
                _, tk = bank.forecast(q, bits)
                issued = bank.accounting()
                bank.update(q, bits, y, tk)
                after = bank.accounting()
                slots = j if mode == "full" else k
                for key, stop in (("candidate_forecasts", issued), ("candidate_updates", after)):
                    self.assertEqual(stop[key] - before[key], slots)
                self.assertEqual(issued["candidate_updates"], before["candidate_updates"])
                self.assertEqual(issued["selected"], before["selected"])
            a = bank.accounting()
            n = len(rows)
            for key in ("forecast_calls", "update_calls", "incumbent_forecasts", "incumbent_updates"):
                self.assertEqual(a[key], n)
            probing = mode == "adaptive"
            for key in ("proposal_forecasts", "proposal_updates"):
                self.assertEqual(a[key], n if probing else 0)
            self.assertEqual(a["proposal_reviews"], sum(v // block for v in visits) if probing else 0)
            self.assertGreater(a["state_array_bytes"], 0)
            totals[mode] = {key: a[key] for key in ("candidate_forecasts", "candidate_updates",
                            "proposal_forecasts", "proposal_reviews", "state_array_bytes")}
        self.assertLess(totals["adaptive"]["state_array_bytes"], totals["full"]["state_array_bytes"])
        RECEIPTS["cost_trace"] = {"n": len(rows), "budget": k, "visits_by_route": visits, "arms": totals}

    def test_update_ticket_is_single_use_and_owns_input(self):
        warm = warm_root(8, [])
        for mode in ("adaptive", "fixed", "full"):
            a, b = CostBank(warm, mode), CostBank(warm, mode)
            bits = np.array([0, 1] * 4)
            p, tk = a.forecast(.42, bits)
            p2, stale = a.forecast(.42, bits)
            self.assertEqual(p, p2)
            bits[0] = 1
            prior_bits = [0, 1] * 4
            invalid = ((a, .42, bits, 1), (a, .5, prior_bits, 1), (a, .42, prior_bits, 3),
                       (b, .42, prior_bits, 1))
            for model, q, x, y in invalid:
                before = model.accounting()
                with self.assertRaises(ValueError):
                    model.update(q, x, y, tk)
                self.assertEqual(model.accounting(), before)
            bits[0] = 0
            a.update(.42, bits, 1, tk)
            after = a.accounting()
            for old in (tk, stale):
                with self.assertRaises(ValueError):
                    a.update(.42, bits, 1, old)
                self.assertEqual(a.accounting(), after)
            self.assertEqual(after["forecast_calls"], 2)
            self.assertEqual(after["update_calls"], 1)

    def test_deterministic_replay(self):
        rows = list(known_signal_rows(216, 8, 7, 9214601))
        warm = warm_root(8, rows[:24])
        for mode in ("adaptive", "fixed", "full"):
            def replay():
                model = CostBank(warm, mode, budget=3, block=16)
                probabilities = []
                for base, bits, y in rows[24:]:
                    p, tk = model.forecast(base, bits)
                    model.update(base, bits, y, tk)
                    probabilities.append(p)
                return probabilities, model.accounting()
            self.assertEqual(replay(), replay())

    def test_invalid_parameters_and_bad_forecasts(self):
        warm = warm_root(8, [])
        for budget in (0, 1, 9):
            with self.assertRaises(ValueError):
                CostBank(warm, "adaptive", budget=budget)
        for mode in ("adaptive", "fixed", "full"):
            bank = CostBank(warm, mode)
            for base, x in ((0., [0]*8), (1., [0]*8), (np.nan, [0]*8), (.5, [0]*7)):
                with self.assertRaises(ValueError):
                    bank.forecast(base, x)


def run_suite(model_path):
    record = "--receipt" in sys.argv
    if record:
        sys.argv.remove("--receipt")
    result = unittest.main(exit=False).result
    if record and result.wasSuccessful():
        files = (Path(__file__), model_path, OLD_BANK, BRANCH)
        receipt = {
            "status": "PASS",
            "tests": result.testsRun,
            "fixtures": RECEIPTS,
            "sha256": {p.name: source_hash(p) for p in files},
        }
        (HERE / "unit_checks.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(run_suite(HERE / "cost_bank.py"))

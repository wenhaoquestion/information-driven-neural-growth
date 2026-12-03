"""Deterministic boundary, state, spending and storage checks for the epoch policies."""

from collections.abc import Mapping
import copy
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

from epoch import make_policy
from branch import CalibratedGrowth, Leaf


HERE = Path(__file__).resolve().parent
MODES = ("lifetime", "reset_once", "epoch")
GRID = (-2., -1., 0., 1., 2.)
DENSE = tuple(k / 8. for k in range(-16, 17))


def span(epoch):
    return math.ceil(128 * (1 + math.log(epoch)))


def cutoff(j, depth, alpha, epoch=None):
    leaf_budget = alpha / (2 ** depth * (depth + 1) * (depth + 2))
    candidate_budget = leaf_budget / j
    if epoch is not None:
        candidate_budget /= epoch * (epoch + 1)
    return -math.log(candidate_budget)


def log_likelihood(rows, offset):
    """Independent likelihood from row logits, rather than the online search arrays."""
    terms = []
    for base, _, y in rows:
        logit = math.log(base / (1 - base)) + offset
        terms.append(y * logit - float(np.logaddexp(0, logit)))
    return math.fsum(terms)


def evidence(rows, feature):
    sides = [[row for row in rows if row[1][feature] == s] for s in (0, 1)]
    if min(map(len, sides)) < 16:
        return -math.inf
    alternative = sum(np.logaddexp.reduce([log_likelihood(side, g) for g in GRID]) -
                      math.log(len(GRID)) for side in sides)
    common = max(log_likelihood(rows, g) for g in DENSE)
    return alternative - common - len(rows) / 2048


def expected_weights(rows):
    return np.array([log_likelihood(rows, g) - log_likelihood(rows, 0.) for g in GRID])


def fit(tree, rows):
    for base, bits, y in rows:
        _, leaf = tree.forecast(base, bits)
        tree.update(base, bits, y, leaf)
    return tree


def observe(model, row):
    base, bits, y = row
    p, visit = model.forecast(base, bits)
    model.update(base, bits, y, visit)
    return p, visit


def warm_fork(cap=32):
    # Open feature 0 once. Both children have nonempty searches at commissioning.
    rows = [(.5, (k % 2, (k // 2) % 2), k % 2 if k < 32 else (k // 4) % 2)
            for k in range(96)]
    tree = fit(CalibratedGrowth(2, cap=cap), rows)
    assert len(tree.events) == 1 and tree.nodes[0] == (0, 1)
    return tree


def numeric_buffers(obj, seen=None):
    """Traverse model-owned state to detect search arrays retained from expired epochs."""
    if seen is None:
        seen = set()
    if id(obj) in seen:
        return []
    seen.add(id(obj))
    if isinstance(obj, np.ndarray):
        return [obj]
    if isinstance(obj, Mapping):
        values = obj.values()
    elif isinstance(obj, (tuple, list)):
        values = obj
    elif hasattr(obj, "__dict__"):
        values = vars(obj).values()
    else:
        values = (getattr(obj, key) for key in getattr(type(obj), "__slots__", ()))
    return [buf for item in values for buf in numeric_buffers(item, seen)]


class EpochTests(unittest.TestCase):

    def test_commissioning_preserves_routes_serving_and_source(self):
        warm = warm_fork()
        for mode in MODES:
            with self.subTest(mode=mode):
                model = make_policy(warm, mode)
                tree = model.local.hard
                self.assertEqual(tree.policy_mode, mode)
                self.assertEqual((tree.seen, tree.events, tree.cap), (warm.seen, warm.events, warm.cap))
                self.assertEqual(tree.cut_resets, 0 if mode == "lifetime" else 2)
                self.assertEqual(tree.epoch_resets, 0)
                self.assertEqual(tree.candidate_side_updates, 0)
                self.assertFalse(model.local.gates)
                for node_id in (1, 2):
                    ref, leaf = warm.nodes[node_id], tree.nodes[node_id]
                    np.testing.assert_array_equal(leaf.weights, ref.weights)
                    for field in ("weights", "searches", "null_grid", "branch_counts"):
                        a, b = getattr(leaf, field), getattr(ref, field)
                        self.assertFalse(np.shares_memory(a, b))
                        if field != "weights":
                            np.testing.assert_array_equal(a, b if mode == "lifetime" else np.zeros_like(b))
                    self.assertEqual(leaf.visits, ref.visits if mode == "lifetime" else 0)
                    bits = (node_id - 1, 1)
                    self.assertEqual(model.forecast(.37, bits)[0], warm.forecast(.37, bits)[0])
                if mode == "epoch":
                    self.assertEqual(tree.epoch_index, {1: 1, 2: 1})
                observe(model, (.37, (0, 1), 1))
                self.assertEqual(warm.seen, 96)
                self.assertEqual(warm.nodes[1].visits, 32)

    def test_spending_changes_the_crossing(self):
        # Each side has a 3:1 preferred label. The first eligible crossing is
        # strictly later with epoch 1 spending than with reset-once.
        rows = [(.5, (i % 2,), (i % 2) ^ int((i // 2) % 4 == 3)) for i in range(64)]
        reference = [evidence(rows[:k], 0) for k in range(1, len(rows) + 1)]
        firsts = []
        for mode in MODES:
            model = make_policy(CalibratedGrowth(1), mode)
            threshold = cutoff(1, 0, .05, 1 if mode == "epoch" else None)
            first = next(i for i, v in enumerate(reference, 1) if v >= threshold)
            firsts.append(first)
            for row in rows:
                observe(model, row)
            event, = model.local.hard.events
            self.assertEqual((event["sample"], event["feature"]), (first, 0))
            self.assertAlmostEqual(event["log_evidence"], reference[first - 1], places=11)
            self.assertAlmostEqual(event["threshold"], threshold, places=12)
        self.assertEqual(firsts, [37, 37, 45])

    def test_final_label_can_promote_and_only_current_shadows_initialize_children(self):
        warm_rows = [(.32, (0,), 1)] * 24
        first = [(.61, (0,), 1)] * span(1)
        # First eligible comparison is on the *last* row of epoch 2.
        second = [(.38 + .19 * (k % 2), (int(k >= span(2) - 16),),
                   int(k >= span(2) - 16)) for k in range(span(2))]
        model = make_policy(fit(CalibratedGrowth(1), warm_rows), "epoch")
        tree = model.local.hard
        for row in first:
            observe(model, row)
        self.assertEqual(tree.epoch_index, {0: 2})
        self.assertEqual(tree.nodes[0].visits, 0)
        self.assertEqual(tree.epoch_resets, 1)
        np.testing.assert_allclose(tree.nodes[0].weights, expected_weights(warm_rows + first), atol=1e-10)
        for row in second[:-1]:
            observe(model, row)
        self.assertFalse(tree.events)
        self.assertLess(evidence(second[:-1], 0), cutoff(1, 0, .05, 2))
        _, triggering = observe(model, second[-1])
        self.assertFalse(triggering.route.steps)
        self.assertEqual(triggering.hard_probability, triggering.frozen_probability)
        event, = tree.events
        self.assertEqual(event["sample"], len(warm_rows) + span(1) + span(2))
        self.assertEqual(event["visits"], span(2))
        self.assertAlmostEqual(event["log_evidence"], evidence(second, 0), places=11)
        self.assertAlmostEqual(event["threshold"], cutoff(1, 0, .05, 2), places=12)
        self.assertGreaterEqual(event["log_evidence"], event["threshold"])
        self.assertEqual(tree.epoch_index, {1: 1, 2: 1})
        self.assertEqual(tree.epoch_resets, 1)
        self.assertEqual(tree.alpha, .05)
        self.assertEqual(tree.candidate_side_updates, len(first) + len(second))
        for side in (0, 1):
            child = tree.nodes[1 + side]
            expected = expected_weights([r for r in second if r[1][0] == side])
            np.testing.assert_allclose(child.weights, expected, atol=1e-10)
            self.assertEqual(child.visits, 0)
            for field in ("searches", "branch_counts", "null_grid"):
                self.assertFalse(np.any(getattr(child, field)))
        all_rows = warm_rows + first + second
        gate = model.local.gates[0]
        np.testing.assert_allclose(gate.weights, expected_weights(all_rows), atol=1e-10)
        self.assertEqual(gate.log_child_odds, 0.)
        # Two 400-B leaves, an 8-B index and the parent's 40-B calibration.
        # No old search bank is reachable through the gate or shared prior.
        self.assertEqual(sum(a.nbytes for a in numeric_buffers(model)), 848)
        p, next_visit = model.forecast(.48, (1,))
        self.assertEqual(len(next_visit.route.steps), 1)
        self.assertAlmostEqual(p, .5 * (next_visit.frozen_probability + next_visit.hard_probability))

    def test_leaf_clocks_and_one_live_search_bank(self):
        model = make_policy(warm_fork(), "epoch")
        tree = model.local.hard
        bank_bytes = sum(a.nbytes for a in numeric_buffers(tree))
        self.assertEqual(bank_bytes, 2 * (304 + 96 * 2) + 2 * 8)
        for _ in range(17):
            observe(model, (.43, (1, 0), 0))
        # Forecast-only calls can visit a route whose label is unavailable.
        for _ in range(130):
            model.forecast(.4, (1, 0))
        for e in range(1, 9):
            for k in range(span(e)):
                self.assertEqual(tree.epoch_index[1], e)
                observe(model, (.5, (0, 0), k % 2))
            self.assertEqual(tree.epoch_index, {1: e + 1, 2: 1})
            self.assertEqual([tree.nodes[j].visits for j in (1, 2)], [0, 17])
            self.assertEqual(tree.epoch_resets, e)
            self.assertEqual(sum(a.nbytes for a in numeric_buffers(tree)), bank_bytes)
        self.assertEqual(len(tree.events), 1)
        self.assertEqual(tree.candidate_side_updates, 2 * (17 + sum(span(e) for e in range(1, 9))))

    def test_cap_stops_search_and_retained_calibrators_continue_learning(self):
        model = make_policy(warm_fork(cap=3), "epoch")
        tree = model.local.hard
        for i in range(32):
            observe(model, (.5, (0, i % 2), i % 2))
        self.assertEqual(len(tree.events), 2)
        last = tree.events[-1]
        self.assertEqual((last["depth"], last["feature"], last["visits"]), (1, 1, 32))
        self.assertAlmostEqual(last["threshold"], cutoff(2, 1, .05, 1), places=12)
        self.assertEqual(tree.candidate_side_updates, 64)
        count = tree.epoch_resets
        before = copy.deepcopy(tree.nodes)
        parent = model.local.gates[1].weights.copy()
        for k in range(300):
            observe(model, (.7, (0, k % 2), int(k % 3 == 1)))
        self.assertEqual(tree.candidate_side_updates, 64)
        self.assertEqual(tree.epoch_resets, count)
        for old, new in zip(before, tree.nodes):
            if isinstance(old, Leaf):
                for field in ("searches", "branch_counts", "null_grid", "visits"):
                    np.testing.assert_array_equal(getattr(new, field), getattr(old, field))
        self.assertFalse(np.array_equal(parent, model.local.gates[1].weights))
        self.assertFalse(np.array_equal(before[3].weights, tree.nodes[3].weights))

    def test_alpha_schedule_sums_over_features_addresses_and_epochs(self):
        # This is the post-cut allowance. Paying it again on previously tested
        # addresses requires separate accounting for historical testing.
        j, depth_max, epochs, alpha = 7, 10, 100, .05
        total = math.fsum(2**d * j * math.exp(-cutoff(j, d, alpha, e))
                          for d in range(depth_max + 1) for e in range(1, epochs + 1))
        expected = alpha * (1 - 1 / (depth_max + 2)) * (1 - 1 / (epochs + 1))
        self.assertAlmostEqual(total, expected, places=14)
        self.assertLess(total, alpha)


if __name__ == "__main__":
    receipt = "--receipt" in sys.argv
    if receipt:
        sys.argv.remove("--receipt")
    run = unittest.main(exit=False).result
    if receipt and run.wasSuccessful():
        report = {
            "status": "PASS", "tests": run.testsRun,
            "completed_rollovers_checked_for_array_growth": 8,
            "endpoint_promotion_epoch": 2, "endpoint_promotion_epoch_visit": span(2),
            "fixture_crossings_lifetime_reset_once_epoch": [37, 37, 45],
            "sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()
                       for f in ("epoch.py", "test_epoch.py")},
        }
        (HERE / "unit_checks.json").write_text(json.dumps(report, indent=2) + "\n")
    sys.exit(int(not run.wasSuccessful()))

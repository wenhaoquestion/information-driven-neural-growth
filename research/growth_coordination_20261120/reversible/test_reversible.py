"""Deterministic unit checks, independent of the experiment seeds and generators."""
import math
import unittest

import numpy as np

from reversible import ReversibleGrowth
from branch import CalibratedGrowth, Leaf


def logsumexp(values):
    high = max(values)
    return high + math.log(math.fsum(math.exp(v - high) for v in values))


def log_outcome(probability, outcome):
    return math.log(probability) if outcome else math.log1p(-probability)


def offset_forecast(base, history):
    """Recompute the five-offset expert from raw past rows and a uniform prior."""
    def shifted(b, offset):
        return b / (b + (1 - b) * math.exp(-offset))

    grid = (-2, -1, 0, 1, 2)
    logs = [math.fsum(log_outcome(shifted(b, offset), y) for b, _, y in history)
            for offset in grid]
    normalizer = logsumexp(logs)
    return math.fsum(math.exp(w - normalizer) * shifted(base, offset)
                     for offset, w in zip(grid, logs))


def two_level_fixture():
    for t in range(240):
        bits = (t % 2, (t // 2) % 2)
        base = (.35, .45, .55, .65, .5)[t % 5]
        outcome = bits[0] if t < 64 else int(bits[0] or bits[1])
        yield base, bits, outcome


class ReversibleGrowthTests(unittest.TestCase):
    def test_same_search_and_unchanged_unsplit_path(self):
        for cap in (1, 3):
            with self.subTest(cap=cap):
                hard = CalibratedGrowth(2, cap=cap)
                model = ReversibleGrowth(2, cap=cap)
                for base, bits, y in two_level_fixture():
                    hard_p, hard_id = hard.forecast(base, bits)
                    p, visit = model.forecast(base, bits)
                    self.assertEqual(visit.hard_probability, hard_p)
                    self.assertEqual(visit.leaf_id, hard_id)
                    if not model.gates:
                        self.assertEqual(p, hard_p)
                        self.assertFalse(visit.steps)
                    # An extra prediction cannot advance the search or the gates.
                    self.assertEqual(model.forecast(base, bits)[0], p)
                    hard.update(base, bits, y, hard_id)
                    model.update(base, bits, y, visit)
                    self.assertEqual(model.hard.events, hard.events)
                    self.assertEqual(model.hard.seen, hard.seen)
                for actual, expected in zip(model.hard.nodes, hard.nodes, strict=True):
                    if isinstance(expected, Leaf):
                        for field in ("weights", "searches", "branch_counts", "null_grid"):
                            np.testing.assert_array_equal(getattr(actual, field),
                                                          getattr(expected, field))
                        self.assertEqual(actual.visits, expected.visits)
                    else:
                        self.assertEqual(actual, expected)
                self.assertEqual(len(model.gates), cap - 1)

    def test_all_prefixes_against_three_prunings_with_late_descendant(self):
        # The deterministic fixture opens the root at row 32, left child at 115.
        # Its three fixed prunings choose root stop, left stop, or both splits.
        model = ReversibleGrowth(2, cap=3)
        prior = (.5, .25, .25)
        policy_logs = [0., 0., 0.]
        mixture_log = 0.
        history = []
        for t, (base, bits, y) in enumerate(two_level_fixture(), start=1):
            root = offset_forecast(base, history)
            if t <= 32:
                depth_one = root
            else:
                depth_one = offset_forecast(base, [r for r in history if r[1][0] == bits[0]])
            if t <= 115 or bits[0]:
                depth_two = depth_one
            else:
                # Grandchildren inherit evidence accumulated by the child's own
                # search, which only began on the first row after root promotion.
                depth_two = offset_forecast(base, [r for r in history[32:] if r[1] == bits])
            expected_path = [] if t <= 32 else [0]
            if t > 115 and not bits[0]:
                expected_path.append(1)
            p, visit = model.forecast(base, bits)
            self.assertEqual([step.node_id for step in visit.steps], expected_path)
            self.assertAlmostEqual(visit.hard_probability, depth_two, places=12)
            if expected_path:
                self.assertAlmostEqual(visit.steps[0].parent_probability, root, places=12)
            if len(expected_path) == 2:
                self.assertAlmostEqual(visit.steps[1].parent_probability, depth_one, places=12)

            for i, expert in enumerate((root, depth_one, depth_two)):
                policy_logs[i] += log_outcome(expert, y)
            mixture_log += log_outcome(p, y)
            expected_joint = logsumexp([math.log(w) + ell for w, ell in zip(prior, policy_logs)])
            self.assertAlmostEqual(mixture_log, expected_joint, places=10)
            history.append((base, bits, y))
            model.update(base, bits, y, visit)
            if t in (32, 115):
                new_gate = model.gates[0 if t == 32 else 1]
                self.assertEqual(new_gate.log_child_odds, 0.)
        self.assertEqual([e["sample"] for e in model.hard.events], [32, 115])

    def test_gate_can_reverse_while_both_experts_keep_learning(self):
        model = ReversibleGrowth(1, cap=2)
        odds = []
        for t in range(128):
            bit = t % 2
            y = bit if t < 64 else 1 - bit
            p, visit = model.forecast(.5, (bit,))
            if model.gates:
                old = model.gates[0].log_child_odds
                parent = visit.steps[0].parent_probability
                child = visit.hard_probability
                self.assertAlmostEqual(visit.steps[0].child_probability, child)
                self.assertTrue(min(parent, child) - 1e-14 <= p <= max(parent, child) + 1e-14)
                expected = old + log_outcome(child, y) - log_outcome(parent, y)
            model.update(.5, (bit,), y, visit)
            if visit.steps:
                self.assertAlmostEqual(model.gates[0].log_child_odds, expected)
            if t in (63, 110):
                odds.append(model.gates[0].log_child_odds)
        self.assertGreater(odds[0], 0.)
        self.assertLess(odds[1], 0.)

    def test_extreme_accumulated_odds_stay_finite(self):
        model = ReversibleGrowth(1, cap=2)
        for t in range(32):
            bit = t % 2
            _, visit = model.forecast(.5, (bit,))
            model.update(.5, (bit,), bit, visit)
        for log_odds in (-1000., 1000.):
            model.gates[0].log_child_odds = log_odds
            p, visit = model.forecast(.4, (1,))
            step = visit.steps[0]
            expected = step.parent_probability if log_odds < 0 else step.child_probability
            self.assertAlmostEqual(p, expected, places=14)
            model.update(.4, (1,), 0, visit)
            self.assertAlmostEqual(model.gates[0].log_child_odds, log_odds
                                   + log_outcome(step.child_probability, 0)
                                   - log_outcome(step.parent_probability, 0))

    def test_deploy_over_existing_routing(self):
        rows = list(two_level_fixture())
        source = CalibratedGrowth(2, cap=3)
        cut = 40
        for b, bits, y in rows[:cut]:
            _, leaf_id = source.forecast(b, bits)
            source.update(b, bits, y, leaf_id)
        self.assertEqual(len(source.events), 1)
        initial_posterior = source.nodes[1].weights.copy()
        initial_search = source.nodes[1].searches.copy()
        model = ReversibleGrowth.at_deployment(source)
        self.assertFalse(model.gates)
        self.assertFalse(np.shares_memory(model.hard.nodes[1].weights, source.nodes[1].weights))
        mixture_log = fixed_log = hard_log = 0.
        for index in range(cut, len(rows)):
            b, bits, y = rows[index]
            p, visit = model.forecast(b, bits)
            local_history = [row for row in rows[:index] if row[1][0] == bits[0]]
            frozen_p = offset_forecast(b, local_history)
            if index >= 115 and not bits[0]:
                self.assertEqual([s.node_id for s in visit.steps], [1])
                self.assertAlmostEqual(visit.steps[0].parent_probability, frozen_p)
            else:
                self.assertFalse(visit.steps)
                self.assertAlmostEqual(p, frozen_p)
            mixture_log += log_outcome(p, y)
            fixed_log += log_outcome(frozen_p, y)
            hard_log += log_outcome(visit.hard_probability, y)
            self.assertAlmostEqual(mixture_log, logsumexp([fixed_log, hard_log])-math.log(2),
                                   places=10)
            model.update(b, bits, y, visit)
        self.assertEqual(set(model.gates), {1})
        self.assertEqual(source.seen, cut)
        self.assertEqual(len(source.events), 1)
        np.testing.assert_array_equal(source.nodes[1].weights, initial_posterior)
        np.testing.assert_array_equal(source.nodes[1].searches, initial_search)


if __name__ == "__main__":
    unittest.main()

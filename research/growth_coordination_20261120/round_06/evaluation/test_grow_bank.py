"""Small synthetic fixtures for width growth, tie breaking, rotation and numerical cost."""
import math
import random
import unittest
from types import SimpleNamespace

import numpy as np

from grow_bank import GrowBank
from cost_bank import warm_root


class GrowBankTests(unittest.TestCase):
    def test_growth_then_replacement_and_inheritance(self):
        model = GrowBank(warm_root(12, []))
        r = model._slates[0]
        rng = random.Random(7309)
        shadow_work = served_work = 0
        offsets = np.arange(-2., 3.)
        expected = []
        for block, width in enumerate((1, 2, 3)):
            self.assertEqual(len(r.mixture)-1, width)
            previous_ids = r.ids.copy()
            # Make the final shadow the unique useful association throughout this block.
            signal = previous_ids[-1]
            retained = r.sides[-1].copy()
            for _ in range(64):
                bits = tuple(rng.getrandbits(1) for _ in range(12))
                y = bits[signal]
                base = .5
                p, ticket = model.forecast(base, bits)
                self.assertTrue(0 < p < 1)
                self.assertEqual(tuple(previous_ids), tuple(r.ids))
                retained[y] += y * offsets - np.log1p(.5 * np.expm1(offsets))
                model.update(base, bits, y, ticket)
                shadow_work += 4-width
                served_work += width
            expected.append((64*(block+1), int(signal)))
            self.assertEqual([(e['step'], e['incoming']) for e in model.events], expected)
            after = len(r.mixture)-1
            self.assertEqual(after, min(width+1,3))
            winning_slot = r.ids.tolist().index(signal)
            self.assertLess(winning_slot, after)
            np.testing.assert_allclose(r.sides[winning_slot], retained, atol=1e-12)
            np.testing.assert_array_equal(r.sides[after:], 0.)
            np.testing.assert_allclose(np.exp(r.mixture), [.5]+[.5/after]*after)
        stats = model.accounting()
        self.assertEqual((stats['promotions'], stats['width_increases'], stats['replacements']), (3,2,1))
        self.assertEqual(stats['candidate_forecasts'], 4*192)
        self.assertEqual(stats['candidate_updates'], 4*192)
        self.assertEqual(stats['proposal_forecasts'], shadow_work)
        self.assertEqual(stats['proposal_updates'], shadow_work)
        self.assertEqual(stats['served_candidate_updates'], served_work)
        self.assertEqual(stats['mixture_forecast_terms'], served_work+192)
        self.assertEqual(stats['mixture_score_updates'], served_work+192)
        self.assertEqual(stats['state_array_bytes'], sum(a.nbytes for a in (model._offsets, model._indices,
            r.ids, r.incumbent, r.sides, r.mixture, r.scores)))

    def test_review_ties_by_feature_id_and_prior_only_on_admission(self):
        m = GrowBank(warm_root(9, []), block=2, margin=math.log(10))
        r = m._slates[0]
        r.mixture = np.array([-4., -8., -9., -3.])
        r.ids[:] = [6, 2, 1, 7]
        r.scores[:] = [-2., -9., -9., -9. + math.log(10) + 1e-6]
        m._review(0, r)
        self.assertEqual(m.events[-1]['outgoing'], 1)
        self.assertEqual(m.events[-1]['incoming'], 7)
        m = GrowBank(warm_root(9, []), block=2, margin=math.log(10))
        r = m._slates[0]
        r.ids[:] = [4, 6, 2, 7]
        r.scores[:] = [0., 5., 5., -1.]
        m._review(0, r)
        self.assertEqual(m.events[-1]['incoming'], 2)
        self.assertEqual(r.ids.tolist(), [4, 2, 0, 1])
        r.mixture[:] = [-14., -5., -2.]
        weights = r.mixture.copy()
        r.scores[:] = 0.
        m._review(0, r)
        np.testing.assert_array_equal(r.mixture, weights)
        self.assertEqual(r.ids.tolist(), [4, 2, 3, 5])
        self.assertEqual(m.accounting()['mixture_prior_resets'], 1)

    def test_route_clocks_budget_fallback_and_tickets(self):
        leaf_a, = warm_root(4, []).nodes
        leaf_b, = warm_root(4, []).nodes
        warm = SimpleNamespace(j=4, nodes=[(0,1), leaf_a, leaf_b])
        model = GrowBank(warm, block=2, margin=1e5)
        for route_bit in (1,0,0):
            bits = (route_bit, 1, 1, 1)
            _, ticket = model.forecast(.5, bits)
            model.update(.5, bits, 1, ticket)
        self.assertEqual(model.accounting()['proposal_reviews'], 1)
        self.assertEqual(model._slates[1].block_visits, 0)
        self.assertEqual(model._slates[2].block_visits, 1)
        self.assertEqual(len(set(model._slates[1].ids)), 4)
        np.testing.assert_array_equal(model._slates[1].sides[1:], 0.)
        self.assertTrue(np.any(model._slates[2].sides[1:] != 0.))
        with self.assertRaises(ValueError):
            model.update(.5, bits, 1, ticket)
        for leaf in (leaf_a, leaf_b):
            np.testing.assert_array_equal(leaf.weights, 0.)
            np.testing.assert_array_equal(leaf.searches, 0.)


if __name__ == '__main__':
    unittest.main()

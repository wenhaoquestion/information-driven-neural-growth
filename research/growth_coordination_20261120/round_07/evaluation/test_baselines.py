"""Synthetic checks for native, additive, compact and fixed-share comparators."""

from collections import Counter
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

import numpy as np

from baselines import FixedBank, FixedFour, NAMES, SHARE, make_baseline
from cost_bank import CostBank, warm_root
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from search_bank import SearchBank


def fixture():
    j = 8
    rng = np.random.default_rng(630112)
    rows = []
    for _ in range(380):
        x = tuple(int(v) for v in rng.integers(0, 2, size=j))
        b = float(rng.uniform(.12, .88))
        y = int(rng.random() < .15 + .7*x[1+x[0]])
        rows.append((b, x, y))
    leaves = [warm_root(j, [r for r in rows[:180] if r[1][0] == side]).nodes[0] for side in (0, 1)]
    return SimpleNamespace(j=j, nodes=[(0, 1), *leaves]), rows[:180], rows[180:]


def normalized(weights):
    prob = np.exp(weights-weights.max())
    return prob/prob.sum()


class TrackedBits:
    def __init__(self, bits):
        self.bits = bits
        self.reads = []

    def __len__(self):
        return len(self.bits)

    def __getitem__(self, j):
        v = self.bits[j]
        self.reads.append(j)
        return v


class BaselineTests(unittest.TestCase):
    def test_matched_prototype_bounds(self):
        warm, training, rows = fixture()
        names = {"fixed3": "three_bayes", "fixed4": "four_bayes", "full": "full_bayes",
                 "fixed3_share": "three_share", "fixed4_share": "four_share", "full_share": "full_share"}
        for native, matched in names.items():
            with self.subTest(native=native):
                head = make_baseline(native, warm, training)
                proto = SearchBank(warm, matched)
                visits = Counter()
                for b, x, y in rows:
                    p, t = head.forecast(b, x)
                    q, u = proto.forecast(b, x)
                    self.assertLess(abs(p-q), 1e-12)
                    head.update(b, x, y, t)
                    proto.update(b, x, y, u)
                    visits[1+x[0]] += 1
                mine = head.accounting(visits)
                other = proto.accounting()
                self.assertEqual(mine["candidate_pairs"], other["candidate_forecasts"])
                self.assertEqual(mine["selected"], other["selected"])
                self.assertEqual(mine["share_boundaries"], other["share_transitions"])

    def test_unchanged_paths(self):
        warm, training, rows = fixture()
        originals = {"full": FixedBank(warm), "fixed3": CostBank(warm, mode="fixed", budget=3),
                     "fixed4": CostBank(warm, mode="fixed", budget=4), "additive": FixedFour(warm, training)}
        for name, original in originals.items():
            with self.subTest(name=name):
                head = make_baseline(name, warm, training)
                for b, x, y in rows:
                    p, ticket = head.forecast(b, x)
                    reference, t = original.forecast(b, x)
                    self.assertAlmostEqual(p, reference, places=12)
                    head.update(b, x, y, ticket)
                    if name == "full":
                        original.update(b, y, t)
                    else:
                        original.update(b, x, y, t)

    def test_periodic_share_is_post_label_and_local(self):
        warm, training, rows = fixture()
        for name in ("full", "fixed3", "fixed4"):
            with self.subTest(name=name):
                shared = make_baseline(name+"_share", warm, training)
                plain = make_baseline(name, warm, training)
                count = Counter()
                for b, x, y in rows:
                    route = 1+x[0]
                    if count[route] == 64:
                        continue
                    p, t = shared.forecast(b, x)
                    p0, t0 = plain.forecast(b, x)
                    self.assertEqual(p, p0)
                    shared.update(b, x, y, t)
                    plain.update(b, x, y, t0)
                    count[route] += 1
                    original = normalized(plain.model.banks[route].log_odds)
                    if count[route] == 64:
                        prior = np.full(1+plain.k, .5/plain.k)
                        prior[0] = .5
                        original = (1-SHARE)*original + SHARE*prior
                    np.testing.assert_allclose(normalized(shared.model.banks[route].log_odds), original,
                                               rtol=1e-13, atol=1e-15)
                    self.assertEqual(shared.accounting(count)["share_boundaries"],
                                     sum(n//64 for n in count.values()))
                self.assertEqual(count, {1:64, 2:64})

    def test_input_access_and_work_units(self):
        warm, training, rows = fixture()
        for name in NAMES:
            with self.subTest(name=name):
                head = make_baseline(name, warm, training)
                before = head.accounting({})
                visits = Counter()
                f_reads = u_reads = 0
                for b, x, y in rows:
                    probes = TrackedBits(x)
                    _, ticket = head.forecast(b, probes)
                    f_reads += len(probes.reads)
                    probes.reads.clear()
                    head.update(b, probes, y, ticket)
                    u_reads += len(probes.reads)
                    visits[1+x[0]] += 1
                a = head.accounting(visits)
                self.assertEqual(a["raw_input_feature_reads"], f_reads+u_reads)
                self.assertEqual(f_reads, a["forecast_route_bit_reads"]+a["forecast_selected_bit_reads"])
                self.assertEqual(u_reads, a["update_route_bit_reads"]+a["update_selected_bit_reads"])
                self.assertEqual(a["state_array_bytes"], before["state_array_bytes"])
                self.assertEqual(a["shadow_pairs"], 0)
                self.assertEqual(a["candidate_pairs"], (0 if name == "additive" else head.k)*len(rows))
                self.assertEqual(a["additive_slope_updates"], (4 if name == "additive" else 0)*len(rows))
                self.assertEqual(a["candidate_offset_weight_updates"], 5*a["candidate_updates"])
                if name == "additive":
                    self.assertEqual(a["commission"]["additive_ridge_selection_rounds"], 8)
                    self.assertEqual(a["commission"]["additive_warm_label_updates_after_selection"], 180)
                elif name.startswith("fixed"):
                    self.assertEqual(a["commission"]["candidate_warm_offset_entries_ranked"], 160)


if __name__ == "__main__":
    unittest.main()

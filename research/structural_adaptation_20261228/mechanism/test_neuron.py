"""No experiment outcomes. Exact checks and small deterministic interface tests."""
from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from neuron import (FULL, H, LUT, METHODS, SUPPORT, TASKS, WARM, X, Learner,
                    grid, issue, resources)


def partition(bits):
    """Recover support and the unscaled first moment without using weights."""
    vertices = list(product((-1, 1), repeat=3))
    active = tuple(j for j in range(3)
                   if any(bits[i] != bits[i ^ (4 >> j)] for i in range(8)))
    k = sum(bits)
    q = tuple(sum(x[j] for x, keep in zip(vertices, bits) if keep) for j in range(3))
    return active, q, k * (8 - k)


def gain(cell, beta):
    _, q, denom = cell
    return Fraction(sum(a * b for a, b in zip(q, beta)) ** 2, denom)


class Menu(unittest.TestCase):
    def test_exact_cover(self):
        # Verify the geometric cases in the proof for all complementary pairs.
        cases = set()
        for mask in range(1, 128):
            bits = [(mask >> i) & 1 for i in range(8)]
            if sum(bits) > 4:
                bits = [1 - b for b in bits]
            active, q, _ = partition(bits)
            cases.add((len(active), sum(bits), tuple(sorted(map(abs, q)))))
        self.assertEqual(cases, {
            (1, 4, (0, 0, 4)), (2, 2, (0, 2, 2)), (2, 4, (0, 0, 0)),
            (3, 1, (1, 1, 1)), (3, 2, (0, 0, 0)), (3, 2, (0, 0, 2)),
            (3, 3, (1, 1, 1)), (3, 3, (1, 1, 3)), (3, 4, (0, 0, 0)),
            (3, 4, (0, 0, 2)), (3, 4, (0, 2, 2)), (3, 4, (2, 2, 2)),
        })

    def test_exposed(self):
        events = [partition((row > 0).astype(int).tolist()) for row in H]
        all_events = [partition([(m >> i) & 1 for i in range(8)]) for m in range(1, 128)]
        self.assertEqual(len(events), 25)
        for i, (active, q, _) in enumerate(events):
            self.assertEqual(active, tuple(np.flatnonzero(SUPPORT[i])))
            # Exposing scalar teachers include permutations/signs of (2,1,1).
            beta = tuple(int(np.sign(v)) * (2 if abs(v) == 3 else 1) for v in q)
            scores = [gain(c, beta) for c in events]
            self.assertEqual(scores[i], max(gain(c, beta) for c in all_events))
            self.assertGreater(scores[i], max(scores[:i] + scores[i+1:]))

    def test_fixed_weights(self):
        np.testing.assert_array_equal(FULL, H)
        for codes in (H, LUT):
            np.testing.assert_allclose(codes.mean(1), 0, atol=1e-15)
            np.testing.assert_allclose((codes ** 2).mean(1), 1)


class Clock(unittest.TestCase):
    def setUp(self):
        self.data = np.arange(4 * (WARM + TASKS) * 8).reshape(4, -1, 8) % 7 - 3.

    def test_prefix_and_pairing(self):
        changed = self.data.copy()
        changed[:, WARM + 2:] = X[:, 0] * 100
        for m in METHODS:
            cfg = grid(m)[0]
            c, p, _ = issue(m, cfg, self.data)
            d, q, _ = issue(m, cfg, changed)
            np.testing.assert_array_equal(p[:, :2], q[:, :2])
            if m not in ("dense", "table", "restart"):
                np.testing.assert_array_equal(c[:, :3], d[:, :3])
            single = issue(m, cfg, self.data[2:3])
            np.testing.assert_array_equal(single[1][0], p[2])

    def test_prices_and_emulators(self):
        expected = dict(zero=0, one=108, pair=404, wire=2500, axis=300,
                        mean=2500, table=12192, restart=2400, mirror=2500,
                        indexed=2500, dense=2500)
        for m in METHODS:
            c, p, fits = issue(m, grid(m)[0], self.data)
            counts = resources(m, c, fits)
            self.assertEqual(fits, expected[m])
            if m == "wire":
                original = p
                self.assertTrue((counts[:, 1] > 0).any())
            if m in ("mirror", "indexed"):
                np.testing.assert_array_equal(p, original)
                self.assertTrue((counts[:, 1] == 0).all())

    def test_signed_cancel(self):
        warm = np.array([[X[:, 2], -X[:, 2], X[:, 2], -X[:, 2]]])
        # First two cancel with a=1/2. The next two leave a small residual,
        # so put a constant but weaker signal on the first axis.
        warm += 0.4 * X[:, 0]
        for m, expected in [("wire", 2), ("mean", 0)]:
            learner = Learner(m, (0.5, 0., 1.), warm)
            self.assertEqual(learner.plan()[0], expected)


if __name__ == "__main__":
    unittest.main()

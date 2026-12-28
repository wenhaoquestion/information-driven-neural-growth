"""Exact identities and hand-built fixtures. No simulation draws."""
from fractions import Fraction as F
import unittest

import numpy as np

import experiment as ex
import policy as p


class Structure(unittest.TestCase):
    def test_risks(self):
        # A linear form in A, e1, e2 has variance equal to its squared norm.
        for sign in (1, -1):
            for relation in (1, -1):
                b = [F(1+sign*relation, 3), F(1, 3), F(sign, 3)]
                mse = sum((j*b[0] - a)**2 + sum(t*t for t in b[1:])
                          for j, a in ((1, 1), (sign, relation))) / 2
                self.assertEqual(mse, F(1, 3) if sign == relation else F(11, 9))
        for i in range(1001):
            r = F(i, 1000)
            prices = {0: F(13, 25), 1: F(11, 9)-8*r/3**2, -1: F(1, 3)+8*r/3**2}
            self.assertEqual(p.prefit(r), min(prices, key=prices.get))
            self.assertEqual(p.hard_risk(r), min(prices.values()))

    def test_regions(self):
        q = F(18, 25)
        self.assertEqual(p.value(p.hard_risk, F(1, 2), q), 0)
        self.assertEqual(p.value(p.linear_risk, F(1, 2), q), F(121, 4758))
        for score in p.GRID:
            self.assertEqual(sum(a*r for a, r in p.answers(score, q)), score)
            high = max(score, 1-score)
            t = F(79, 100)
            # Improvement from buying only when an answer changes the action.
            if high <= t:
                margin = q*high*(1-t) - (1-q)*(1-high)*t
            else:
                margin = q*(1-high)*t - (1-q)*high*(1-t)
            self.assertEqual(p.value(p.hard_risk, score, q), max(0, 8*margin/9))
        result = p.analytical(q)
        self.assertEqual(result["hard"]["buy_percentiles"], [*range(13, 35), *range(66, 88)])
        self.assertEqual(result["linear"]["buy_percentiles"], list(range(25, 76)))
        self.assertEqual(result["hard"]["net_vs_skip"], "136523/13921875")

    def test_bayes(self):
        # Reconstruct posterior weights from the two bivariate normal densities.
        z = np.array([[1., -2.], [2., 3.], [1., 1.], [-2., 0.]])
        r = np.array([0.12, 0.6, 0.9, 0.5])
        estimates, weights = [], []
        for sign, prior in ((1, r), (-1, 1-r)):
            d = np.array([1., sign])
            cov = np.eye(2) + np.outer(d, d)
            inv = np.linalg.inv(cov)
            weights.append(prior * np.exp(-0.5*((z @ inv)*z).sum(1)))
            estimates.append(z @ inv @ np.outer(d, d))
        expected = sum(w[:, None]*b for w, b in zip(weights, estimates))/sum(weights)[:, None]
        actual, _ = p.refit("bayes", r, np.zeros(4), z)
        np.testing.assert_allclose(expected, actual, atol=1e-14)
        projected, signs = p.refit("project", r, np.zeros(4), z)
        for i, point in enumerate(expected):
            distances = [((point - (point @ d)*np.array(d)/2)**2).sum()
                         for d in ([1, 1], [1, -1])]
            self.assertAlmostEqual(((point-projected[i])**2).sum(), min(distances))
        self.assertEqual(signs[-1], 1)


class Clock(unittest.TestCase):
    def test_releases(self):
        table = p.compile_tables(F(18, 25))
        self.assertEqual(table[0]["entropy"].sum(), table[0]["hard"].sum())
        i = np.arange(99, dtype=np.int16)
        d = np.ones_like(i, dtype=np.int8)
        z = np.column_stack([i, 99-i]).astype(float)
        choices = dict.fromkeys(p.FAMILIES, "hard")
        for name in p.METHODS:
            rule, schedule = p.strategy(name, choices)
            def panel(answer, cal, x):
                return ex.simulate(rule, schedule, table, (i, answer, cal, x))
            original = panel(d, z, None)
            mask, mode, route, gains, costs = original
            unbought_changed = panel(np.where(mask, d, -d), z, 123)
            for a, b in zip(original, unbought_changed):
                np.testing.assert_array_equal(a, b)
            np.testing.assert_array_equal(panel(-d, -z, None)[0], mask)
            np.testing.assert_array_equal(panel(d, z + 17, None)[1], mode)
            if name == "hard":
                reference = gains
            if name == "mirror":
                np.testing.assert_array_equal(gains, reference)
            if name.endswith("_match"):
                np.testing.assert_array_equal(mask, table[0]["hard"])
            expected = np.where(route == 0, 43, 23) + mask*20
            expected += {"bayes": 1, "project": 2}.get(rule, 0)
            np.testing.assert_array_equal(costs, expected)

    def test_incomplete_seal(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            with self.assertRaises(FileNotFoundError):
                ex.score(folder)
            self.assertEqual(list(folder.iterdir()), [])


if __name__ == "__main__":
    unittest.main()

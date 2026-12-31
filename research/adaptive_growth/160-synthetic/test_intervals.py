"""Check the decimal strings that readers see against exact rational bounds."""
from fractions import Fraction as F
import unittest

from forward import WIDTH, interval


class IntervalTests(unittest.TestCase):
    def test_decimal_boundaries(self):
        for x, expected in (
            (1, "[0.99, 1.01]"),
            (-1, "[-1.01, -0.99]"),
            (0, "[-0.01, 0.01]"),
        ):
            with self.subTest(x=x):
                self.assertEqual(interval(F(x), F(1, 100), 2), expected)

    def check_bounds(self, x, err, digits):
        tick = F(1, 10**digits)
        lo, hi = map(F, interval(x, err, digits)[1:-1].split(", "))
        self.assertTrue(lo <= x-err <= x+err <= hi)
        self.assertLess(x-err, lo+tick)
        self.assertGreater(x+err, hi-tick)
        self.assertLessEqual(hi-lo, 2*tick)

    def test_reported_contrasts(self):
        for x in (F(-109, 2000), F(1, 125)):
            with self.subTest(x=x):
                self.check_bounds(x, WIDTH, 22)

    def test_on_and_between_ticks(self):
        for digits in (2, 22, 30):
            tick = F(1, 10**digits)
            for n in range(-24, 25):
                for err in (0, tick/8, tick/4, tick/2):
                    with self.subTest(digits=digits, n=n, err=err):
                        self.check_bounds(n*tick/4, err, digits)


if __name__ == "__main__":
    unittest.main()

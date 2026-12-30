"""Numerical cross-check with a Cartesian grid in the two calibration variables."""
import csv
import math
from pathlib import Path

import numpy as np


def check():
    # Standard-normal coordinates under H=+. Use E[w^2 g] = p E_+[w g].
    z = (np.arange(500) - 249.5) / 25
    mass = np.exp(-z*z/2) / (25 * math.sqrt(2*math.pi))
    u2 = 1.5 * z[:, None]**2
    v2 = 0.5 * z[None, :]**2
    ratio = np.exp((v2-u2)*2/3)
    factor = mass[:, None]*mass[None, :] * u2 * (4/9)
    worst = 0.0
    rows = Path('variance.csv').read_text().splitlines()
    for a, b, k in csv.reader(rows[1:]):
        p = int(a) / int(b)
        approx = p * np.sum(factor / (1 + ((1-p)/p)*ratio))
        worst = max(worst, abs(approx - int(k)/10**20))
        if p == 0.5:
            print(f"Fair sign, no service noise: two {1-2*approx:.9f}, "
                  f"one {1-approx:.9f}, gap {approx:.9f}")
    print(f"Compared {len(rows)-1} directional variances with Gaussian integration.")
    assert worst < 1e-11
    print("Largest absolute discrepancy below 1e-11 (numerical check only).")


if __name__ == '__main__':
    check()

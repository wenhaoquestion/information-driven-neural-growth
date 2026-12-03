"""Reproduce the independent exchange-obstruction algebra checks.

Run from the project root with the unchanged existing environment:
    .venv/bin/python theory_line_20261011/research/check_exchange_obstruction.py

No training, package installation, or writes outside this script's directory.
The finite tests are numerical/exact-arithmetic checks, not mathematical proofs.
"""

from fractions import Fraction
import json
import os
from pathlib import Path
import platform

import numpy as np


def exact_loss(m, n, q, p):
    if p == n:
        return Fraction(0)
    return Fraction(q * m * (n - p), m * (n - p) + p * q)


def make_dictionary(m, n):
    old = np.zeros((m + n, m))
    old[:m] = np.eye(m)
    new = np.zeros((m + n, n))
    new[:m] = 1 / np.sqrt(m * n)
    new[m:] = np.eye(n) - np.ones((n, n)) / n
    target = np.r_[np.ones(m), np.zeros(n)]
    return old, new, target


def main():
    rng = np.random.default_rng(20261011)
    projection_error = 0.0
    gram_error = 0.0
    state_checks = 0
    threshold_checks = 0
    gap_checks = 0
    examples = []
    for m, n in [(5, 2), (8, 4), (12, 6), (31, 4)]:
        old, new, target = make_dictionary(m, n)
        assert np.allclose(old.T @ old, np.eye(m))
        assert np.allclose(new.T @ new, np.eye(n))
        assert np.allclose(old.T @ new, np.ones((m, n)) / np.sqrt(m * n))
        for q in range(m + 1):
            for p in range(n + 1):
                for _ in range(3):
                    oi = rng.choice(m, m - q, replace=False)
                    ni = rng.choice(n, p, replace=False)
                    design = np.c_[old[:, oi], new[:, ni]]
                    coef = np.linalg.lstsq(design, target, rcond=None)[0]
                    actual = np.linalg.norm(target - design @ coef) ** 2
                    projection_error = max(projection_error, abs(actual - float(exact_loss(m, n, q, p))))
                    if m - q > 0 and p > 0:
                        eig = np.linalg.eigvalsh(design.T @ design)
                        predicted = 1 - np.sqrt((m - q) * p / (m * n))
                        gram_error = max(gram_error, abs(eig[0] - predicted))
                    state_checks += 1
        for b in range(1, n):
            theta = Fraction(m * (n - b), n * (m - b))
            brute_threshold = min(
                exact_loss(m, n, q, p) / (q - p)
                for p in range(b + 1)
                for q in range(p + 1, m + 1)
            )
            assert brute_threshold == theta
            threshold_checks += 1
            for penalty in [theta / 4, theta / 2, theta * Fraction(3, 4)]:
                differences = [
                    exact_loss(m, n, q, p) + penalty * (p - q)
                    for p in range(b + 1)
                    for q in range(m + 1)
                    if p + q > 0
                ]
                predicted_gap = min(
                    penalty,
                    1 - penalty,
                    Fraction(m * (n - b), n) - penalty * (m - b),
                )
                assert min(differences) == predicted_gap
                assert predicted_gap > 0
                gap_checks += 1
            boundary = exact_loss(m, n, m, b) + theta * (b - m)
            assert boundary == 0
        b = n // 2
        penalty = Fraction(1, 4)
        examples.append({
            "m": m, "n": n, "b": b,
            "lambda": str(penalty),
            "theta_b": str(Fraction(m * (n - b), n * (m - b))),
            "width_ratio": m / n,
            "condition_number_bound": float((1 + np.sqrt(b / n)) / (1 - np.sqrt(b / n))),
            "old_objective": str(penalty * m),
            "compact_objective": str(penalty * n),
        })
    assert projection_error < 1e-10
    assert gram_error < 1e-10
    result = {
        "status": "all_checks_passed",
        "seed": 20261011,
        "environment": {"machine": platform.machine(), "cpu_count": os.cpu_count(), "numpy": np.__version__},
        "scope": "Small CPU-only projection/eigenvalue checks and rational exhaustive state enumeration; no trained-network experiment.",
        "state_checks": state_checks,
        "exact_threshold_checks": threshold_checks,
        "exact_gap_checks": gap_checks,
        "maximum_projection_error": projection_error,
        "maximum_gram_eigenvalue_error": gram_error,
        "examples": examples,
    }
    path = Path(__file__).with_name("exchange_obstruction_checks.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

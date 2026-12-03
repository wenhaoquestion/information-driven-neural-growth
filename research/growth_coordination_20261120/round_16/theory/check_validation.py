"""Finite-grid concentration constants and exact seven-row review enumeration."""

import argparse
from itertools import product
from math import ceil, comb, exp, isclose, log, log1p, sqrt


def sigmoid(eta):
    return 1 / (1 + exp(-eta))


def bernoulli_loss(eta, y):
    return log1p(exp(eta)) - y * eta


def tail(n, p, cutoff):
    return sum(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(cutoff, n + 1))


def deviation(m, n_eff, alpha=.05):
    return sqrt(2 * log(2 * m / alpha) / n_eff)


def history_bounds():
    print("95% maximum history gain error per row, both residuals selected:")
    for m in (1, 3, 10, 23, 66, 69, 95, 220):
        print(f"m={m:3d}  n=256: {deviation(m, 256):.6f}")
    for blocks in (23, 24):
        ws = [2**(-age / 4) for age in range(blocks)]
        n_eff = 64 * sum(ws)**2 / sum(w**2 for w in ws)
        print(f"{blocks} warm blocks: effective rows {n_eff:.6f}; "
              f"simultaneous pair/triple (286) bound {deviation(286, n_eff):.6f}")
    print(f"n=256 rows in 128 arbitrary-dependent pairs: m=10 {deviation(10, 128):.6f}")


def history_reuse(verify_native=False):
    # Two anchor signs are constant +1. The remaining ten coordinates give these
    # seven-row sign columns. Column 0 is also the constant negative main sign.
    masks = tuple(range(10))
    columns = [tuple(1 if mask & (1 << j) else -1 for j in range(7)) for mask in masks]
    assert columns[0] == (-1,) * 7
    assert len({tuple(a * z for z in col) for a in (-1, 1) for col in columns}) == 20
    entries = [(0.,) * 7]
    for col in columns:
        entries.extend(tuple(a * z for z in col) for a in (-1., -.5, .5, 1.))
    eta = -.4 - .65 + 1
    p = sigmoid(eta)
    outcomes = list(product((0, 1), repeat=7))
    masses = [p**sum(y) * (1 - p)**(7 - sum(y)) for y in outcomes]
    assert isclose(sum(masses), 1, abs_tol=1e-13)
    all_losses = []
    for y in outcomes:
        losses = [sum(bernoulli_loss(eta + d, bit) for d, bit in zip(ds, y)) for ds in entries]
        all_losses.append(losses)
        # Check the centered loss identity and its exact extremum over both chosen states.
        dots = [sum((bit - p) * d for d, bit in zip(ds, y)) for ds in entries]
        expected = [sum(log1p(exp(eta + d)) - p * (eta + d) for d in ds) for ds in entries]
        differences = [v - e for v, e in zip(losses, expected)]
        maximal = max(differences) - min(differences)
        max_z = max(abs(sum((bit - p) * z for z, bit in zip(col, y))) for col in columns)
        assert all(isclose(differences[0] - v, dot, abs_tol=1e-13)
                   for v, dot in zip(differences, dots))
        assert isclose(maximal, 2 * max_z, abs_tol=1e-13)

    fresh_chances = [sum(w for w, losses in zip(masses, all_losses)
                         if losses[0] - losses[i] >= log(10)) for i in range(len(entries))]
    reuse_pass = fresh_pass = open_probability = 0.
    passed_targets = set()
    selections = []
    for y, mass, losses in zip(outcomes, masses, all_losses):
        rounded = [round(v, 10) for v in losses]
        winner = min(range(len(entries)), key=rounded.__getitem__)
        selections.append(winner)
        if rounded[winner] >= rounded[0]:
            continue
        open_probability += mass
        fresh_pass += mass * fresh_chances[winner]
        if losses[0] - losses[winner] >= log(10):
            passed_targets.add(y)
            reuse_pass += mass
    targets = {tuple(int(a * z > 0) for z in col) for col in columns for a in (-1, 1)}
    assert passed_targets == targets and reuse_pass > .15
    assert max(fresh_chances) < .01 and isclose(open_probability, 1, abs_tol=1e-13)
    assert isclose(reuse_pass, .156816158, abs_tol=1e-9)
    assert isclose(fresh_pass, .007664216, abs_tol=1e-9)
    print(f"Reused selection block P(pass) {reuse_pass:.9f}; independent original panel "
          f"P(pass) {fresh_pass:.9f}; largest fixed nominee chance {max(fresh_chances):.9f}.")
    if verify_native:
        native_reviews(columns, entries, outcomes, selections, all_losses)


def native_reviews(columns, entries, histories, selections, all_losses):
    import sys
    from pathlib import Path

    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from generator_head import GeneratorHead

    # A 32-row Walsh design makes the first pair the sole correlate of its labels.
    # Repeating it four times guarantees the same warm winner for all seven-bit histories.
    masks = (0, 16, *range(1, 11))
    warm = np.array([[1 - 2 * ((i & mask).bit_count() % 2) for mask in masks]
                     for i in range(32)] * 4)
    warm_y = (warm[:, 0] * warm[:, 1] > 0).astype(int)
    panel = np.array([(1, 1, *z) for z in zip(*columns)])
    q = np.full(7, sigmoid(-1.05))
    empty = np.full(7, -1)
    for delay in (1, 2):
        cut = 4 + delay
        for bits, winner, losses in zip(histories, selections, all_losses):
            head = GeneratorHead(12, "served_parent", delay, cut)
            for t in range(cut + delay):
                if t >= delay:
                    settled = t - delay
                    labels = warm_y if settled == 0 else bits if settled == 4 else empty
                    head.release(settled, labels)
                issued = head.issue(t, np.full(len(warm), .5) if t == 0 else q,
                                    warm if t == 0 else panel)
                if t == cut:
                    assert head.entries[issued.anchor_id] == (0, 1, 1.)
                    assert tuple(issued.ranking["history_block_ids"]) == (1, 2, 3, 4)
                    assert issued.ranking["history_valid_rows"] == 7
                    assert issued.nominee_id == head.residual_ids[winner]
                    assert np.allclose(issued.probabilities, sigmoid(-.05), rtol=0, atol=1e-13)
                    expected = [sigmoid(-.05 + d) for d in entries[winner]]
                    assert np.allclose(issued.shadow_probabilities, expected, rtol=0, atol=1e-13)
            # The diagnostic deliberately repeats the old label vector on the new issue.
            rec = head.release(cut, bits)["review"]
            gain = losses[0] - losses[winner]
            assert isclose(rec["gain"], gain, abs_tol=1e-12)
            assert rec["installed"] == (gain >= log(10))
        print(f"Native delay {delay}: all {len(histories)} rankings, sealed panels and releases agree.")


def weak_null_and_pairs():
    # Same-pair sign reversal gives logit difference two on each fixed row.
    s, t = -1.05, .95
    shift = log1p(exp(t)) - log1p(exp(s))
    theta = shift / (t - s)
    cutoff = ceil((log(10) + 64 * shift) / (t - s))
    assert isclose(theta * (t - s) - shift, 0, abs_tol=1e-14)
    assert cutoff == 33 and tail(64, theta, cutoff) > .35
    print(f"Equal expected loss: theta {theta:.9f}, cutoff {cutoff}/64, "
          f"P(pass) {tail(64, theta, cutoff):.9f}.")

    s, t = -.05, .95
    ps, pt = sigmoid(s), sigmoid(t)
    thresholds = [k for k in range(4)
                  if 2 * (k * log(pt / ps) + (3 - k) * log((1 - pt) / (1 - ps))) >= log(10)]
    assert thresholds == [3] and ps**3 > .1
    print(f"Three independent hours with duplicated directions: P(pass) {ps**3:.9f}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true", help="also verify both native clocks with NumPy")
    args = parser.parse_args()
    history_bounds()
    history_reuse(args.native)
    weak_null_and_pairs()

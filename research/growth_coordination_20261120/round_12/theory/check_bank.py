"""Pathwise fixed-share identity for the registered mean-loss bank and a delayed release."""

import argparse
from itertools import product
import math
from pathlib import Path
import sys


OFFSETS = (0., -1., -.5, .5, 1.)
PRIOR = (.5, .125, .125, .125, .125)
SHARE = .05


def dot(a, b):
    return math.fsum(x*y for x, y in zip(a, b))


def probability(eta):
    return 1/(1+math.exp(-eta))


def outcome_probability(p, y):
    return p if y == 1 else 1-p


def row_panel(contents):
    """Each row supplies an issued base logit, a sign product, and a later valid binary label."""
    return [[outcome_probability(probability(base+offset*sign), label) for offset in OFFSETS]
            for base, sign, label in contents]


def strengths(rows):
    return [math.exp(math.fsum(math.log(row[i]) for row in rows)/len(rows)) for i in range(len(PRIOR))]


def updated(weights, arm_strength):
    z = dot(weights, arm_strength)
    return tuple((1-SHARE)*w*s/z+SHARE*p for w, s, p in zip(weights, arm_strength, PRIOR))


def transition(i, j):
    return (1-SHARE)*int(i == j) + SHARE*PRIOR[j]


def accounting(panels, delay, verify_paths=False):
    # after[t] is the virtual weight after t issue blocks, empty releases included.
    after = [PRIOR]
    for rows in panels:
        after.append(updated(after[-1], strengths(rows)) if rows else after[-1])
    total = raw_total = lag = slack = virtual_loss = 0.
    observed_strengths = []
    for t, rows in enumerate(panels):
        if not rows:
            continue
        w, ready = after[max(0, t-delay+1)], after[t]
        a = strengths(rows)
        observed_strengths.append(a)
        z_issued, z_ready = dot(w, a), dot(ready, a)
        block_total = -math.fsum(math.log(dot(w, r)) for r in rows)
        block_mean = block_total/len(rows)
        local_slack = -math.log(z_issued)-block_mean
        assert local_slack >= -1e-13
        total += block_mean
        raw_total += block_total
        lag += math.log(z_ready/z_issued)
        slack += local_slack
        virtual_loss -= math.log(z_ready)
    assert math.isclose(total, virtual_loss+lag-slack, rel_tol=1e-12, abs_tol=1e-12)
    if verify_paths:
        terms = []
        for path in product(range(len(PRIOR)), repeat=len(observed_strengths)):
            mass = PRIOR[path[0]]*observed_strengths[0][path[0]]
            for t in range(1, len(path)):
                mass *= transition(path[t-1], path[t])*observed_strengths[t][path[t]]
            terms.append(mass)
        assert math.isclose(-math.log(math.fsum(terms)), virtual_loss, rel_tol=1e-13)
    return total, raw_total, lag, slack


def first_two():
    pos = row_panel([(0, 1, 1)])
    neg = row_panel([(0, 1, 0)])
    same = accounting([pos, pos], 2, True)[2]
    opposite = accounting([pos, neg], 2, True)[2]
    assert same > 0 > opposite
    mixed = row_panel([(.3, 1, 1), (-.2, -1, 1), (.8, 1, 0)])
    _, _, _, slack = accounting([pos, [], neg, mixed, pos], 2, True)
    assert slack > 0
    return same, opposite


def length_example():
    pos = row_panel([(0, 1, 1)])
    neg = row_panel([(0, 1, 0)])
    cycles = 12
    for delay in (1, 2):
        short_pos = [pos, neg*64]*cycles
        long_pos = [pos*64, neg]*cycles
        u, l, _, _ = accounting(short_pos, delay)
        v, g, _, _ = accounting(long_pos, delay)
        assert abs(u-v) < 1e-12
        plus, minus = probability(1.), probability(-1.)
        best = -cycles*(64*math.log(plus)+math.log(minus))
        assert best < min(l, g)
        print(f"L={delay}: equal block-mean totals {u:.9f}; "
              f"short-positive/long-positive bank excess versus the best fixed entry "
              f"{l-best:.9f}, {g-best:.9f} nats.")


def check_production():
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prototype"))
    from panel_head import PanelHead

    # Warm blocks, unequal scored lengths, duplicate covariates and an
    # all-invalid release exercise the same ordered update as the algebra.
    panels = [[(0., 1, 1)], [(.2, -1, 0)], [(0., 1, None)]*2,
              [(.4, -1, 1), (0., 1, 0)], [(0., 1, 1)]*64, [(0., 1, 0)]]
    max_gap = 0.
    for delay in (1, 2):
        head = PanelHead(2, "bank", delay, 2)
        weights = PRIOR
        for t, panel in enumerate(panels):
            if t >= delay:
                past = panels[t-delay]
                head.release(t-delay, [y for _, _, y in past])
                valid = row_panel([r for r in past if r[2] is not None])
                if valid:
                    weights = updated(weights, strengths(valid))
            bases = np.array([probability(base) for base, _, _ in panel])
            signs = np.array([[1, sign] for _, sign, _ in panel], dtype=np.int8)
            issued = head.issue(t, bases, signs).probabilities
            reference = [dot(weights, [probability(base+d*sign) for d in OFFSETS])
                         for base, sign, _ in panel]
            max_gap = max(max_gap, max(abs(p-q) for p,q in zip(issued,reference)))
            np.testing.assert_allclose(head.weights, weights, atol=3e-15, rtol=0.)
    assert max_gap < 3e-15
    print("Maximum deviation from native issued probabilities:", max_gap)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true")
    args = parser.parse_args()
    print("Two-block stale-weight log price (same and opposite labels):", first_two())
    length_example()
    if args.prototype:
        check_production()

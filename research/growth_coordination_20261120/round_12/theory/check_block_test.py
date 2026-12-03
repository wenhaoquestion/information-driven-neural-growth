"""Finite checks of a single frozen challenger, selective releases and repeated tests."""

from itertools import product
import math


THRESHOLD = math.log(10)
OFFSETS = (0., -1., -.5, .5, 1.)
DECAY = 2**(-.25)


def shifted(p, delta):
    return p*math.exp(delta)/(1+p*math.expm1(delta))


def log_ratio(p, delta, y):
    return y*delta - math.log1p(p*math.expm1(delta))


def cutoff(n, p, delta):
    return math.ceil((THRESHOLD + n*math.log1p(p*math.expm1(delta)))/delta)


def product_check(qs, old, new, mask):
    """Enumerate the null and challenger probabilities on every complete panel."""
    ps = [shifted(q, d) for q, d in zip(qs, old)]
    aa = [shifted(q, d) for q, d in zip(qs, new)]
    expectation = pass_null = pass_alt = 0.
    for ys in product((0, 1), repeat=len(qs)):
        null_mass = math.prod(p if y else 1-p for p, y in zip(ps, ys))
        alt_mass = math.prod((a if y else 1-a) if use else (p if y else 1-p)
                             for p, a, y, use in zip(ps, aa, ys, mask))
        gain = math.fsum(log_ratio(p, dc-di, y) for p, di, dc, y, use in zip(ps, old, new, ys, mask) if use)
        assert math.isclose(math.log(alt_mass/null_mass), gain, abs_tol=5e-14)
        expectation += null_mass*math.exp(gain)
        if any(mask) and gain >= THRESHOLD:
            pass_null += null_mass
            pass_alt += alt_mass
    assert math.isclose(expectation, 1., abs_tol=5e-14)
    assert pass_null <= .1 and pass_alt >= 10*pass_null-1e-14
    return pass_null


def sharp_ceiling(shifts):
    """Maximum over calibrated hourly marginals and dependence at fixed logit gaps."""
    if sum(map(abs, shifts)) <= THRESHOLD:
        return 0.
    lo, hi = 0., 1.
    for _ in range(64):
        s = (lo+hi)/2
        gain = -math.fsum(math.log(s+(1-s)*math.exp(-abs(d))) for d in shifts)
        if gain > THRESHOLD:
            lo = s
        else:
            hi = s
    return (lo+hi)/2


def check_ceiling(shifts):
    s = sharp_ceiling(shifts)
    assert 0 < s < 1
    # A single common Bernoulli(s) picks the favorable labels simultaneously.
    favored = [int(d >= 0) for d in shifts]
    ps = [s if y else 1-s for y in favored]
    gain_win = math.fsum(log_ratio(p, d, y) for p, d, y in zip(ps, shifts, favored))
    gain_loss = math.fsum(log_ratio(p, d, 1-y) for p, d, y in zip(ps, shifts, favored))
    assert math.isclose(gain_win, THRESHOLD, abs_tol=4e-14) and gain_loss < 0
    # Move off the numerical threshold to check a strict crossing as well.
    safe = s-1e-7
    assert math.fsum(log_ratio(safe if y else 1-safe, d, y)
                     for d, y in zip(shifts, favored)) > THRESHOLD
    return s


def selective_release():
    n = 64
    k = cutoff(n, .5, 1.)
    iid_pass = sum(math.comb(n, i) for i in range(k, n+1))/2**n
    k_keep = math.ceil(THRESHOLD/log_ratio(.5, 1., 1))
    reject = sum(math.comb(n, i) for i in range(k_keep))/2**n
    assert (k, k_keep) == (42, 7)
    assert 0 < iid_pass < .1 and reject < 5e-12
    print(f"Complete IID fair panel: {iid_pass:.14f}; retain successes only: {1-reject:.14f}")


def repeated_opener():
    # Every pair of historical row log scores differs by at most one in this fixture.
    row_gains = {y: [log_ratio(.5, d, y) for d in OFFSETS] for y in (0, 1)}
    assert all(max(g)-min(g) <= 1+1e-15 for g in row_gains.values())
    winner = OFFSETS.index(1.)
    positive_gap = row_gains[1][winner] - max(row_gains[1][:winner])
    gap = 64/(1-DECAY)*(positive_gap*(1-DECAY**12)-DECAY**12)
    assert gap > 1. and 64*row_gains[1][winner] > THRESHOLD
    for delay in (1, 2):
        # Also check a realized schedule after prolonged all-failure history.
        scores = [64*g/(1-DECAY) for g in row_gains[0]]
        pending = None
        installed = False
        for issue in range(1, 19):
            due = issue-delay
            label = int(due >= 1)
            if pending is not None and pending[0] == due:
                installed = 64*row_gains[label][pending[1]] >= THRESHOLD
                pending = None
            scores = [DECAY*v+64*r for v, r in zip(scores, row_gains[label])]
            if installed:
                break
            if pending is None:
                rounded = [round(v, 12) for v in scores]
                best = max(range(1, len(scores)), key=rounded.__getitem__)
                if rounded[best] > rounded[0]:
                    pending = (issue, best)
        assert installed
    print(f"Minimum historical lead after 12 all-success releases: {gap:.6f} nats")


if __name__ == "__main__":
    # Deletion from an occupied +1 slot, a swap including duplicate rows, and empty eligibility.
    deletion = product_check([.5]*4, [1.]*4, [0.]*4, [True]*4)
    assert math.isclose(deletion, (1-shifted(.5, 1.))**4)
    product_check([.3, .4, .65, .8, .7, .2], [-1, 1, -1, 1, -1, 1],
                  [1, 1, 1, -1, 1, -1], [True, True, False, True, True, True])
    assert product_check([.4, .6], [-.5, .5], [-.5, .5], [True, True]) == 0
    assert product_check([.4, .6], [-1., 1.], [1., -1.], [False, False]) == 0
    print(f"Four-row deletion, calibrated IID incumbent: {deletion:.12f}")
    for delta in (1., 2.):
        s = check_ceiling([delta]*64)
        closed = (math.exp(-THRESHOLD/64)-math.exp(-delta))/(1-math.exp(-delta))
        assert math.isclose(s, closed, abs_tol=1e-14)
        print(f"64-row sharp marginal-only ceiling, shift {delta:g}: {s:.12f}")
    check_ceiling([0., 0., 1., -1., 2., -2., .5, -.5])
    assert sharp_ceiling([.5, 0., 1.]) == 0.
    selective_release()
    repeated_opener()

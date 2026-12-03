"""Finite allowance effects on prescribed forecast panels. No source data or deployments."""

from dataclasses import dataclass
from decimal import Decimal as D, getcontext
from itertools import combinations_with_replacement, product
from math import comb

getcontext().prec = 60
ONE, TWO = D(1), D(2)
N = 64
B = D(".05") * N


def charge(d, exposure):
    return sum((-(1 - exposure * x).ln() for x in d), D(0))


def maximize(d, available):
    if charge(d, ONE) <= available:
        return ONE
    lo, hi = D(0), ONE
    for _ in range(150):
        mid = (lo + hi) / 2
        if charge(d, mid) <= available:
            lo = mid
        else:
            hi = mid
    assert charge(d, lo) <= available
    return lo


def envelope():
    # Each enumerated vector has the same count, sum and exact maximum.
    n, total, u = 4, D("1.2"), D(".6")
    equal = [u] + [(total - u) / (n - 1)] * (n - 1)
    packed = [u] * int(total // u) + [D(0)] * (n - int(total // u))
    free = D(".40")
    low, high = maximize(packed, free / 2), maximize(equal, free / 2)
    scores = []
    for vals in combinations_with_replacement(range(7), n):
        if max(vals) != 6 or sum(vals) != 12:
            continue
        d = [D(v) / 10 for v in vals]
        w = maximize(d, free / 2)
        assert low - D("1e-42") <= w <= high + D("1e-42")
        scores.append(w)
    assert abs(min(scores) - low) + abs(max(scores) - high) < D("1e-42")
    # A heterogeneous noninteger D/u extremizer retains one residual row.
    a = [D(".6"), D(".6"), D(".3"), D(0)]
    b = [D(".6"), D(".3"), D(".3"), D(".3")]
    assert maximize(a, free / 2) < maximize(b, free / 2)
    print("sharp exposure, n=4 D=1.2 max=.6 F=.4", float(low), float(high))
    # Positive and negative shifts can share an hour but choose their own
    # adverse binary target. Include exact agreement in the panel.
    r = list(map(D, (".2", ".8", ".3", ".5")))
    p = list(map(D, (".4", ".4", ".3", ".7")))
    lam = D(".37")
    ds = [(b - a) / (1 - a) if b >= a else (a - b) / a for a, b in zip(r, p)]
    m = [a + lam * (b - a) for a, b in zip(r, p)]
    xs = [
        sum(((a / b if y else (1 - a) / (1 - b)).ln() for a, b, y in zip(r, m, ys)), D(0))
        for ys in product((0, 1), repeat=len(r))
    ]
    assert abs(max(xs) - charge(ds, lam)) < D("1e-56")


@dataclass(frozen=True)
class Panel:
    free: D
    exposure: D
    reserve: D
    gain: D
    observed_gain: D  # gain on valid outcomes before applying the clipping comparator


def run(blocks, lag=1, clip=False, p=D(".75")):
    # r=.5, homogeneous p>.5; every panel remains outstanding until first release.
    d = 2 * p - 1
    full = -N * (1 - d).ln()
    capital = B
    pending = {}
    out = []
    for t, positives in enumerate(blocks):
        due = t - lag
        if due in pending:
            old = pending.pop(due)
            capital += min(D(0), old.gain) if clip else old.gain
        free = capital - sum((old.reserve for old in pending.values()), D(0))
        budget = min(full, free / 2)
        lam = ONE if budget == full else (1 - (-budget / N).exp()) / d
        reserve = -N * (1 - lam * d).ln()
        # The homogeneous inverse is evaluated by Decimal exp/ln.
        assert abs(reserve - budget) < D("1e-55")
        if positives is None:
            gain = -reserve
            profit = D(0)
        else:
            gain = positives * (1 + lam * d).ln() + (N - positives) * (1 - lam * d).ln()
            profit = gain
        assert gain >= -reserve - D("1e-55") and free >= B / (TWO**t) - D("1e-47")
        issue = Panel(free, lam, reserve, gain, profit)
        pending[t] = issue
        out.append(issue)
    return out


def expected_gain(p, lam):
    d = 2 * p - 1
    return N * (p * (1 + lam * d).ln() + (1 - p) * (1 - lam * d).ln())


def depletion_recovery():
    p = D(".75")
    k = 10
    ideal = expected_gain(p, ONE)
    for lag in (1, 2):
        seq = run([None] * k + [N] * 55, lag)
        no = run([None] * k + [N] * 55, lag, True)
        for i in range(k + 1):
            assert abs(seq[i].free - B / 2**i) < D("1e-51")
        j = next(t for t in range(k, len(seq)) if seq[t].exposure >= seq[0].exposure)
        print(
            "lag",
            lag,
            "lambda first/after 10 missing",
            float(seq[0].exposure),
            float(seq[k].exposure),
            "next expected gain/full",
            float(expected_gain(p, seq[k].exposure)),
            float(ideal),
            "fully favorable blocks issued until first recovered exposure",
            j - k,
        )
        assert all(s.exposure >= a.exposure - D("1e-51") for s, a in zip(seq, no))
        assert max(a.exposure for a in no[k:]) <= seq[k].exposure + D("1e-51")
        print("  unclipped/clipped at recovery", float(seq[j].exposure), float(no[j].exposure))
    rapid = run([N, 0, N], 1)
    slow = run([N, 0, N], 2)
    assert rapid[1].exposure > slow[1].exposure and rapid[2].exposure < slow[2].exposure
    print(
        "profit then loss, free at issues 1–3", [[float(t.free) for t in s] for s in (rapid, slow)]
    )
    clipped = run([N, 0], 1, True)
    delta = (
        rapid[0].observed_gain
        + rapid[1].observed_gain
        - clipped[0].observed_gain
        - clipped[1].observed_gain
    )
    assert abs(delta + rapid[0].observed_gain / 2) < D("1e-51")
    print("reinvest minus clipped realized gain on two panels", float(delta))
    # Verify the exposure order on every such four-panel release path for both clocks.
    for path in product((None, 0, 25, N), repeat=4):
        for lag in (1, 2):
            rr = run(path, lag)
            cc = run(path, lag, True)
            assert all(q.exposure >= s.exposure - D("1e-51") for q, s in zip(rr, cc))


def starvation():
    # Below the saturation boundary the capital multiplier is dominated
    # pathwise by Z=.5+K/N. Verify negative log drift and a positive exponent.
    p = D(".5005")
    probs = [D(comb(N, k)) * p**k * (1 - p) ** (N - k) for k in range(N + 1)]
    factors = [D(".5") + D(k) / N for k in range(N + 1)]
    assert abs(sum(probs) - 1) < D("1e-55")
    drift = sum(prob * z.ln() for prob, z in zip(probs, factors))
    moment = sum(prob * z.sqrt() for prob, z in zip(probs, factors))
    assert drift < D("-.001") and moment < D(".9999")
    # One can reach the binding regime from the registered primary budget
    # with the same r,p, with previously unresolved warm-equal panels at zero.
    bound = -2 * N * (2 - 2 * p).ln()
    seq = run([None] * 80, 1, p=p)
    first = next(i for i, r in enumerate(seq) if r.free <= bound / 16)
    chance = 1 - (seq[first].free / bound).sqrt()
    assert chance >= D(".75")
    print(
        "IID truth p=.5005, full-panel expected gain",
        float(expected_gain(p, ONE)),
        "E log Z",
        float(drift),
        "E sqrt Z",
        float(moment),
        "binding boundary",
        float(bound),
        "missing blocks",
        first,
        "free",
        float(seq[first].free),
        "conditional persistence lower bound",
        float(chance),
    )


if __name__ == "__main__":
    envelope()
    depletion_recovery()
    starvation()

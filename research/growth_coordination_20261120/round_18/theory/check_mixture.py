"""Direct issued-row scoring for two-expert delayed, tempered mixtures."""

from math import comb, exp, fsum, isclose, log, log1p, sin


def logistic(x):
    if x >= 0:
        return 1 / (1 + exp(-x))
    e = exp(x)
    return e / (1 + e)


def log_two_mean_exp(log_a, log_b):
    hi, lo = max(log_a, log_b), min(log_a, log_b)
    return hi + log1p(exp(lo - hi)) - log(2)


def loss(prob, y):
    return -log(prob) if y else -log1p(-prob)


def run(panels, M, delay, rate=None, use_lanes=True):
    rate = 1 / M if rate is None else rate
    lanes = delay if use_lanes else 1
    # Only a due release can modify the actual odds used for the next issue.
    odds = [0.0] * lanes
    archived = []
    lane_totals = [[0.0, 0.0] for _ in odds]
    rows = []
    for t, panel in enumerate(panels):
        assert len(panel) <= M
        if t >= delay:
            old = t - delay
            rloss, ploss = archived[old]
            odds[old % lanes] += rate * (rloss - ploss)
        lane = t % lanes
        weight = logistic(odds[lane])
        valid = [(r, p, y) for r, p, y in panel if y is not None]
        rloss = fsum(loss(r, y) for r, p, y in valid)
        ploss = fsum(loss(p, y) for r, p, y in valid)
        mixloss = fsum(loss((1 - weight) * r + weight * p, y) for r, p, y in valid)
        archived.append((rloss, ploss))
        rsum, psum = lane_totals[lane]
        if use_lanes and rate == 1 / M:
            assert isclose(weight, logistic((rsum - psum) / M), abs_tol=2e-13)
            increment = M * (
                log_two_mean_exp(-rsum / M, -psum / M)
                - log_two_mean_exp(-(rsum + rloss) / M, -(psum + ploss) / M)
            )
            assert mixloss <= increment + 2e-10
        lane_totals[lane] = [rsum + rloss, psum + ploss]
        rows.append((mixloss, rloss, ploss, weight))
        if use_lanes and rate == 1 / M:
            bound = fsum(-M * log_two_mean_exp(-a / M, -b / M) for a, b in lane_totals)
            assert fsum(v[0] for v in rows) <= bound + 1e-9
    return rows


def complete_panel(y, M):
    return [(2 / 3, 1 / 3, y)] * M


def cumulative(rows):
    return tuple(fsum(x[i] for x in rows) for i in range(3))


def all_success(M, delay, k):
    rows = run([complete_panel(1, M)] * (delay * k), M, delay)
    mixture, reference, _ = cumulative(rows)
    regret = mixture - reference
    exact = delay * M * (log(2) - log1p(2.0 ** (-k)))
    assert abs(regret - exact) < 1e-9
    return regret


def alternating(M, delay, rate):
    cycles = 8
    panels = [complete_panel(int((t // delay) % 2 == 0), M) for t in range(2 * delay * cycles)]
    rows = run(panels, M, delay, rate)
    m, r, p = cumulative(rows)
    a, b = 2 / 3, 1 / 3
    wrong_weight = logistic(rate * M * log(a / b))
    next_failure = (1 - wrong_weight) * a + wrong_weight * b
    per_pair = M * log(2 * a * b / next_failure)
    assert abs(r - p) < 1e-10 and abs((m - r) - delay * cycles * per_pair) < 1e-9
    return per_pair, m - r


def minimax_lower(M, delay, groups):
    # The equal-prior classifier sees one new bit per d*M repeated labels.
    # Exchange symmetry lets us average its posterior entropy under expert 1.
    entropy = 0.0
    for k in range(groups + 1):
        abs_odds = abs((2 * k - groups) * log(2))
        tail = exp(-abs_odds)
        h = log1p(tail) + abs_odds * tail / (1 + tail)
        entropy += comb(groups, k) * (2 / 3) ** k * (1 / 3) ** (groups - k) * h
    return delay * M * (log(2) - entropy)


def main():
    M = 64
    for d in (1, 2):
        print(
            f"delay {d}, sharp lifetime constants artificial/public",
            *(round(d * n * log(2), 9) for n in (64, 1488)),
        )
        print(
            "  homogeneous all-success regret over 20 issues/lane", round(all_success(M, d, 20), 9)
        )
        for rate in (0.5 / M, 1 / M, 1.1 / M, 1.0):
            step, overall = alternating(M, d, rate)
            print(
                f"  exponent {rate:.7g}: excess per alternating pair {step:.9f}, 8 cycles/lane {overall:.9f}"
            )
            assert (step > 1e-9) == (rate > 1 / M)
    cert = minimax_lower(64, 2, 96)
    assert 88.58 < cert < 2 * 64 * log(2)
    print(
        "every delayed forecaster, two bounded experts: minimax lower bound after 192 issues", cert
    )
    # Six-panel periodic pattern under a single shared stale posterior.
    panels = [complete_panel(int(t % 6 < 3), M) for t in range(6 * 8)]
    rows = run(panels, M, 2, use_lanes=False)
    for start in range(6, len(rows), 6):
        m, r, p = cumulative(rows[start : start + 6])
        assert abs((m - r) - M * log(6 / 5)) < 1e-10 and abs(r - p) < 1e-10
    print("single stale posterior, delay 2: excess after first cycle per +++---", M * log(6 / 5))
    run(panels, M, 2)
    # Different panel sizes, row-varying original forecasts, arbitrary missing
    # cases, including a fully missing issue. Check every prefix in both clocks.
    heterogeneous = [
        [
            (
                logistic(0.6 * sin(t + i)),
                logistic(0.6 * sin(t + i) + 0.9 * sin(2 * t + i)),
                None if t % 6 == 1 or (2 * i + t) % 7 == 0 else int((t * i + i + 1) % 3 > 0),
            )
            for i in range(1 + (11 * t) % 64)
        ]
        for t in range(30)
    ]
    for d in (1, 2):
        run(heterogeneous, M, d)
    hidden = [complete_panel(None, M)] * 5
    rows = run(hidden, M, 2)
    assert all(x == (0.0, 0.0, 0.0, 0.5) for x in rows)
    completed = 5 * M * log(4 / 3)
    assert completed > 2 * M * log(2)
    print("five permanently missing, later filled as successes: fixed-issuance excess", completed)
    print("Checked heterogeneous masks and original forecasts on every prefix.")


if __name__ == "__main__":
    main()

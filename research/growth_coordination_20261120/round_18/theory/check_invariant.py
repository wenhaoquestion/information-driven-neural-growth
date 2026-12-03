"""Exhaustive synthetic label/mask checks for the delayed reservation identity."""

from collections import Counter
from itertools import product
from math import fsum, isclose, log, log1p


BUDGET = 0.1  # 0.05 times the two intended rows per issue
TOL = 2e-12


def forecast(block, arrived):
    # Each panel is chosen from the actually arrived indications; missing labels stay missing.
    if not arrived:
        return (0.52, 0.31), (0.87, 0.12)
    previous = arrived[-1]
    if previous == (None, None):
        return (0.41, 0.62), (0.41, 0.62)
    if previous == (1, 1):
        return (0.38, 0.72), (0.3801, 0.7198)
    count = sum(v for v in previous if v is not None)
    if (block + count) % 2:
        return (0.44, 0.63), (0.73, 0.24)
    return (0.38, 0.49), (0.14, 0.81)


def choose(ref, proposal, free):
    ds = [(p - r) / (1 - r) if p >= r else (r - p) / r for r, p in zip(ref, proposal)]

    def charge(weight):
        return fsum(-log1p(-weight * d) for d in ds)

    if charge(1.0) <= free / 2:
        weight = 1.0
    else:
        lo, hi = 0.0, 1.0
        for _ in range(56):
            mid = (lo + hi) / 2
            if charge(mid) <= free / 2:
                lo = mid
            else:
                hi = mid
        weight = lo
        assert charge(hi) > free / 2
    original = []
    for r, p, d in zip(ref, proposal, ds):
        m = (1 - weight) * r + weight * p
        # Independent loss calculation uses both original outcome probabilities.
        loss = (log((1 - r) / (1 - m)), log(r / m))
        w = -log1p(-weight * d)
        assert isclose(max(loss), w, abs_tol=1e-15)
        original.append((loss, w))
    assert fsum(w for _, w in original) <= free / 2
    return weight, original


def run(delay, reinvest):
    counters = Counter()
    largest_excess = float("-inf")
    least_free = float("inf")
    for observations in product((None, 0, 1), repeat=6):
        capital, pending, discarded_profit = BUDGET, 0.0, 0.0
        archived, known, arrived = [], {}, []

        def audit(c, e, discarded):
            nonlocal largest_excess, least_free
            # known[i] = None is permanently unobserved; an absent key is pending.
            fixed = fsum(
                loss[known[i]] for i, (loss, _) in enumerate(archived) if known.get(i) is not None
            )
            free_outcomes = [loss for i, (loss, _) in enumerate(archived) if known.get(i) is None]
            values = [
                fixed + fsum(loss[y] for loss, y in zip(free_outcomes, ys))
                for ys in product((0, 1), repeat=len(free_outcomes))
            ]
            direct = max(values)
            raw_pending = fsum(w for i, (_, w) in enumerate(archived) if i not in known)
            assert isclose(e, raw_pending, abs_tol=TOL)
            assert isclose(direct, BUDGET - (c - e) - discarded, abs_tol=TOL)
            assert direct <= BUDGET + TOL and c >= e - TOL
            largest_excess = max(largest_excess, direct)
            least_free = min(least_free, c - e)
            counters["prefixes"] += 1

        def settle(block):
            nonlocal capital, pending, discarded_profit
            start_c, start_e, start_d = capital, pending, discarded_profit
            prior_free = start_c - start_e
            gain = processed_work = 0.0
            observed = observations[2 * block : 2 * block + 2]
            for j, y in enumerate(observed, start=2 * block):
                loss, w = archived[j]
                known[j] = y
                gain -= w if y is None else loss[y]
                processed_work += w
                # A partly resolved panel clips its running net anew each time.
                capital = start_c + (gain if reinvest else min(gain, 0.0))
                pending = start_e - processed_work
                discarded_profit = start_d + (0.0 if reinvest else max(gain, 0.0))
                audit(capital, pending, discarded_profit)
                assert capital - pending >= prior_free - TOL
                prior_free = capital - pending
            arrived.append(observed)
            counters["profitable panels"] += gain > TOL
            counters["negative panels"] += gain < -TOL

        def issue(block):
            nonlocal pending
            ref, proposal = forecast(block, arrived)
            free = capital - pending
            weight, rows = choose(ref, proposal, free)
            counters["interior"] += 0 < weight < 1
            counters["all equal"] += ref == proposal
            counters["full divergent"] += weight == 1 and ref != proposal
            for row in rows:
                archived.append(row)
                pending += row[1]
                audit(capital, pending, discarded_profit)
            assert capital - pending >= free / 2 - TOL

        for t in range(3 + delay):
            if t >= delay:
                settle(t - delay)
            if t < 3:
                issue(t)
        assert len(known) == 6 and abs(pending) < TOL
        counters["operational histories"] += 1
        counters["latent label/mask histories"] += 2 ** observations.count(None)
    assert counters["operational histories"] == 729
    assert counters["latent label/mask histories"] == 4096
    assert counters["prefixes"] == 729 * 12
    for event in (
        "interior",
        "all equal",
        "full divergent",
        "profitable panels",
        "negative panels",
    ):
        assert counters[event] > 0
    print(
        f"lag={delay} reinvest={reinvest}: 729 observable histories, 4096 label/mask histories, "
        f"{counters['prefixes']} partial/full prefixes; peak attainable excess {largest_excess:.9f}, "
        f"minimum free capital {least_free:.9f}."
    )


def counterexamples():
    b = 0.05
    wrong = []
    for delay, omit_pending, omit_missing in ((2, True, False), (1, False, True)):
        capital, pending = b, 0.0
        saved = []
        for t in range(3):
            if t >= delay:
                loss, w = saved[t - delay]
                pending -= w
                capital -= 0.0 if omit_missing else loss[0]
            _, rows = choose((0.5,), (0.9,), capital if omit_pending else capital - pending)
            saved.extend(rows)
            pending += rows[0][1]
        wrong.append(sum(loss[0] for loss, _ in saved))
    assert isclose(wrong[0], 1.25 * b, abs_tol=TOL) and isclose(wrong[1], 1.5 * b, abs_tol=TOL)

    costs = {}
    for ys in product((0, 1), repeat=2):
        costs[ys] = fsum(log(0.5 / (m if y else 1 - m)) for m, y in zip((0.75, 0.25), ys))
    uniform = max(costs[(0, 0)], costs[(1, 1)])
    mixed = max(costs.values())
    assert mixed > 2 * uniform
    print(f"Omit pending: {wrong[0]:.4f} possible on B={b}. Omit missing debits: {wrong[1]:.4f}.")
    print(f"Two opposite rows, uniform-label cap {uniform:.9f}, true worst {mixed:.9f}.")
    assert choose((0.3, 0.6), (0.3, 0.6), 0.0)[0] == 1
    assert choose((0.3, 0.6), (0.4, 0.5), 0.0)[0] == 0
    # Truth equal to a fixed reference makes the mixture strictly worse in expectation.
    weight, rows = choose((0.5,), (0.9,), b)
    kl = sum(rows[0][0]) / 2
    assert 0 < kl < b and weight > 0
    print(f"Reference-true one-row issue B={b}: weight {weight:.9f}, expected excess {kl:.9f}.")
    gain = -rows[0][0][1]
    weight_after_profit, _ = choose((0.5,), (0.9,), b + gain)
    assert weight_after_profit > weight and gain > 0
    print(
        f"After one favorable settlement, next weight {weight_after_profit:.9f} with "
        f"reinvestment and {weight:.9f} without; discarded profit {gain:.9f}."
    )
    per_panel = min(0.0, log(1.2) + log(0.8))
    per_row = min(0.0, log(1.2)) + min(0.0, log(0.8))
    assert per_row < per_panel < 0
    print(
        f"One success and one failure at m=.6, r=.5: net debit {-per_panel:.9f} "
        f"versus incorrect rowwise clipped debit {-per_row:.9f}."
    )


if __name__ == "__main__":
    for lag in (1, 2):
        for reinvestment in (True, False):
            run(lag, reinvestment)
    counterexamples()

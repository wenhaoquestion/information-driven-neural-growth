"""Finite null-calendar enumeration. Run with the project .venv Python (NumPy)."""

import argparse
from functools import lru_cache
import json
import math
from pathlib import Path
import random
import sys

import numpy as np

from check_paths import B, factors, paths


def null_trial(early):
    failure = np.zeros(B+1)
    if early:
        success = 0.
        for age, _, count, status in paths():
            mass = count / 2**age
            if status == "admit":
                success += mass
            else:
                failure[age] += mass
    else:
        success = sum(math.comb(B, k) for k in range(B+1) if factors(B, k)[1] >= 10) / 2**B
        failure[B] = 1-success
    assert abs(success + sum(failure) - 1) < 1e-13
    return failure, success


@lru_cache(None)
def success_slots(cycles, selected, longer):
    """Coefficients of (z+...+z^(cycles+1))^longer (z+...+z^cycles)^(selected-longer)."""
    dist = np.array([1.])
    for n in [cycles+1]*longer + [cycles]*(selected-longer):
        dist = np.convolve(dist, np.r_[0., np.ones(n)])
    return dist


def calendar(horizon, pair_count, early):
    if pair_count < 1 or horizon < 1:
        raise ValueError("enumerate positive horizons and nonempty dictionaries")
    failure, q = null_trial(early)
    duration = failure.copy()
    duration[B] += q
    tail = duration[:0:-1].cumsum()[::-1]  # P(duration >= age), ages 1,...,B
    first = int(np.flatnonzero(duration)[0])
    cap = min(4, pair_count)
    slots = horizon//first+1  # also include the state prepared for the next row
    max_r = (cap-1)*math.ceil(slots/pair_count)
    # A prior admitted or skipped slot takes B visits. All other prior slots
    # are failed trials with the unnormalized time mass "failure".
    ages = np.arange(1, B+1)
    cut = horizon - B*np.arange(max_r+1)[:, None] - ages
    time_law = np.zeros(horizon+1)
    time_law[0] = 1.
    # Metrics for reaching a live candidate after f failures and r full slots:
    # start, closure, paid rows, terminal review, early checks, admission,
    # subsequent visits to its newly served coefficient.
    table = np.zeros((slots, max_r+1, 8))
    for f in range(slots):
        cdf = time_law.cumsum()
        c = np.where(cut >= 0, cdf[cut.clip(0)], 0.)
        table[f, :, 0] = c[:, 0]
        table[f, :, 1] = c @ duration[1:]
        table[f, :, 2] = c @ tail
        table[f, :, 3] = c[:, -1] * duration[B]
        if early:
            table[f, :, 4] = c[:, 7:63] @ tail[7:63]
        table[f, :, 5] = c[:, -1] * q
        after = cut[:, -1] - 1
        table[f, :, 6] = q * np.where(after >= 0, cdf.cumsum()[after.clip(0)], 0.)
        # Live shadow after the horizon means the next visit will use it.
        next_age = cut+1
        table[f, :, 7] = np.where(next_age >= 0, time_law[next_age.clip(0)], 0.) @ tail
        time_law = np.convolve(time_law, failure)[:horizon+1]

    stats = np.zeros(8)
    reach = np.zeros(cap)
    for slot in range(slots):
        cycles, j = divmod(slot, pair_count)
        # Except for the proposed ID, j IDs have cycles+1 previous chances
        # and pair_count-j-1 have cycles. The proposed ID never succeeded.
        shorter = pair_count-j-1
        for k in range(cap):
            for longer in range(max(0, k-shorter), min(k, j)+1):
                multiplicity = math.comb(j, longer) * math.comb(shorter, k-longer)
                poly = success_slots(cycles, k, longer)
                for r in np.flatnonzero(poly):
                    weight = multiplicity * poly[r] * q**k
                    contribution = weight * table[slot-r, r]
                    stats += contribution
                    reach[k] += contribution[5]
    starts, closed, paid, reviews, checks, fills, served, active_next = stats
    assert abs(fills - sum(reach)) < 1e-10
    # A separate scalar renewal ignores identities until the first success.
    none = [1.]
    for t in range(1, horizon+1):
        limit = min(B, t)
        none.append(sum(duration[t+1:]) +
                    sum(failure[d]*none[t-d] for d in range(first, limit+1)))
    assert abs(reach[0] - (1-none[-1])) < 1e-10
    assert closed <= starts+1e-9 and paid <= horizon+1e-9
    return dict(chance_any=reach[0], chance_full=reach[-1], mean_fills=fills,
                mean_starts=starts, mean_closed=closed, mean_terminal_reviews=reviews,
                mean_abandons=closed-reviews, mean_stop_checks=checks,
                mean_shadow_rows=paid, mean_five_component_updates=5*paid,
                mean_served_pair_rows=served, chance_shadow_prepared=active_next)


def small_dictionary_check():
    # Direct recursion on the complete resident mask; independent of the
    # generating-polynomial compression. All three IDs fit and can exhaust.
    failure, q = null_trial(True)
    outcomes = [(i, p, False) for i, p in enumerate(failure) if p] + [(B, q, True)]

    @lru_cache(None)
    def solve(left, slot, mask):
        n = mask.bit_count()
        if left == 0 or mask == 7:
            return n, 0.
        next_slot = (slot+1) % 3
        if mask & (1 << slot):
            return solve(max(0, left-B), next_slot, mask)
        fills = paid = 0.
        for d, mass, admit in outcomes:
            next_mask = mask | (1 << slot) if admit and d <= left else mask
            final, later_paid = solve(max(0, left-d), next_slot, next_mask)
            fills += mass*final
            paid += mass*(min(d, left)+later_paid)
        return fills, paid

    direct = solve(384, 0, 0)
    grouped = calendar(384, 3, True)
    assert abs(direct[0]-grouped["mean_fills"]) < 1e-12
    assert abs(direct[1]-grouped["mean_shadow_rows"]) < 1e-10


def prototype(early, horizon=12288, seed=609143):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from stop_head import commission

    width = 12
    model = commission(width, [0], [], "early" if early else "fixed64")
    rng = random.Random(seed)
    shadow = served = checks = reviews = fills = 0
    for _ in range(horizon):
        bits = [rng.getrandbits(1) for _ in range(width)]
        signs = 2*np.array(bits)-1
        st = model.states[0]
        correction = st.main[0] + st.main[1:] @ signs
        if len(st.ids):
            correction += (signs[st.ids[:, 0]]*signs[st.ids[:, 1]]) @ st.pair_weights
        base = 1/(1+math.exp(correction))  # prescribed fair served probability
        window = model.window(0)
        served += len(st.ids)
        if window["kind"] == "probe":
            shadow += 1
            checks += int(early and 8 <= window["age"]+1 <= 63)
            reviews += int(window["age"]+1 == B)
        p, ticket = model.forecast(0, base, bits)
        assert abs(p-.5) < 1e-12
        model.update(0, base, bits, rng.getrandbits(1), ticket)
        fills = len(st.ids)
        bytes_now = 8*(width+2) + (8+2*np.dtype(np.intp).itemsize)*fills + 40*(st.evidence is not None)
        assert model._bytes == bytes_now
    work = model.accounting()
    assert work["served_pair_products"] == work["served_pair_coefficient_updates"] == served
    assert work["shadow_component_forecasts"] == work["shadow_evidence_updates"] == 5*shadow
    assert work["admissions"] == fills and work["stop_checks"] == checks and work["reviews"] == reviews
    return {k: work[k] for k in ("admissions", "closed_tests", "reviews", "stop_checks",
                                 "shadow_pair_products", "served_pair_products", "state_array_bytes")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true")
    args = parser.parse_args()
    small_dictionary_check()
    report = {}
    for horizon in (2048, 12288):
        report[horizon] = {name: calendar(horizon, 66, early)
                           for name, early in (("fixed64", False), ("early", True))}
    # R8 exact independent occupancy calculation for fixed64 with resident skips.
    assert abs(report[12288]["fixed64"]["chance_full"] - .005567438431729767) < 1e-12
    assert abs(report[2048]["fixed64"]["mean_fills"] - .11807872793417552) < 1e-12
    if args.prototype:
        report["production_fixture"] = {name: prototype(early) for name, early in
                                        (("fixed64", False), ("early", True))}
    print(json.dumps(report, indent=2, allow_nan=False))

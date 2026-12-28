"""Reproduce the sparse valuation tables for the three frozen R27 stress issues."""

import hashlib
import json
from decimal import Decimal as D, localcontext
from pathlib import Path
import sys

import numpy as np

ROUND = Path(__file__).resolve().parents[2]
PROTO = ROUND / "prototype"
SUPPORTS = (1, 2, 4, 8, 16, 32, 64)
DELTAS = (D("0.001"), D("0.01"))
TOL = D("1e-12")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_inputs():
    lock = PROTO / "model_lock.json"
    reference = ROUND / "checks" / "valuation_radius_fixture.json"
    assert sha(lock) == "4c534d90cdaf7be7e3ab3dcc804caafa50854290a6ce07019638438efcb9fd2c"
    assert sha(reference) == "b30db1f45080e70f16c2bc7d7152083de624fa0c961324bb632aeaa71606f7f4"
    pinned = json.loads(lock.read_bytes())["sha256"]
    fixture = PROTO / "allocator_fixture.json"
    original = ROUND.parent / "round_26" / "prototype" / "transform.py"
    for path in (original, fixture, PROTO / "allocator.py"):
        assert sha(path) == pinned[str(path.relative_to(ROUND.parents[2]))], path
    return json.loads(fixture.read_bytes())["stress"], json.loads(reference.read_bytes())["cases"]


def gain(rows, rates):
    return sum((1 - r) * quiet + r * busy for (quiet, busy), r in zip(rows, rates, strict=True))


def endpoint(g, row, delta):
    quiet, busy = row
    if busy > quiet:
        return max(0, g - delta)
    if busy < quiet:
        return min(1, g + delta)
    return g


def minimum(rows, g, support, delta):
    """On the rare panels, a support is characterized by hour 0 and a weak count."""
    r0, rw = (endpoint(g[i], rows[i], delta) for i in (0, 1))
    slope0, slopew = (busy - quiet for quiet, busy in rows[:2])
    shift0, shiftw = slope0 * (r0 - g[0]), slopew * (rw - g[1])
    shift, used, negative_first = min(
        (first * shift0 + count * shiftw, first + count, -first)
        for first in (0, 1)
        for count in range(min(63, support - first) + 1)
    )
    first = -negative_first
    count = used - first
    witness = [r0 if first else g[0]] + [rw] * count + [g[1]] * (63 - count)
    price = gain(rows, witness)
    assert abs(price - gain(rows, g) - shift) <= TOL
    assert all(0 <= r <= 1 and abs(r - c) <= delta + TOL for r, c in zip(witness, g))
    assert sum(r != c for r, c in zip(witness, g)) <= support
    return price, first, count


def radius(price):
    lo, hi = D(0), D(1)
    assert price(lo) > 0 and price(hi) < 0
    while hi - lo > D("1e-14"):
        mid = (lo + hi) / 2
        if price(mid) > 0:
            lo = mid
        else:
            hi = mid
    assert price(lo) > 0 >= price(hi) >= -TOL
    return hi


def sensitivity(rows, g, expected):
    assert len(set(zip(rows[1:], g[1:]))) == 1
    assert rows[0][1] < rows[0][0] and rows[1][1] > rows[1][0]

    # Independently minimize each coordinate when support is unrestricted.
    def unrestricted(delta):
        return sum(min((1 - r) * q + r * b for r in (max(0, c - delta), min(1, c + delta)))
                   for (q, b), c in zip(rows, g))

    full = radius(unrestricted)
    assert abs(full - D(expected["uniform_to_tie"])) <= TOL
    table = []
    for s in SUPPORTS:
        tie = radius(lambda delta: minimum(rows, g, s, delta)[0])
        low, high, boundary = (minimum(rows, g, s, d) for d in (*DELTAS, tie))
        assert gain(rows, g) + TOL >= low[0] >= high[0] - TOL
        assert minimum(rows, g, s, min(D(1), tie + D("1e-8")))[0] < -TOL
        if s == 64:
            assert abs(tie - full) <= TOL
            for d, result in zip(DELTAS, (low, high)):
                assert abs(unrestricted(d) - result[0]) <= TOL
        if table:
            assert all(x <= y + TOL for x, y in zip((low[0], high[0], tie), table[-1][:3]))
        table.append((low[0], high[0], tie, low[1:], high[1:], boundary[1:]))
    return table


def exploratory(rows, g):
    """Scan every support size on each rare panel after the frozen grid."""
    crossings = {}
    for delta in DELTAS:
        prices = [minimum(rows, g, s, delta)[0] for s in range(65)]
        assert all(b <= a + TOL for a, b in zip(prices, prices[1:]))

        # Independently price both endpoints per hour, without assuming symmetry.
        # Each prefix of the sorted reductions gives the optimum at that support.
        reductions = []
        for (quiet, busy), c in zip(rows, g, strict=True):
            nominal = (1 - c) * quiet + c * busy
            worst = min((1 - r) * quiet + r * busy
                        for r in (max(0, c - delta), min(1, c + delta)))
            reductions.append(nominal - worst)
        ranked = gain(rows, g)
        assert abs(ranked - prices[0]) <= TOL
        for s, reduction in enumerate(sorted(reductions, reverse=True), 1):
            ranked -= reduction
            assert abs(ranked - prices[s]) <= TOL, (delta, s, ranked, prices[s])

        first = next(i for i, price in enumerate(prices) if price < -TOL)
        assert 0 < first < 64 and prices[first - 1] > TOL
        crossings[delta] = first, prices[first - 1:first + 2]
    return crossings


def main():
    panels, reference = check_inputs()
    sys.path.insert(0, str(PROTO))
    from allocator import allocate, menu

    assert [p["id"] for p in panels] == ["near_uniform", "rare_aligned", "rare_reversed"]
    tables = {}
    crossings = {}
    for panel in panels:
        name = panel["id"]
        ref = reference[name]
        q, g = (np.array(panel[k]) for k in ("q", "g"))
        assert len(q) == len(g) == 64
        m, a = menu(q, g), allocate(q, g)
        for policy in (m, a):
            assert policy.k == 6 and D(policy.top_k_cost) <= 6 * D("1.05").ln() + TOL
        joint = np.array([m.a_probabilities, a.a_probabilities], dtype=">f8")
        digest = hashlib.sha256(joint.tobytes()).hexdigest()
        assert digest == ref["menu_allocator_digest"]
        # For each possible label, log(p_allocator / p_menu) is the paired gain.
        rows = [(((1 - D(y)) / (1 - D(x))).ln(), (D(y) / D(x)).ln())
                for x, y in zip(*joint)]
        center = list(map(D, g))
        proxy, truth = gain(rows, center), gain(rows, map(D, panel["truth"]))
        assert abs(proxy - D(ref["proxy_gain"])) <= TOL
        assert abs(truth - D(ref["registered_truth_gain"])) <= TOL
        print(name, digest, m.menu_choice, a.path)
        print(f"  risk menu={m.top_k_cost:.15f} allocator={a.top_k_cost:.15f}")
        print("  subset root steps (menu, allocator)", m.work["common_subset_floating_root_steps"],
              a.work.get("common_subset_floating_root_steps", 0))
        print("  allocator threshold and dual steps", a.work.get("threshold_steps", 0),
              a.work.get("dual_steps", 0))
        print(f"  center={proxy:+.15f} generating={truth:+.15f}")
        assert np.array_equal(*joint) == (name == "near_uniform")
        if np.array_equal(*joint):
            assert proxy == truth == ref["uniform_to_tie"] == 0
            print("  identical at all rates, no strict reversal")
        else:
            tables[name] = sensitivity(rows, center, ref)
            crossings[name] = exploratory(rows, center)

    assert tables["rare_aligned"] == tables["rare_reversed"]
    assert crossings["rare_aligned"] == crossings["rare_reversed"]
    print("Both rare panels. Support witnesses are (hour 0 included, weak count).")
    print("s  gain(.001)       gain(.01)        tie radius       .001       .01        tie")
    for s, (small, large, tie, w1, w2, wt) in zip(SUPPORTS, tables["rare_aligned"], strict=True):
        print(f"{s:2} {small:+.12f}  {large:+.12f}  {tie:.12f}   {w1}    {w2}    {wt}")

    print("Exploratory scan over s=0..64. Strict loss means gain below -1e-12 nats.")
    print("Near uniform has no strict loss at either delta. Both rare panels agree.")
    for delta, (first, neighbors) in crossings["rare_aligned"].items():
        print(f"  exploratory delta={delta} first strict loss at s={first}")
        for s, price in enumerate(neighbors, first - 1):
            print(f"    s={s} gain={price:+.12f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for verification.")
    with localcontext() as context:
        context.prec = 40
        main()

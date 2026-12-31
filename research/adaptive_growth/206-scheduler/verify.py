"""Round 015. Verify released comparisons and test three service orders."""

import csv
import json
import subprocess
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path


PINS = {
    201: ("6f8914e343baf67ffd4eeed3a023cfecde9656ea", "199-formal"),
    202: ("ae680b15a13c16bdfcd70fde9145c52276f59e06", "197-mechanism"),
    203: ("cba062c1f7689a48fd81ef7e82b516258f7cff88", "198-theory"),
    204: ("40d0ee679572d4cf75eda709d52b30c3e820dbeb", "200-discovery"),
    205: ("d5f04b5485770df3fec0bcfa859e8fd322cb11cd", "196-synthetic"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines(pr, name):
    return blob(pr, name).decode().splitlines()



ORDERS = tuple(permutations(range(3)))


def serve(tape, orders):
    """Return the dates of all grants, grouped by original pair label."""
    grants = [[], [], []]
    stock = 3
    for t, (apps, order) in enumerate(zip(tape, orders, strict=True)):
        for i in order:
            if stock and apps & (1 << i):
                grants[i].append(t)
                stock -= 1
    return tuple(map(tuple, grants))


def service_check():
    # For one independent order vs fresh draws compare the full labeled law.
    # For fixed order, uniformly reassign tape identities to the three ranks.
    # The tuples below keep the ORIGINAL identities, even after reassignment.
    sequences = tuple(product(ORDERS, repeat=3))
    cyclic = [p for p in ORDERS if p[1] == (p[0]+1) % 3]
    cases = 0
    for tape in product(range(8), repeat=3):
        fresh = Counter(serve(tape, orders) for orders in sequences)
        fixed = Counter(serve(tape, (p,)*3) for p in ORDERS)
        assert fresh == Counter({k: 36*n for k, n in fixed.items()})
        by_rank = Counter()
        for labels in ORDERS:
            assigned = tuple(sum(((mask >> label) & 1) << rank
                                 for rank, label in enumerate(labels)) for mask in tape)
            reply = serve(assigned, (ORDERS[0],)*3)
            by_rank[tuple(reply[labels.index(i)] for i in range(3))] += 1
        assert by_rank == fixed
        cases += len(sequences)
    assert cases == 110592

    # Two grants, then one slot among all three or among a specified two.
    def winner(mask, p):
        reply = serve((3, mask), (ORDERS[0], p))
        i, = (i for i, times in enumerate(reply) if 1 in times)
        return i

    assert winner(7, ORDERS[0]) == 0
    assert Counter(winner(7, p) for p in ORDERS) == {0: 2, 1: 2, 2: 2}
    assert sum(winner(3, p) == 0 for p in cyclic) == 2
    for k, i, j in ORDERS:
        first = {p for p in ORDERS if winner(7, p) == i}
        earlier = {p for p in ORDERS if winner(7 ^ (1 << k), p) == i}
        assert first < earlier and earlier - first == {(k, i, j)}
        assert Q(len(earlier) - len(first), 6) == Q(1, 6)
    print("Service histories", cases, "six forced order masses of 1/6")


def inherited(name):
    root, file = name.split("/")
    head, _ = PINS[205]
    data = subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{root}/{file}"],
        cwd=Path(__file__).resolve().parent,
    )
    assert sha256(data).hexdigest() == dict(
        row.split()[::-1] for row in lines(205, "inputs.sha256")
    )[name]
    return data.decode().splitlines()


def interval(row):
    lo, hi = map(Q, row.split("[")[1].rstrip("]").split(", "))
    assert lo <= hi <= lo + Q(1, 10**7)
    return lo, hi


def margin(name, higher, lower):
    a, b = higher[0]-lower[1], higher[1]-lower[0]
    assert 0 < a <= b
    scale = 10**18

    def decimal(n):
        assert n.denominator == 1
        return f"{int(n)//scale}.{int(n)%scale:018d}"

    print(name, decimal(a*scale), decimal(b*scale))
    return a, b


def bank():
    seal = table(205, "policy.json")
    assert seal["opening"] == ["NXM", "RBZ"]
    assert len(seal["final"]) == 3 and len(set(seal["final"])) == 1
    assert seal["seed"] != seal["final"][0]
    for name, digest in seal["files"].items():
        assert sha256(blob(205, name)).hexdigest() == digest
    public_rows = inherited("172-synthetic/results.txt")
    i, = (i for i, s in enumerate(public_rows) if s.startswith("bank 3 "))
    public, = [interval(s) for s in public_rows[i:] if s.startswith("optimal bill")]
    private, = [interval(s) for s in inherited("184-synthetic/bounds.txt")
                if s.startswith("private optimum")]
    rows = lines(205, "results.txt")
    seed, team = [interval(s) for s in rows if s.startswith("feasible bill")]
    for target in ("binding", "separate", "sequential"):
        savings = [interval(s) for s in rows if s.startswith("saving vs " + target)]
        assert len(savings) == 2 and min(x[0] for x in savings) > 0
    margin("private blocks minus seed", private, seed)
    margin("seed minus public blocks", seed, public)
    premium = margin("private minus public blocks", private, public)
    toll = margin("public blocks minus team", public, team)
    saving = margin("private blocks minus team", private, team)
    assert saving[0] > premium[1] and toll[0] > Q("0.00000792675643")
    assert toll[1] < Q("0.00000792675644")
    gain = margin("seed minus team", seed, team)
    audit = lines(205, "verification.txt")
    common = sum(map(Q, audit[1].split()))
    first, second = [list(map(Q, audit[i+1].split()))
                     for i, s in enumerate(audit) if s.startswith("loss, spot")]
    unit = Q(1, 10**12)
    for row, cost in zip((first, second), (seed, team), strict=True):
        loss, spot, _, total, _ = row
        assert abs(loss + spot + common - total) < 4*unit
        assert abs(total - cost[0]) < unit
    saved, lost = first[1]-second[1], second[0]-first[0]
    assert saved > lost > 0 and abs(saved - lost - gain[0]) < 2*unit
    print("Spot saving, added error (trillionths, rounded)", saved/unit, lost/unit)


def noisy_components():
    rows = lines(201, "results.txt")
    for width, line in enumerate(rows[:8], start=1):
        assert Q(line.split()[-1]) == (1-Q(3, 4)**width)/2

    # Rebuild the two-bit MAP success from all output words at exact spend.
    def recover(a, b, c):
        success = 0
        for output in product(range(2), repeat=a+b+c):
            likelihoods = []
            for x, y in product(range(2), repeat=2):
                word = (x,)*a + (y,)*b + (x ^ y,)*c
                numer = 1
                for i, (z, w) in enumerate(zip(word, output, strict=True)):
                    p = 28 if i < a+b else 25
                    numer *= p if z == w else 32-p
                likelihoods.append(numer)
            success += max(likelihoods)
        return Q(success, 4*32**(a+b+c))

    for spend in (3, 5, 7):
        best = [max(recover(i, spend-k-i, k) for k in range(spend+1)
                    if bool(k) == parity for i in range(spend-k+1))
                for parity in (False, True)]
        assert (best[0] < best[1]) == (spend == 5)
        if spend != 5:
            assert best[0] == best[1]
        else:
            assert best == [Q(1715, 2048), Q(56791, 65536)]
        reports = [s for s in rows if s.startswith(f"  pair fee {spend} ")]
        assert len(reports) == 2
        for s in reports:
            assert best == [Q(s.split()[4]), Q(s.split(" xor ")[1].split()[0])]
    menus = [dict(part.split("=") for part in row.split()[1:])
             for row in rows if row.startswith("  bills ")]
    assert len(menus) == 8
    for menu in menus:
        assert len({Q(menu["v"+k]) for k in ("C1", "C2", "C4", "A1", "A4")}) == 1
    assert Q(menus[4]["dA4"]) == Q(menus[4]["dA1"]) < Q(menus[4]["dC1"])
    print("Eight flips and eight cap rows, pair advantage only at 5 of 3/5/7")


def decoding():
    data = table(202, "bills.json")
    robust = data["robust"]
    pair, score, sign = (robust["bills"][k] for k in ("Pair", "Score", "Sign"))
    unit = Q(1, 10**6)
    nested = robust["nested_Score_minus_Pair_lower"]
    assert 0 < score[0]-pair[1] < Q("11.40")*unit < nested <= score[1]-pair[0]
    assert score[1]-pair[0] < Q("20.11")*unit
    assert sign[0]-score[1] > Q("1.62")*unit and sign[1]-score[0] < Q("12.19")*unit
    zero, one = (data["optimized_at_"+k] for k in ("zero", "one"))
    assert sign[1] < zero["Pair"][0] and zero["Pair"] == zero["Score"]
    assert one["Pair"][1] < one["Sign"][0] < one["Sign"][1] < one["Score"][0]
    print("Robust Pair < Score < Sign, full copy Pair < Sign < Score")


def audit_prices():
    prices = {mode: (Q(lo), Q(hi)) for mode, key, lo, hi in
              csv.reader(lines(203, "certificate.csv")) if key == "price"}
    assert len(prices) == 4
    for prefix in ("", "fixed_"):
        lo, hi = prices[prefix+"all"]
        a, b = prices[prefix+"select"]
        assert 0 < lo <= hi < Q(1, 100) < a <= b
        assert max(hi-lo, b-a) <= Q(1, 10**15)
    assert prices["select"][0] > 8*prices["all"][1]
    print("Audit fee 0.01 separates both pairs of cutoffs for positive allowance")


def hardware():
    data = table(204, "decision.json")
    masks = data["placements_before_price"]
    assert sorted(r["d"] for r in masks) == list(range(64))
    price, switch = Q(1, 40), Q(5199, 784)
    common = Q(3, 16)+(7*Q(495, 784)+9*Q(63, 16))/32
    for r in masks:
        assert r["k"] == r["d"].bit_count()
        for option in ("fixed", "edit"):
            for i, (t, h) in enumerate((("t", "h"), ("T", "H"))):
                cost = Q(r[h]) if option == "fixed" else min(switch, Q(r[h]))
                assert common + (9*Q(r[t])+7*cost)/32 == Q(r[option][i])
    by_count = data["priced"]
    for k, row in enumerate(by_count):
        assert row["k"] == k
        for name in ("fixed", "edit"):
            for i in (0, 1):
                best = min(Q(e[name][i]) for e in masks if e["k"] == k)
                assert best+k*price == Q(row[name][i])
    witness = Q(by_count[0]["fixed"][1])
    floor = min(Q(r[name][0]) for r in by_count[4:] for name in ("fixed", "edit"))
    assert floor-witness > Q("0.00607")
    lower = max(min((switch-Q(e["H"]))*7/(32*k) for e in masks if e["k"] == k)
                for k in range(1, 7))
    upper = max((Q(by_count[0]["edit"][1])-Q(e["fixed"][0]))/e["k"]
                for e in masks if e["k"])
    assert [lower, upper] == list(map(Q, data["threshold"]))
    assert lower < price < upper
    print("64 hardware masks, counts 4 to 6 excluded, threshold bracket", lower, upper)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    service_check()
    bank()
    noisy_components()
    decoding()
    audit_prices()
    hardware()

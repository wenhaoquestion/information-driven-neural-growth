"""Check the optimum by taking minima along state-array axes. No fit import."""
from fractions import Fraction as F
from functools import cache
from itertools import product

from score import PRICES, commit, evaluate, load

# Costs in 25*8192 units make all conditional one-round risks integral.
# Pack the secondary keys (splits, writes) below the primary cost. No carry
# even after summing four prefixes and 32^2 continuations, two writes each.
R = 16384
C = 25 * 8192
WRITE = (C // 256) * R**2 + 1
U = list(product((1, -1), range(5), range(5)))
START = U.index((1, 2, 2))
I = range(len(U))
PAIRS = list(product((1, -1), repeat=2))


@cache
def task_risk(units, j, votes):
    # 2000*8 times predictive probability of the positive feature.
    if len(votes) == 1:
        p = 12500 if votes[0] == 1 else 3500
    elif votes[0] != votes[1]:
        p = 8000
    else:
        p = 13760 if votes[0] == 1 else 2240
    # Each sign and task can independently select a subset of contributing units.
    risk = 2000 * 16
    for sign, multiplier in ((1, p), (-1, 16000-p)):
        sums = {0}
        for unit in units:
            if unit[0] == sign:
                sums |= {x + unit[j+1] for x in sums}
        risk += min(2000*x*x - multiplier*x for x in sums)
    return risk


@cache
def losses(history, width):
    return {idx: sum(task_risk(tuple(U[i] for i in idx), j, tuple(h[j] for h in history))
                     for j in (0, 1)) * R**2
            for idx in product(I, repeat=width)}


def last(history):
    # Tables indexed by the state *before* the final write. Including self
    # in the paid minima is harmless because skipping it costs strictly less.
    one = losses(history, 1)
    write_one = WRITE + min(one.values())
    single = [min(one[i,], write_one) for i in I]
    two = losses(history, 2)
    row = [WRITE + min(two[i, j] for j in I) for i in I]
    col = [WRITE + min(two[i, j] for i in I) for j in I]
    any_slot = {(i, j): min(two[i, j], row[i], col[j]) for i, j in two}
    only_second = {(i, j): min(two[i, j], row[i]) for i, j in two}
    return single, any_slot, only_second


def clone(i):
    return U.index((U[i][0], 0, 0))


def verify_optima(name, bills, tables):
    s, f = PRICES[name]
    storage = s * 25 * R**2
    create = f * 25 * R**2 + R
    late = storage + create
    early = 2 * storage + create
    fixed = {"One": 0, "1": 0, "2": 0, "Split": 0}
    resident = {m: [0] * len(U) for m in ("Resident", "Ordered")}
    for first in PAIRS:
        # The second pilot agrees with the first with probability 25/32.
        weights = {b: (25 if first[0] == b[0] else 7) * (25 if first[1] == b[1] else 7)
                   for b in PAIRS}
        assert sum(weights.values()) == 1024
        both, forward = {}, {}
        for state, v in losses((first,), 2).items():
            both[state] = 1024*v + sum(w*tables[first, b][1][state] for b, w in weights.items())
            forward[state] = 1024*v + sum(w*tables[first, b][2][state] for b, w in weights.items())

        change = 1024 * WRITE
        second = min(both[START, j] for j in I) + change
        ordered = min(forward[START, j] for j in I) + change
        for j in I:
            unchanged_or_first = min(both[START, j], min(both[i, j] for i in I) + change)
            resident["Resident"][j] += min(unchanged_or_first, second)
            resident["Ordered"][j] += min(unchanged_or_first, ordered)
        first_split = min(both[START, clone(START)], second,
                          min(both[i, clone(START)] for i in I) + change) + 1024*early

        # With one slot after the first write, price each possible continuation.
        never, delay, wait = [], [], []
        for i in I:
            now = 1024 * losses((first,), 1)[i,] + (change if i != START else 0)
            a, b, c = now, now, now
            for pair, w in weights.items():
                one, two, _ = tables[first, pair]
                no, yes = one[i], two[i, clone(i)] + late
                a += w * no
                b += w * yes
                c += w * min(no, yes)
            never.append(a)
            delay.append(b)
            wait.append(c)
        fixed["One"] += min(never)
        fixed["1"] += first_split
        fixed["2"] += min(delay)
        fixed["Split"] += min(first_split, min(wait))

    for m, v in {**fixed, **{m: min(a) for m, a in resident.items()}}.items():
        main, keys = divmod(v, R**2)
        splits, writes = divmod(keys, R)
        slots = 6 if m in resident else 3
        total = F(main, 4096*C) + F(12 + slots*s, 8192)
        b = bills[m]
        assert (total, F(splits, 4096), F(writes, 4096)) == (b.total, b.early + b.late, b.writes)
    print(name, "six optima including split and write counts verified")
    print("Commit minus Split", bills[commit(bills)].total - bills["Split"].total)
    assert bills["Ordered"] == bills["Resident"]


def region(bills):
    a = bills["Split"]
    for m in ("One", "Resident"):
        b = bills[m]
        base = b.loss + b.changes - a.loss - a.changes
        slope = b.periods - a.periods
        fee = -a.early - a.late
        boundary = -(base + fee/64) / slope
        print(m, "minus frozen Split, coefficients of 1,s,f", base, slope, fee)
        print("storage tie at fee 1/64", boundary)
        gap = base + slope/32 + fee/64
        assert gap == b.total - a.total
        assert gap > a.search
        print("primary gap with free fixed search", gap - a.search)
        for s, f in product((F(1, 64), F(1, 16)), (0, F(1, 64))):
            assert base + slope*s + fee*f > a.search
    print("strict even with free fixed search at all four box corners")


if __name__ == "__main__":
    panel = load()
    tables = {h: last(h) for h in product(PAIRS, repeat=2)}
    for name in PRICES:
        overall = evaluate(panel, name)["overall"]
        verify_optima(name, overall, tables)
        if name == "main":
            region(overall)

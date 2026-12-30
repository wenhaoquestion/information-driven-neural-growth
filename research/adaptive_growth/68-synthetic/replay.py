"""Reprice the sealed schedules by forward propagation of observed triples."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

from plan import D, LIVE, T, U, verify

SCALE = 1 << 256
UNIT = 32**T
EPS = F(1, 10**60)
CODE = ("X-", "Xmatch", "Xmiss", "Xall", "Z-", "Zmatch", "Zmiss", "Zall", "Both")


@cache
def experiments(code):
    """Commit a live prediction mask, see Y, then (possibly) see the other sign."""
    raw = []
    dist = defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        live_x = x if code < 4 or code == 8 else 0
        live_z = z if code >= 4 else 0
        idx = 1 if live_x+live_z == y else 2
        audit = bool(code & idx)
        seen = (x, z, y) if audit else (live_x, live_z, y)
        l, r = (7 if x == y else 1), (7 if z == y else 1)
        dist[seen][0] += l
        dist[seen][1] += r
        raw.append((live_x, live_z, y, audit, l, r))
    # Recover odds increments from the probability of each actual disclosure.
    moves = defaultdict(lambda: [0, 0])
    for l, r in dist.values():
        ((i, j),) = [(i, j) for i, j in product(range(-1, 2), repeat=2)
                     if F(7)**i * F(4)**j == F(l, r)]
        moves[i, j][0] += l
        moves[i, j][1] += r
    return raw, [(i, j, l, r) for (i, j), (l, r) in moves.items()]


@cache
def stage(i, j, code):
    a = 7**max(i, 0)*4**max(j, 0)
    b = 7**max(-i, 0)*4**max(-j, 0)
    den = 4*(a+b)
    raw, moves = experiments(code)
    ei = es = ni = ns = 0
    for x, z, y, audit, l, r in raw:
        err = (den*y - 3*(a*x+b*z))**2
        ei += err*l
        es += err*r
        ni += l*(audit or code == 8)
        ns += r*(audit or code == 8)
    return a, b, ei, es, den**2, ni, ns, moves


def replay(data, table, kind):
    indices = data[3]
    mass = {(0, 0): [UNIT, UNIT]}
    errors = [0, 0]
    counts = [[0, 0] for _ in range(4)]
    visits = 0
    for t in range(T):
        after = defaultdict(lambda: [0, 0])
        visits += len(mass)
        for (i, j), (left, right) in mass.items():
            rev = left < right
            pos = indices[-i, -j] if rev else indices[i, j]
            code = table[t][pos]
            if rev and code != 8:
                code ^= 4
            mask = code & 3
            assert (code == 8 and kind == "Live") or (0 <= code < 8 and
                    (mask == 0 or (kind == "Commit" and mask == 3) or kind == "Select"))
            assert t < T-1 or not mask
            a, b, ei, es, den, ni, ns, moves = stage(i, j, code)
            assert left*b == right*a
            assert left % 32 == right % 32 == 0
            left //= 32
            right //= 32
            for w, mass_w, err, reads in ((0, left, ei, ni), (1, right, es, ns)):
                errors[w] += (mass_w*err*SCALE)//(den*UNIT)
                counts[mask][w] += mass_w*reads
            for di, dj, l, r in moves:
                dst = after[i+di, j+dj]
                dst[0] += left*l
                dst[1] += right*r
        mass = after
        assert sum(x for x, _ in mass.values()) == sum(z for _, z in mass.values()) == UNIT
    assert F(visits, SCALE) < EPS
    loss = [F(e, SCALE) for e in errors]
    reads = [F(sum(pair[w] for pair in counts), UNIT) for w in (0, 1)]
    by_rule = [F(sum(pair), 2*UNIT) for pair in counts]
    return loss, reads, by_rule, visits


def fmt(v, digits=12):
    spec = f"z.{digits}f"
    result = format(v, spec)
    assert format(v-10*EPS, spec) == result == format(v+10*EPS, spec)
    return result


def main():
    data, values, policies, cuts = verify()
    bills, usage = {}, {}
    print("Each arm makes 64 first reads. Extra reads are live for Live and delayed otherwise.")
    print("Price | policy | first | error | extra reads | charge | operating | access | installed"
          " | installed I | installed S | states reached")
    for key, table in policies.items():
        kind, ticks = key
        c, access = F(ticks, D), F(kind != "One", 2)
        loss, reads, split, n = replay(data, table, kind)
        error, extra = sum(loss)/2, sum(reads)/2
        charge = c*extra
        op = error+charge
        bills[key], usage[key] = op+access, extra
        conditional = [e+c*q+access for e, q in zip(loss, reads)]
        assert sum(conditional)/2 == bills[key]
        assert abs(bills[key]-F(values[key], U)) < EPS
        assert sum(split) == extra
        print(fmt(c, 8), kind, CODE[table[0][0]], *map(fmt, (error, extra, charge, op, access,
                                                          bills[key], *conditional)), n, sep=" | ")
        if kind == "Select":
            print("  expected audits from match-only, miss-only, both-event rules", *map(fmt, split[1:]))
    one, live = bills["One", 0], bills["Live", LIVE]
    assert abs(one-F("30.545112331734")) < F(1, 10**12)
    assert abs(live-F("30.479394253354")) < F(1, 10**12)
    assert policies["Select", 0] == policies["Commit", 0]
    assert usage["Commit", 0] == 63
    print("\nSelection saving = Commit minus Select")
    for ticks in sorted({c for kind, c in policies if kind == "Commit"}):
        gain = bills["Commit", ticks]-bills["Select", ticks]
        assert gain > EPS or policies["Commit", ticks] == policies["Select", ticks]
        print(fmt(F(ticks, D), 8), fmt(gain))
    print("\nBreak-even audit access at 5/32 against One and Live")
    for kind in ("Commit", "Select"):
        op = bills[kind, LIVE]-F(1, 2)
        print(kind, fmt(one-op), fmt(live-op))
    print("\npolicy/rival | low | savings at low | high | savings at high | interpolated tie")
    for name, (lo, hi) in sorted(cuts.items()):
        kind, rival = name.split("/")
        target = one if rival == "One" else live
        x, y = (kind, lo), (kind, hi)
        low, high = target-bills[x], target-bills[y]
        assert low > EPS and high < -EPS
        # Same optimal policy at both ends implies optimality throughout.
        assert policies[x] == policies[y] and usage[x] == usage[y]
        assert low-high == F(hi-lo, D)*usage[x] and usage[x] > 1
        root = F(lo, D) + low/usage[x]
        print(name, fmt(F(lo, D), 8), fmt(low), fmt(F(hi, D), 8),
              fmt(high), fmt(root, 15), sep=" | ")


if __name__ == "__main__":
    main()

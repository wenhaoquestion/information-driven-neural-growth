"""Integer lower certificate for arbitrary openings. All prices in billionths."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import importlib.util
import json


def released():
    pins = Path('PROTOCOL.md').read_text().split('~~~text\n')[1].split('~~~')[0]
    for line in pins.splitlines():
        digest, name = line.split()
        assert sha256((Path('prior')/name).read_bytes()).hexdigest() == digest
    path = Path('prior/112-discovery/certify.py')
    spec = importlib.util.spec_from_file_location('paired', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


old = released()
S, BIT, SIGNS, ROW = old.S, old.BIT, old.SIGNS, old.PAIRS
P = old.parts(4)
N = len(P)
ALL = tuple(product(range(N), repeat=2))
A, B, C, D = 33_000_000, 48_300_000, 300_000_000, 3_600_000
M, FULL, PART = 11_000_000, 25_000_000, 16_000_000
T = {(0, 0, 1, 2): 2_908_000, (0, 1, 0, 1): 2_133_000,
     (0, 1, 0, 2): 439_000, (0, 1, 2, 1): 1_066_000}
# Read only the terminal rows, all identical.
last = {old.Price(*map(int, s.split()[3:])) for s in
        Path('prior/112-discovery/prices.txt').read_text().splitlines()
        if s.startswith('63 3 ')}
R, = last
assert S == 10**9 and N == 15 and 0 <= C <= S and 0 <= R.c <= S
assert not any(R[5:]) and min(R) >= 0


@cache
def odd_cost(h, v, x, mixed, next_b):
    """Given h, grant X unless the first word merges X at fixed older sign."""
    n, lines = old.oddrows(1, v, x, mixed, None)
    return min((bill+next_b*dz)//n for (a, dz), bill in lines.items() if a == h)


def comparable(h, z):
    # Reflect both h inputs so the preceding fresh sign is positive.
    return h if z == 1 else old.key(tuple(reversed(h)))


def second_odd(h, z, v, x):
    key = comparable(h, z)
    return min(odd_cost(key, z*v, z*x, k, R.B)-M*k for k in (0, 1))-B*old.blind(key)


def conditional_g(h):
    # First-word cells on Z,V for P=- and P=+. Enumerate g on the union.
    a, b = h
    first = a+tuple(k+1+max(a) for k in b)
    for names in old.parts(1+max(first)):
        yield tuple(names[k] for k in first)


def trigger(a, b, g, v):
    # Rows 0,1 are changes, 2,3 repeats of Z. Index v fixes the older V.
    if a[v] == a[v+2] or b[v] == b[v+2] or g[v+2] != g[v+6]:
        return 0
    return FULL if g[v] == g[v+4] else PART


@cache
def coupled_options():
    """Fresh X changed. Its first word hid P. Keep g common across P."""
    w = old.weights(1, 0)*2
    values = tuple(4*z+81*v for z, v in ROW)*2
    out = []
    for a, b in product(P, repeat=2):
        base = sum(T.get(h, 0) for h in (a, b))
        h_fee = sum(BIT*old.extra(h, w[:4]) for h in (a, b))//sum(w)
        repeat = sum(odd_cost(h, 0, 1, False, B) for h in (a, b))
        choices = []
        for g in conditional_g((a, b)):
            charge = sum(trigger(a, b, g, v) for v in range(2))//2
            val = (BIT*old.extra(g, w)+old.down(old.risk(g, w, values), S)
                   + B*old.lost(g, w))//sum(w)
            choices.append((val+h_fee, charge))
        out.append((base, repeat, choices))
    return out


@cache
def first_odd(f, coupled):
    if coupled and not old.lost(f, (1,)*4) and f[0] == f[1]:
        return min((8*base+7*repeat+2*min(val+charge for val, charge in choices))//16
                   for base, repeat, choices in coupled_options())
    # Grant P throughout. The h table may vary with P.
    return sum(min(odd_cost(h, 0, 1, f[i] == f[i+2], B)+T.get(h, 0)
                   for h in P) for i in range(2))//2


def groups(h, which):
    """Disclose singletons after pairing fresh, older or diagonal collisions."""
    for step in (2, 1, 3):
        pairs = [(i, i ^ step) for i in which
                 if i < (i ^ step) and i ^ step in which and h[i] == h[i ^ step]]
        if pairs:
            used = {i for pair in pairs for i in pair}
            return pairs+[(i,) for i in which if i not in used]
    return [(i,) for i in which]


@cache
def compatible(req):
    return [j for j, f in enumerate(P) if all(old.allows(f, column) for column in req)]


@cache
def restrictions(g):
    # Which f_- and f_+ can support this J on every applicable Y?
    out = []
    for j in old.parts(4*len(g)):
        labels = [compatible(tuple(j[4*n:4*n+4] for n, i in enumerate(g) if i % 2 == d))
                  for d in (0, 1)]
        out.append((j, [N*a+b for a, b in product(*labels)]))
    return out


@cache
def second_send(t, u, y, w, g, reserve):
    """Minimum even cost excluding f, at each fixed pair of f tables."""
    p = old.weights(1, u)
    b = old.weights(y, w)
    wt = tuple(b[i]*q for i in g for q in p)
    target = tuple(4*(x+ROW[i][0])+81*(a+ROW[i][1]) for i in g for x, a in ROW)
    future = tuple(81*(x+ROW[i][0]) for i in g for x, _ in ROW)
    fresh = len(g) == 2 and (g[0] ^ g[1]) == 2
    a, c, d = (7*A//8, C, D) if t == 1 else (R.A, R.c, R.D)
    best = [10*S]*(N*N)
    for j, idx in restrictions(g):
        cost = BIT*old.extra(j, wt)+old.down(old.risk(j, wt, target), S-C if reserve else S)
        if fresh:
            residual = sum(old.risk(j[k::2], wt[k::2], future[k::2]) for k in (0, 1))
            cost += old.down(residual, c)-d*sum(wt)
        else:
            cost += a*old.lost(j, wt)
        value = cost//sum(wt)
        for k in idx:
            if value < best[k]:
                best[k] = value
    assert max(best) < 10*S
    return tuple(best)


@cache
def first_send(t, u, incoming, coupled):
    p = old.weights(1, u)
    return tuple((BIT*old.extra(f, p)+M*old.lost(f, p))//sum(p)-incoming*old.blind(f)
                 if t == 2 else BIT*old.extra(f, p)//sum(p)+first_odd(f, coupled) for f in P)


@cache
def block(t, u, y, w, mode, coupled=True):
    # 'repeat' uses the common W only. Positive/negative w specifies that row.
    # 'mixed' uses a fair W law. No incoming A or c in either special account.
    assert mode in ('ordinary', 'reserved', 'both', 'repeat', 'mixed')
    b = old.weights(y, w)
    which = tuple(i for i in range(4) if mode != 'repeat' or ROW[i][1] == w)
    total = sum(b[i] for i in which)
    mass = [sum(b[i] for i in which if i % 2 == k) for k in (0, 1)]
    f = first_send(t, u, A if mode == 'ordinary' else 0, coupled)
    fixed = [mass[0]*f[a]+mass[1]*f[b1] for a, b1 in ALL]
    reserve = mode == 'reserved'
    out = []
    for h in P:
        costs = fixed.copy()
        for group in groups(h, which):
            coeff = sum(b[i] for i in group)
            part = second_send(t, u, y, w, group, reserve)
            costs = [n+coeff*v for n, v in zip(costs, part)]
        out.append(min(costs)//total+reserve*D)
    return out


def opening(coupled):
    return [min(cost-T.get(comparable(h, y), 0) for h, cost in
                zip(P, block(1, 0, y, 0, 'ordinary', coupled))) for y in SIGNS]


def middle():
    data = []
    for y, w, x in product(SIGNS, repeat=3):
        odds = [second_odd(h, y, w, x) for h in P]
        plain, partial = [], []
        for u in SIGNS:
            raw = block(2, u, y, w, 'ordinary')
            reserved = block(2, u, y, w, 'reserved')
            plain.append(min(o+min(a, b) for o, a, b in zip(odds, raw, reserved)))
            mix = block(2, u, y, 0, 'mixed')
            repeat = block(2, 0, y, w, 'repeat')
            partial.append(min(o+(a+3*b)//4 for o, a, b in zip(odds, mix, repeat)))
        both = min(o+a for o, a in zip(odds, block(2, 0, y, w, 'both')))
        # E is constant across P, so either price can replace the ordinary mean.
        assert 2*(both-FULL) >= sum(plain)
        assert sum(partial)-2*PART >= sum(plain)
        data.append(dict(context=[y, w, x], ordinary=plain, both=both, partial=partial))
    return data


def mean(row):
    return Q(sum(row), len(row)*S)


def main():
    even = [min(old.even(3, u, R, old.ZERO, True, True, k) for k in (0, 1)) for u in SIGNS]
    odd = [old.odd(3, v, x, True, R, old.ZERO, R, True) for v, x in ROW]
    second = middle()
    end = mean([n for item in second for n in item['ordinary']])+mean(even)+mean(odd)
    first = opening(True)
    control = opening(False)
    raw = Q(6357, 1024)
    value = raw+3*(mean(first)+end)
    baseline = raw+3*(mean(control)+end)
    data = dict(scale=S, opening=first, no_charge=control, middle=second, even3=even,
                odd3=odd, lower=value, control=baseline, shortfall=old.EDIT-value)
    print(first, control, 'bounds', value, baseline, float(value), float(baseline))
    Path('bound.json').write_text(json.dumps(data, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()

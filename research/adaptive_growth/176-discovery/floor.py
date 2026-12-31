"""Certificate for #176, in billionths. Import the pinned #136 verifier."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

import certify as b

o, R = b.old, b.R
S, BIT, ROW, SIGNS, P = b.S, b.BIT, b.ROW, b.SIGNS, b.P
M, D, C = 11_000_000, 2_700_000, 300_000_000
A, A_FLIP = 36_000_000, 29_700_000
B, B_DIFF, B_EVENT = 50_700_000, 53_500_000, 44_000_000
FULL, PART, OTHER, PARITY = 25_200_000, 17_800_000, 4_000_000, 14_000_000
EQUAL, SKEW = 2_187_500, 1_300_000
BASE3 = 6_835_937
assert 0 < C < S and S == 10**9 and len(o.parts(8)) == 2795
assert (R.M, R.A, R.B) == (6_696_429, 50_371_443, 50_510_951)


def label(h):
    return ''.join(map(str, h))


def coarsen(f):
    for k in o.parts(1+max(f)):
        yield tuple(k[i] for i in f)


def odd(h, z, v, x):
    # Price at two including the fee of h, prior to any event deduction.
    return min(b.odd_cost(b.comparable(h, z), z*v, z*x, m, R.B)-M*m for m in (0, 1))


def diagonals():
    rows = []
    for v, x in ROW:
        w = o.weights(1, v)
        pure = {h: odd(h, 1, v, x)-BIT*o.extra(h, w)//64 for h in P}
        target = tuple(112*t*x+4*z+81*r for t in SIGNS for z, r in ROW)
        for a, d, price in ((7, 7, EQUAL), (1, 49, SKEW)):
            wt = tuple(n*k for n in (a, d) for k in w)
            margin = S
            for g in o.parts(8):
                val = (BIT*o.extra(g, wt)+o.down(o.risk(g, wt, target), S)
                       + R.B*o.lost(g, wt))//sum(wt)
                # For each g slice the worst compatible h has largest baseline.
                ref = [max(pure[h] for h in o.choices(o.key(s))) for s in (g[:4], g[4:])]
                margin = min(margin, ((a+d)*val-a*ref[0]-d*ref[1])//64)
            assert margin >= price
            rows.append([v, x, a, d, margin, price])
    return rows


def bonus(f, u):
    if not u or o.lost(f, (1,)*4):
        return 0
    wt = o.weights(1, u)
    return max([0]+[EQUAL if wt[i] == wt[3-i] else SKEW
                    for i in (0, 1) if f[i] == f[3-i]])


@cache
def terminal(y, xi):
    # Given J at two and the new sign at three, choose f' then J'.
    rows = tuple(product(SIGNS, repeat=3))
    wt = tuple(o.mass(z, y)*o.mass(x, 1)*o.mass(t, xi) for z, x, t in rows)
    target = tuple(81*(x+z)+4*t for z, x, t in rows)
    best = {k: 10*S for k in P}
    for f in o.parts(8):
        first = BIT*o.extra(f, wt)+R.M*sum(n for i, n in enumerate(wt) if f[i] == f[i ^ 1])
        table = o.key(tuple(zip(f[::2], f[1::2])))
        for j in coarsen(f):
            value = (first+BIT*o.extra(j, wt)+o.down(o.risk(j, wt, target), S))//sum(wt)
            best[table] = min(best[table], value)
    return {p: min(best[k] for k in P if o.allows(p, k))-BASE3 for p in P}


@cache
def residual(y, j):
    return min(terminal(y, xi)[o.key(j)] for xi in SIGNS)


def end():
    even = [o.even(3, u, R, o.ZERO, True, True, False) for u in SIGNS]
    odds = [o.odd(3, v, x, True, R, o.ZERO, R, True) for v, x in ROW]
    future = {label(p): [residual(y, p) for y in SIGNS] for p in P}
    assert even == [BASE3]*2 and min(map(min, future.values())) >= 0
    return dict(even=even, odd=odds, supplement=future)


@cache
def reply(t, u, y, w, group, reserve):
    # Entries for all 225 pairs of first partitions. One J book per group.
    p, q = o.weights(1, u), o.weights(y, w)
    wt = tuple(q[i]*n for i in group for n in p)
    target = tuple(4*(x+ROW[i][0])+81*(a+ROW[i][1]) for i in group for x, a in ROW)
    fresh = len(group) == 2 and group[0] ^ group[1] == 2
    future = tuple(81*(x+ROW[i][0]) for i in group for x, _ in ROW)
    best = [10*S]*len(b.ALL)
    for j, indices in b.restrictions(group):
        cost = BIT*o.extra(j, wt)+o.down(o.risk(j, wt, target), S-C if reserve else S)
        if fresh and t == 1:
            risk = sum(o.risk(j[k::2], wt[k::2], future[k::2]) for k in (0, 1))
            cost += o.down(risk, C)-D*sum(wt)
        elif fresh:
            cost += sum(sum(wt[k::2])*residual(y, j[k::2]) for k in (0, 1))
        elif t == 1:
            cost += sum(n*7*(A if ROW[group[k//4]][0] == y else A_FLIP)//8
                        for k, n in enumerate(wt) if j[k] == j[k ^ 2])
        else:
            cost += R.A*o.lost(j, wt)
        val = cost//sum(wt)
        for k in indices:
            if val < best[k]:
                best[k] = val
    assert max(best) < 10*S
    return tuple(best)


@cache
def block(u, y, w, mode):
    which = tuple(i for i in range(4) if mode != 'repeat' or ROW[i][1] == w)
    p, q = o.weights(1, u), o.weights(y, w)
    n = sum(q[i] for i in which)
    first = [(BIT*o.extra(f, p)+M*o.lost(f, p))//sum(p)+bonus(f, u) for f in P]
    reserve = mode == 'reserve'
    fixed = []
    for pair in b.ALL:
        value = 0
        for i in which:
            k = pair[i % 2]
            credit = (A if ROW[i][1] == w else A_FLIP) if mode == 'ordinary' else 0
            value += q[i]*(first[k]-credit*o.blind(P[k]))
        fixed.append(value)
    result = []
    for h in P:
        costs = fixed.copy()
        for g in b.groups(h, which):
            mass = sum(q[i] for i in g)
            terms = reply(2, u, y, w, g, reserve)
            costs = [a+mass*c for a, c in zip(costs, terms)]
        result.append(min(costs)//n+reserve*D)
    return result


@cache
def hidden(u, w):
    # If g erased Z and H separates Y, tie J and the f book across W.
    wt = tuple(o.mass(z, w)*n for z in SIGNS for n in o.weights(1, u))
    target = tuple(4*x+81*(r+z) for z in SIGNS for x, r in ROW)
    best = 10*S
    for f in o.parts(8):
        first = BIT*o.extra(f, wt)+M*o.lost(f, wt)
        credit = 0
        for z, s in zip(SIGNS, (f[:4], f[4:])):
            first += 64*o.mass(z, w)*bonus(s, u)
            credit += 64*o.mass(z, w)*(A if z == w else A_FLIP)*o.blind(s)
        for j in coarsen(f):
            fee = first+BIT*o.extra(j, wt)+R.A*o.lost(j, wt)
            risk = o.risk(j, wt, target)
            best = min(best, (fee+min(o.down(risk, S)-credit,
                                      o.down(risk, S-C)+D*sum(wt)))//sum(wt))
    return best


def common():
    # Same H word on the majority row. Keep J's book across both P.
    wt = o.weights(1, -1)+o.weights(1, 1)
    target = tuple(4*x+81*u for x, u in ROW)*2
    first = {(u, j): min(BIT*o.extra(f, o.weights(1, u))+M*o.lost(f, o.weights(1, u))
                         for f in o.choices(j)) for u, j in product(SIGNS, P)}
    best = 10*S
    for j in o.parts(8):
        fee = BIT*o.extra(j, wt)+R.A*o.lost(j, wt)
        fee += first[-1, o.key(j[:4])]+first[1, o.key(j[4:])]
        best = min(best, (fee+o.down(o.risk(j, wt, target), S))//sum(wt))
    return best


def middle(joint):
    data = []
    for y, w, xi in product(SIGNS, repeat=3):
        cost = [odd(h, y, w, xi) for h in P]
        net = [c-B_EVENT*o.blind(h) for c, h in zip(cost, P)]
        full = min(c+t for c, t in zip(net, block(0, y, w, 'event')))
        partial, plain, erased, bad, bare, clean = [], [], [], [], [], []
        majority = ROW.index((y, w))
        for u in SIGNS:
            normal = block(u, y, w, 'ordinary')
            reserve = block(u, y, w, 'reserve')
            ordinary = min(c+min(a, d) for a, d, c in zip(normal, reserve, cost))
            plain.append(ordinary)
            loss = min(cost[0]+min(normal[0], reserve[0]),
                       cost[P.index((0, 0, 1, 1))]+hidden(u, w))
            erased.append(loss)
            assert loss >= ordinary+(B if u == w else B_DIFF), (u, y, w, loss, ordinary)
            mix, repeat = block(u, y, 0, 'event'), block(0, y, w, 'repeat')
            partial.append(min(c+(a+3*d)//4 for c, a, d in zip(net, mix, repeat)))
            single = block(u, y, w, 'event')
            bare.append(min(single))
            clean.append(min(c+t for c, t in zip(cost, single)))
            bad.append(min(c+t for h, c, t in zip(P, cost, single)
                           if max(h) != 2 or h[majority] == h[majority ^ 2]))
        assert 2*(full-FULL) >= sum(plain)
        assert sum(partial)-2*PART >= sum(plain)
        unusual = min(bad[i]+clean[1-i] for i in (0, 1))//2
        distinct = (sum(clean)+BIT*(49-15)//64)//2
        identical = min(cost)+49*joint//64
        assert 2*(min(unusual, distinct, identical)-OTHER) >= sum(plain)
        parity = sum(bare)//2+S*81**2*7//(16*224**2)-max(M, 8*EQUAL)
        assert 2*(parity-PARITY) >= sum(plain)
        data.append(dict(context=[y, w, xi], ordinary=plain, erased=erased, full=full,
                         partial=partial, unusual=unusual, distinct=distinct,
                         identical=identical, parity=parity, bare=bare))
    return data


def transfer(h, same):
    if h == (0, 0, 1, 2):
        return 2_800_000
    if same and h == (0, 1, 0, 1):
        return 1_170_000
    if same and h == (0, 1, 2, 1):
        return 105_000
    return 0


def lost_price(p, w):
    return B if p == w else B_DIFF


def event_price(h, g, v, w, parity):
    # At a change of X with P hidden. Return twice the conditional price.
    lost = [g[k+v] == g[k+v+2] for k in (0, 4)]
    event = b.trigger(*h, g, v)
    if event:
        return 2*(FULL if event == b.FULL else PART)+B_EVENT*sum(lost)
    if any(lost):
        return sum(lost_price(p, w) for p, d in zip(SIGNS, lost) if d)
    cross = g[v] == g[v+6] and g[v+2] == g[v+4]
    return 2*(PARITY if parity and cross else OTHER)


@cache
def coupled(w, parity):
    p = o.weights(1, 0)
    wt = p*2
    target = tuple(4*z+81*v for z, v in ROW)*2
    best = S
    for pair in product(P, repeat=2):
        repeat = sum(b.odd_cost(h, 0, w, False, lost_price(u, w))
                     for u, h in zip(SIGNS, pair))
        tariff = sum(transfer(h, u == w) for u, h in zip(SIGNS, pair))
        fee = sum(BIT*o.extra(h, p) for h in pair)
        for g in b.conditional_g(pair):
            add = sum(event_price(pair, g, j, w, parity) for j in (0, 1))
            raw = fee+BIT*o.extra(g, wt)+o.down(o.risk(g, wt, target), S)
            change = (raw+8*add)//32
            best = min(best, (7*repeat+8*tariff+2*change)//16)
    return best


def opening(parity):
    first = {}
    for w, f in product(SIGNS, P):
        if not o.lost(f, (1,)*4) and f[0] == f[1]:
            price = coupled(w, parity)
        else:
            price = sum(min(b.odd_cost(h, 0, w, f[i] == f[i+2], lost_price(u, w))
                            +transfer(h, u == w) for h in P)
                        for i, u in enumerate(SIGNS))//2
        first[w, f] = price+BIT*o.extra(f, o.weights(1, 0))//16
    result = []
    for y in SIGNS:
        vals = []
        q = o.weights(y, 0)
        for h in P:
            terms = []
            for g in b.groups(h, range(4)):
                terms.append((sum(q[i] for i in g), reply(1, 0, y, 0, g, False)))
            debit = transfer(b.comparable(h, y), y == 1)
            for k, (a, d) in enumerate(product(P, repeat=2)):
                cost = 8*(first[-1, a]+first[1, d])+sum(n*t[k] for n, t in terms)
                vals.append((cost//16-debit, [label(t) for t in (h, a, d)]))
        m = min(t for t, _ in vals)
        result.append(dict(y=y, floor=m, ties=[row for t, row in vals if t == m]))
    return result


def main():
    last = end()
    diag = diagonals()
    tied = common()
    two = middle(tied)
    tail = b.mean(last['even'])+b.mean(last['odd'])+b.mean([v for r in two for v in r['ordinary']])
    base = Q(6357, 1024)
    prior = Q(json.loads(Path('certificate.json').read_text())['tests']['joint']['lower'])
    feasible = json.loads(Path('prior/164-discovery/replay.json').read_text())
    bills = {name: Q(record['interval'][1]) for name, record in feasible.items()}
    results = {}
    for case, flag in [('common_only', False), ('parity', True)]:
        first = opening(flag)
        val = base+3*(b.mean([r['floor'] for r in first])+tail)
        print(case, [r['floor'] for r in first], val, float(val), val-o.EDIT)
        results[case] = dict(first=first, lower=val, minus_switch=val-o.EDIT)
    value = results['parity']['lower']
    assert prior == Q(10600837599, 1600000000)
    assert results['common_only']['lower'] < o.EDIT < value <= min(bills.values())
    assert all(Q(r['bill']) >= value for f in feasible.values() for r in f['variants'].values())
    data = dict(scale=S, prior=prior, switch=o.EDIT, baseline=base, terminal=last,
                diagonals=diag, joint=tied, middle=two, results=results,
                upper=bills, width=min(bills.values())-value)
    Path('floor.json').write_text(json.dumps(data, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()

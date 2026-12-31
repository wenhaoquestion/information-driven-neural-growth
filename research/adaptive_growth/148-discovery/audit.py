"""Second calculation. Use the published rational verifier, no certificate import."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json
import verify as v  # pinned independent code from 136-discovery

S = 10**9
BIT = S//40


def check(value, number):
    # New rational calculation is independent of the floor operations.
    assert 0 <= value-number < 10, (value, number)


@cache
def refinements(j):
    return v.support(v.pattern(j))


def class_sizes(f, target, masses, tied):
    # In each second-output cell count the sizes of its first fibers.
    bins = {}
    for a, b, mass in zip(f, target, masses):
        counts = bins.setdefault(b if tied else '*', {})
        counts[a] = counts.get(a, 0)+mass
    return {k: (len(cells), max(cells.values())) for k, cells in bins.items()}


def length(j, f, g, wt, tied):
    # Identify fibers across W by partial matchings instead of guessing f.
    a = class_sizes(f, j[:4], wt[:4], tied)
    b = class_sizes(g, j[4:], wt[4:], tied)
    sizes = [(a.get(k, (0, 0)), b.get(k, (0, 0))) for k in a.keys() | b.keys()]
    count = sum(max(i, j) for (i, _), (j, _) in sizes)
    if count > 4:
        return None
    if count < 3:
        return 0
    short = max(m+n for (_, m), (_, n) in sizes) if count == 3 else 0
    return BIT*(sum(wt)-short)


@cache
def hidden(u, w):
    weights = [n*(7 if z == w else 1) for z in v.signs for n in v.law(1, u)]
    targets = [4*x+81*(a+z) for z in v.signs for x, a in v.rows]
    best = [S, S]
    examples = [None, None]
    for j in v.large:
        raw = v.error(j, weights, targets)
        second = v.fee(j, weights)+v.R*v.lost(j, weights)
        for f, g in product(refinements(j[:4]), refinements(j[4:])):
            blocked = v.blind(f)*sum(weights[:4])+v.blind(g)*sum(weights[4:])
            term = min(S*raw-v.A*blocked, (S-v.C)*raw+sum(weights)*v.D)
            cost = second+term+11000000*v.lost(f+g, weights)
            for tied in (0, 1):
                fee = length(j, f, g, weights, tied)
                if fee is None:
                    continue
                total = (cost+fee)/sum(weights)
                if total < best[tied]:
                    best[tied] = total
                    examples[tied] = (j, f, g)
    print('references', u, w, 'exact difference', best[1]-best[0], examples)
    return best


def odd_values(y, w, x):
    return {h: min(v.odd(w*y, x*y, m, v.L)[v.pattern(h[::-1]) if y == -1 else h]
                   -11000000*m for m in (0, 1))-v.B*v.blind(h) for h in v.small}


@cache
def first(j, u):
    wt = v.law(1, u)
    return min(v.fee(f, wt)+11000000*v.lost(f, wt) for f in refinements(j))


@cache
def branch(u, w):
    wt = v.law(1, u)*(2 if u else 1)
    ys = [4*x+81*(a+z) for z in ([w, -w] if u else [w]) for x, a in v.rows]
    result = {}
    for j in (v.large if u else v.small):
        value = v.error(j, wt, ys)*S+v.R*v.lost(j, wt)+first(j[:4], u)
        if u:
            value += first(j[4:], u)
        # Use every feasible length vector, even dominated choices.
        for fees in product((0, 1), repeat=len(set(j))):
            if sum(2-k for k in fees) > 4:
                continue
            flags = tuple(fees[int(k)] for k in j)
            bill = (value+BIT*sum(n*d for n, d in zip(wt, flags)))/sum(wt)
            result[flags[:4]] = min(result.get(flags[:4], S), bill)
    return result


@cache
def common_length(w):
    # Start from the two repeat-only signatures, one per transition.
    rpt = branch(0, w)
    best = S
    for a, b in product(rpt, repeat=2):
        # Reconstruct component masses over actual (P, U) pairs.
        pair = {(p, u): Q(7 if p == u else 1, 16)
                for p, u in product((0, 1), repeat=2)}
        cost = sum(m*rpt[a if p == u else b]*3/4 for (p, u), m in pair.items())
        for p in (0, 1):
            signature = tuple((a if p == k % 2 else b)[k] for k in range(4))
            weight = (pair[p, 0]+pair[p, 1])/4
            cost += weight*branch(v.signs[p], w)[signature]
        best = min(best, cost)
    return best


def check_local(d):
    assert {tuple(r['context']) for r in d['routes']} == set(product(v.signs, repeat=4))
    assert {tuple(r['context']) for r in d['overlap']} == set(product(v.signs, repeat=3))
    for r in d['routes']:
        u, y, w, x = r['context']
        odds = odd_values(y, w, x)
        standard = v.menu(2, u, y, w, 'usual')
        check(min(standard[h]+odds[h] for h in v.small), r['floor'])
        check(standard['0000']+odds['0000'], r['constant'])
        free, tied = hidden(u, w)
        check(free+odds['0011'], r['free'])
        check(tied+odds['0011'], r['tied'])
        assert r['constant'] > r['tied']
        assert r['gain'] == r['tied']-r['floor']
        assert r['increment'] == r['tied']-r['free']
    for r in d['overlap']:
        y, w, x = r['context']
        odds = odd_values(y, w, x)
        repeat = v.menu(2, 0, y, w, 'repeat')
        menus = []
        ordinary = []
        for u in v.signs:
            mix = v.menu(2, u, y, 0, 'balanced')
            menus.append({h: odds[h]+(3*repeat[h]+mix[h])/4 for h in v.small})
            ordinary.append(min(odds[h]+n for h, n in v.menu(2, u, y, w, 'usual').items()))
        vals = [((menus[0][a]+menus[1][b])/2, (a, b)) for a, b in v.pairs]
        partial = min(vals)[0]
        other = min(c for c, ab in vals if ab != ('0011', '0011'))
        tied = common_length(w)+odds['0011']
        check(partial, r['partial'])
        check(other, r['other'])
        check(tied, r['tied'])
        check(min(other, tied), r['new'])
        assert min(other, tied)-sum(ordinary)/2 >= 17800000
        assert min(other, tied)-partial >= 1300000


@cache
def mixed_rows():
    wt = v.law(1, 0)*2
    targets = [4*z+81*a for z, a in v.rows]*2
    # Compress the candidates by their h tables and prices.
    table = {}
    for g in v.large:
        raw = (v.fee(g, wt)+S*v.error(g, wt, targets)+v.B*v.lost(g, wt))/sum(wt)
        for a, b in product(refinements(g[:4]), refinements(g[4:])):
            full, part, lost = 0, 0, [0, 0]
            for k in (0, 1):
                if g[k+2] == g[k+6] and a[k] != a[k+2] and b[k] != b[k+2]:
                    full += g[k] == g[k+4]
                    part += g[k] != g[k+4]
                else:
                    lost[0] += g[k] == g[k+2]
                    lost[1] += g[k+4] == g[k+6]
            key = a, b, full, part, *lost
            table[key] = min(table.get(key, S), raw)
    return table


@cache
def uncoupled(mixed, price):
    # After reflecting Z the preceding X may have either sign. For mixed
    # X check the lower envelope after minimizing h, including its transfer.
    rows = [min(c+v.transfer.get(h, 0) for h, c in v.odd(0, x, mixed, price).items())
            for x in (1, -1)]
    assert min(rows) == rows[0]
    return rows[0]


def row_costs(rates, w):
    same, diff, subset, upgrade = rates
    add = [same-subset if w == p else diff for p in v.signs]
    wt = v.law(1, 0)
    best = S
    for (a, b, full, part, i, j), raw in mixed_rows().items():
        changed = raw+Q(25000000*full+(16000000+upgrade)*part, 2)+Q(i*add[0]+j*add[1], 4)
        changed += Q(v.fee(a, wt)+v.fee(b, wt), 32)
        repeat = sum(v.odd(0, 1, False, v.B+n)[h] for h, n in zip((a, b), add))/2
        transfer = Q(v.transfer.get(a, 0)+v.transfer.get(b, 0), 2)
        best = min(best, transfer+(7*repeat+changed)/8)
    out = {}
    for f in v.small:
        val = Q(v.fee(f, wt), 16)
        if f in ('0011', '0012'):
            val += best
        else:
            for k, n in enumerate(add):
                val += uncoupled(f[k] == f[k+2], v.B+n)/2
        out[f] = val
    return out


@cache
def old_columns(y):
    values = {}
    for h in v.small:
        cols = [v.column(1, 0, y, 0, g)[0] for g in v.buckets(h, range(4))]
        transfer = v.transfer.get(v.pattern(h[::-1]) if y == -1 else h, 0)
        for pair in v.pairs:
            values[h, *pair] = sum(c[pair] for c in cols)/256-transfer
    return values


def opening(rates, item):
    a, b = [row_costs(rates, w) for w in v.signs]
    values = []
    for index, y in enumerate(v.signs):
        rows = {k: val+(a[f]+b[g])/2+
                (Q(rates[2]*v.lost(h, v.law(y, 0)), 16) if y == 1 else 0)
                for k, val in old_columns(y).items() for h, f, g in (k,)}
        best = min(rows.values())
        values.append(best)
        check(best, item['opening'][index])
        exact = {k for k, n in rows.items() if n == best}
        printed = {tuple(''.join(map(str, p)) for p in row)
                   for row in item['minimizing_rows'][index]}
        assert exact == printed
    return sum(values)/2


def main():
    d = json.loads(Path('certificate.json').read_text())
    check_local(d)
    baseline = Q(10599410079, 1600000000)
    exact = {}
    for name, item in d['tests'].items():
        rates = tuple(item['prices'])
        same, diff, subset, partial = rates
        assert 0 <= subset <= same <= 3900000 and 0 <= diff <= 9500000 and 0 <= partial <= 1800000
        for r in d['routes']:
            u, _, w, _ = r['context']
            price = same if u == w else diff
            assert price <= r['gain']
            if name == 'increment_only':
                assert price <= r['increment']
        val = exact[name] = opening(rates, item)
        increase = Q(3, S)*(Q(sum(item['opening']), 2)-93951824)
        assert Q(item['increase']) == increase
        assert baseline+increase == Q(item['lower']) == Q(5199, 784)-Q(item['shortfall'])
        print(name, 'exact opening per pair in billionths', val, 'increase', increase)
    assert (exact['joint']-exact['released'])*3/S == Q(2148822997, 2408448000000) > Q(4461, 5000000)
    controls = json.loads(Path('controls.json').read_text())
    for start in ('Early', 'Late'):
        # Both released starts preserve Z. Only Early triggers the full test.
        assert Q(controls[start]['spend'])+Q(controls[start]['full_charge']) >= 3*exact['joint']/S
        assert set(controls[start]['bills']) == {'joint', 'repeat', 'original'}
        assert all(Q(v) >= Q(d['tests']['joint']['lower'])
                   for v in controls[start]['bills'].values())


if __name__ == '__main__':
    main()

"""Exact checks for #24. No external inputs or numerical dependencies."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
import json

B, h, H = 3, 2, 4
n = B * h
A = h * (h + 1) // 2
PRICES = (0, 1, F(3, 2), 2, F(39, 14), 3, 4)
PRIMARY = (3, F(1, 4), 2)


def require(ok, witness):
    if not ok:
        raise AssertionError(witness)


def cycle(step):
    # Each entry is the sender that feeds this receiver.
    return tuple(i - 1 if i % h else ((i // h - step) % B) * h + h - 1
                 for i in range(n))


G0, G1 = cycle(1), cycle(-1)


def cones(g):
    seen = [1 << i for i in range(n)]
    for _ in range(h):
        seen = [m | seen[g[i]] for i, m in enumerate(seen)]
    return tuple(mask ^ (1 << i) for i, mask in enumerate(seen))


T0, T1 = cones(G0), cones(G1)
UNION = tuple(a | b for a, b in zip(T0, T1))


def flat(masks):
    return sum(m << (n*i) for i, m in enumerate(masks))


def signature(masks):
    a, b, m = flat(T0), flat(T1), flat(masks)
    return ((m & a & b).bit_count(), (m & a & ~b).bit_count(),
            (m & b & ~a).bit_count())


def risk(sig, p):
    both, left, right = sig
    reward = both + left * (1-p)**2 + right * p**2
    return H * (F(n, h) - reward / h**2)


def logs(k, q):
    # Enumerate full logs first. Only then combine identical posteriors.
    mass = Counter()
    for bits in product((0, 1), repeat=k):
        ones = sum(bits)
        a = q**ones * (1-q)**(k-ones)
        b = (1-q)**ones * q**(k-ones)
        if a + b:
            mass[b / (a+b)] += (a+b) / 2
    require(sum(mass.values()) == 1, (k, q, mass))
    return mass


def transitions():
    layouts = list(permutations(range(n)))
    masks = [flat(cones(g)) for g in layouts]
    signatures = [signature(cones(g)) for g in layouts]
    table, counts = [], Counter()
    for old, before, initial in zip(layouts, masks, signatures):
        cheapest = {}
        for new, after, final in zip(layouts, masks, signatures):
            edits = sum(a != b for a, b in zip(old, new))
            gain = (after & ~before).bit_count()
            require(gain <= edits * A, (old, new, gain, edits))
            counts[edits, gain] += 1
            # Equal signatures have the same service risk for every log.
            # An extra edit never helps within that equivalence class.
            cheapest[final] = min(cheapest.get(final, n+1), edits)
        table.append((initial, cheapest))
    changed = sum(a != b for a, b in zip(G0, G1))
    fresh = (flat(T1) & ~flat(T0)).bit_count()
    require(changed == B and fresh == A * changed, (changed, fresh))
    return table, dict(layouts=len(table), pairs=sum(counts.values()),
                       target_new_pairs=fresh, target_edits=changed,
                       tight_by_changed_inputs=[counts[e, A*e] for e in range(n+1)])


def optimum_table(table, posteriors):
    # Share identical post-calibration minimizations across prior laws.
    sigs = set(sig for sig, _ in table)
    service = {p: {s: risk(s, p) for s in sigs} for p in posteriors}
    envelopes = {}
    for p in posteriors:
        for c in PRICES:
            envelopes[p, c] = [
                min(service[p][sig] + c*e for sig, e in options.items())
                for _, options in table]
    return service, envelopes


def compare(table, service, envelopes, k, q, c, mass):
    fee = F(k, 16)
    fixed = fee + min(sum(w*service[p][sig] for p, w in mass.items())
                      for sig, _ in table)
    adaptive = fee + min(sum(w*envelopes[p, c][i] for p, w in mass.items())
                         for i in range(len(table)))
    start, final = signature(T0), signature(T1)
    old = paid = union = fee
    changes = saving = ties = F(0)
    for p, w in mass.items():
        margin = F(H*A, h*h) * (2*p - 1) - c
        old += w * service[p][start]
        if margin > 0:
            changes += w
            paid += w * (service[p][final] + B*c)
        else:
            ties += w * (margin == 0)
            paid += w * service[p][start]
        saving += w * B * max(0, margin)
        union += w * risk(signature(UNION), p)
    require(old == fixed and paid == adaptive and saving == fixed - adaptive,
            (k, q, c, old, fixed, paid, adaptive, saving))
    threshold = (adaptive - union) / B
    require(threshold >= 0 and union + B*threshold == adaptive, (k, q, c))
    if (k, q, c) == PRIMARY:
        require(saving > 0, ('primary', saving))
    return dict(K=k, q=q, c=c, fixed=fixed, editable=adaptive, saving=saving,
                switch_mass=changes, tie_mass=ties, union_at_zero=union,
                union_at_one=union+B, union_at_three=union+3*B, spare_tie=threshold)


def forward(x, p, mode):
    # One scalar per directed link. Inside a block forward the previous
    # message. At its entrance the two-port control mixes the two senders.
    msg = list(x)
    total = [0] * n
    for r in range(1, h+1):
        if mode == 'union':
            msg = [msg[i-1] if i % h else (1-p)*msg[G0[i]] + p*msg[G1[i]]
                   for i in range(n)]
        else:
            g = G1 if mode == 'one' else G0
            msg = [msg[j] for j in g]
        for i, v in enumerate(msg):
            weight = 1 if r <= i % h or mode == 'union' else (p if mode == 'one' else 1-p)
            total[i] += weight * v
    return [F(v, h) for v in total]


def targets(i, step):
    # Direct block slicing independent of the propagation calculation.
    block, pos = divmod(i, h)
    pred = (block - step) % B
    return (list(range(block*h, i)) + list(range(pred*h + pos, (pred+1)*h)))


def check_signs(posteriors):
    masks = dict(zero=T0, one=T1, identity=cones(tuple(range(n))),
                 short=cones((1, 0, 3, 2, 5, 4)), union=UNION)
    for p in posteriors:
        losses = Counter()
        for x in product((-1, 1), repeat=n):
            for mode, reachable in masks.items():
                predicted = []
                for i in range(n):
                    a, b = targets(i, 1), targets(i, -1)
                    actual0 = F(sum(x[j] for j in a), h)
                    actual1 = F(sum(x[j] for j in b), h)
                    observed0 = F(sum(x[j] for j in a if reachable[i] >> j & 1), h)
                    observed1 = F(sum(x[j] for j in b if reachable[i] >> j & 1), h)
                    y = (1-p)*observed0 + p*observed1
                    predicted.append(y)
                    losses[mode] += (1-p)*(y-actual0)**2 + p*(y-actual1)**2
                    if mode == 'union':
                        require(y == (1-p)*actual0 + p*actual1, (mode, p, x))
                if mode in ('zero', 'one', 'union'):
                    require(forward(x, p, mode) == predicted, (mode, p, x, predicted))
        for mode, reachable in masks.items():
            require(H*losses[mode]/(2**n) == risk(signature(reachable), p), (mode, p))
    return dict(patterns=2**n, layouts=list(masks), posteriors=sorted(posteriors))


def main():
    laws = {(k, q): logs(k, q) for q in (F(0), F(1, 4), F(1, 2)) for k in range(4)}
    ps = sorted({p for mass in laws.values() for p in mass})
    signs = check_signs(ps)
    table, summary = transitions()
    service, envelopes = optimum_table(table, ps)
    cases = [compare(table, service, envelopes, k, q, c, mass)
             for (k, q), mass in laws.items() for c in PRICES]
    menu = []
    for q in sorted({row['q'] for row in cases}):
        for c in PRICES:
            group = [row for row in cases if (row['q'], row['c']) == (q, c)]
            best = {col: min((r[col], r['K']) for r in group)
                    for col in ('fixed', 'editable', 'union_at_zero')}
            menu.append(dict(q=q, c=c, best_cost_and_K=best))
    primary = next(row for row in cases if (row['K'], row['q'], row['c']) == PRIMARY)
    print(json.dumps(dict(primary=primary, census=summary, direct=signs,
                          strict=sum(r['saving'] > 0 for r in cases),
                          tied=sum(r['saving'] == 0 for r in cases),
                          cases=cases, optimized_K=menu), default=str, indent=2))


if __name__ == '__main__':
    main()

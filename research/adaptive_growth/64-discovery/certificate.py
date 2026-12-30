"""One-bit converse. Exact binary partitions, all masks and both deadlines."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNS = (-1, 1)
PAIRS = list(product(SIGNS, repeat=2))
SCALE = 224
# If the two Z signs cannot be distinguished given their predecessor,
# the error on 81 Z is 81^2 times the conditional variance 7/16.
LOST = Q(81**2 * 7, 16)


def mass(sign, old):
    return 1 if old == 0 or sign != old else 7


def scatter(n, total, squares):
    """Unnormalized squared error about the weighted mean."""
    return squares - Q(total**2, n) if n else Q(0)


@cache
def second_bit(rows, allow_w, joint):
    """Minimize B alone and B+D within a fiber of f. All masses are integers."""
    # Row order ends in W,Z. If W is inaccessible, tie the two W entries.
    n = len(rows)
    keys = [(j//4, (j//2) % 2 if allow_w else 0, j % 2) for j in range(n)]
    labels = sorted(set(keys))
    index = [labels.index(key) for key in keys]
    best = None
    for word in range(1 << (len(labels)-1)):  # output complementation is free
        g = [(word >> j) & 1 for j in index]
        weight, total, squares = [0, 0], [0, 0], [0, 0]
        collision = 0
        for j, (m, odd) in enumerate(rows):
            b = g[j]
            weight[b] += m
            total[b] += m*odd
            squares[b] += m*odd**2
            if joint and g[j] == g[j ^ 1]:
                collision += m
        loss = sum(scatter(*stats) for stats in zip(weight, total, squares))
        pair = (loss, loss + collision*LOST)
        best = pair if best is None else tuple(map(min, best, pair))
    return best


def local(context, paid_a, paid_bprev, joint):
    """One block. Return minima indexed by paid middle sites A_next and B_i."""
    sx, su, sw, sz = context
    denominator = 8*8*(8 if su else 2)*(8 if sw else 2)
    best = {}
    # f is binary on (X,U). If constant, refining it to X can only help.
    for word in range(1, 8):
        f = {key: (word >> j) & 1 for j, key in enumerate(PAIRS)}
        if not paid_a and any(f[x, -1] != f[x, 1] for x in SIGNS):
            continue
        even = odd = both = 0
        lost_x = total_mass = 0
        for bit in (0, 1):
            n = total = squares = 0
            rows = []
            for x, u in PAIRS:
                if f[x, u] != bit:
                    continue
                for w, z in PAIRS:
                    m = mass(x, sx)*mass(u, su)*mass(w, sw)*mass(z, sz)
                    n += m
                    total += m*(4*x + 81*u)
                    squares += m*(4*x + 81*u)**2
                    lost_x += m*(f[x, u] == f[-x, u])
                    rows.append((m, 112*x + 81*w + 4*z))
            even += scatter(n, total, squares)
            total_mass += n
            b, bd = second_bit(tuple(rows), paid_bprev, joint)
            odd += b
            both += bd
        assert total_mass == denominator
        for c, d in product((0, 1), repeat=2):
            value = even + odd
            if joint:
                value += LOST * (lost_x if c else denominator)
                value += (both - odd) if d else LOST * denominator
            value /= denominator * SCALE**2
            best[c, d] = min(best.get((c, d), value), value)
    return best


def table(joint):
    """Average after minimization. All preceding signs have independent fair laws."""
    old = (0,) if joint else SIGNS  # U,W start fair on request 1
    contexts = list(product(SIGNS, old, old, SIGNS))
    result = {}
    for a, bprev in product((0, 1), repeat=2):
        cases = [local(s, a, bprev, joint) for s in contexts]
        for c, d in product((0, 1), repeat=2):
            result[a, bprev, c, d] = sum(row[c, d] for row in cases)/len(cases)
    return result


def group_sum(mask, costs):
    def paid(site):
        return (mask >> (site % 6)) & 1
    return sum(costs[paid(i), paid(i-1), paid(i+2), paid(i+1)] for i in (0, 2, 4))


def main():
    bills = json.loads((HERE/'bills.json').read_text())
    screen = json.loads((HERE/'screen.json').read_text())
    unbounded = Q(screen['retain'][3]) - Q(6, 8)
    assert unbounded == 9-9*Q(1, 28)**2 - Q(27, 4)*Q(27, 28)**2*Q(9, 16)
    switch = Q(screen['must_edit'][3])
    joint, last = table(True), table(False)
    first_only = {}
    for a, b in product((0, 1), repeat=2):
        rows = [local((x, 0, 0, z), a, b, False) for x, z in PAIRS]
        for c, d in product((0, 1), repeat=2):
            first_only[a, b, c, d] = sum(r[c, d] for r in rows)/len(rows)
    records = []
    for mask in range(64):
        pair = group_sum(mask, joint)
        final = group_sum(mask, last)
        base = unbounded + Q(mask.bit_count(), 8)
        records.append(dict(mask=mask, joint=pair, last=final,
                            bound=base+pair+final,
                            separate=base+group_sum(mask, first_only)+2*final))
    lower = min(r['bound'] for r in records)
    masks = [r['mask'] for r in records if r['bound'] == lower]
    assert records[63]['separate'] < switch < lower
    advantage = Q(7, 32)*(lower-switch)
    assert advantage > Q(9, 1000)
    alt = bills['fixed_alternating']['by_ones']
    upper = Q(7, 32)*(Q(alt[3]['conditional'])-switch)
    editable_lower = Q(68445, 14336)+Q(7, 32)*(switch-Q(screen['retain'][3]))
    editable_upper = Q(bills['editable_alternating']['expected']['total'])
    fixed_upper = Q(bills['fixed_alternating']['expected']['total'])
    assert editable_upper + upper == fixed_upper
    assert editable_upper < Q(screen['editable']['other_718'])
    guaranteed = min(advantage, Q(screen['fixed']['other_718'])-editable_upper)
    assert guaranteed == advantage
    summary = dict(projection_risk=unbounded, separate_full=records[63]['separate'],
                   joint_min=lower, minimizing_masks=masks, switch=switch,
                   saving=[guaranteed, upper], editable=[editable_lower, editable_upper],
                   fixed=[editable_lower+guaranteed, fixed_upper])
    print(json.dumps(summary, indent=2, default=str))
    rows = [dict(bits=list(key), joint=joint[key], last=last[key], first=first_only[key])
            for key in sorted(joint)]
    evidence = dict(summary=summary, blocks=rows, masks=records)
    (HERE/'certificate.json').write_text(json.dumps(evidence, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()

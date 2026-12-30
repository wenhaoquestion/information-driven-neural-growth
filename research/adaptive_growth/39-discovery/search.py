"""#39. Exhaustive search using a 6-by-6 reachability bit matrix."""
import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb

N = 6
V = range(N)
ORDERS = ((0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3))


def require(ok, info):
    if not ok:
        raise AssertionError(info)


def mask(a, b):
    return 1 << (N*a + b)


def pairs(order, d):
    return {(a, order[(i+d) % N]) for i, a in enumerate(order)}


def bits(edges):
    return sum(mask(a, b) for a, b in edges)


def constants():
    # Count likelihoods include the prior, K=3 and flip probability 1/4.
    probs = [F(comb(3, k)*(3**k + 3**(3-k)), 128) for k in range(4)]
    posts = [F(3**k, 3**k + 3**(3-k)) for k in range(4)]
    second = sum(w*p*p for w, p in zip(probs, posts))
    require(sum(probs) == 1 and second == F(85, 224), (probs, posts, second))
    # Scale by 224. One missing shared sign costs 4*(1/2)^2 = 1.
    full = F(3, 16) + 18*(F(1, 2) - second)
    fixed = full + 9*second
    saving = sum(3*w*max(0, 3*(2*p-1)-2) for w, p in zip(probs, posts))
    editable = fixed - saving
    require((full, fixed, saving, editable) ==
            (F(33, 14), F(1293, 224), F(33, 64), F(2355, 448)), 'benchmark')
    return dict(count_mass=probs, posterior=posts, second=second, full=full,
                fixed=fixed, saving=saving, editable=editable)


def search():
    inputs = constants()
    targets = [pairs(t, 1) | pairs(t, 2) for t in ORDERS]
    shared = bits(targets[0] & targets[1])
    private = bits(targets[0] ^ targets[1])
    require((shared.bit_count(), private.bit_count()) == (3, 18), 'target overlaps')
    rings = [pairs(t, 1) for t in ORDERS]
    union = rings[0] | rings[1]
    hist = [Counter() for _ in range(4)]
    best = [10**6]*4
    subset = [10**6]*4
    winners = [[] for _ in range(4)]
    for perm in permutations(V):
        base = set(enumerate(perm))
        inside = base in rings
        pred = [perm.index(i) for i in V]
        reachable = bits(base) | bits({(a, perm[perm[a]]) for a in V})
        extra = [(a, b) for a in V for b in V if perm[a] != b]
        # One shortcut alone, preceded or followed by a base edge.
        single = [mask(a, b) | mask(pred[a], b) | mask(a, perm[b]) for a, b in extra]
        # Include both possible orders of two distinct shortcuts.
        joint = [[(mask(a, d) if b == c else 0) | (mask(c, b) if d == a else 0)
                  for c, d in extra] for a, b in extra]
        for s in range(4):
            for idx in combinations(range(len(extra)), s):
                r = reachable
                for j in idx:
                    r |= single[j]
                if s >= 2:
                    r |= joint[idx[0]][idx[1]]
                if s == 3:
                    r |= joint[idx[0]][idx[2]] | joint[idx[1]][idx[2]]
                missing = (3 - (r & shared).bit_count(), 18 - (r & private).bit_count())
                hist[s][missing] += 1
                penalty = 224*missing[0] + 85*missing[1]
                if inside and all(extra[j] in union for j in idx):
                    subset[s] = min(subset[s], penalty)
                if penalty < best[s]:
                    best[s] = penalty
                    winners[s] = []
                if penalty == best[s]:
                    winners[s].append(dict(successors=perm, spares=[extra[j] for j in idx],
                                           missing=missing))
    rows = []
    for s, counts in enumerate(hist):
        total = sum(counts.values())
        require(total == 720*comb(30, s), (s, total))
        optimum = inputs['full'] + F(best[s], 224)
        rows.append(dict(s=s, labeled=total, optimal_count=len(winners[s]),
                         optimum=optimum, union_subset=inputs['full']+F(subset[s], 224),
                         at_most=min([optimum]+[a['optimum'] for a in rows]),
                         witness=winners[s][0],
                         census=[[i, j, num] for (i, j), num in sorted(counts.items())]))
    require(rows[0]['optimum'] == inputs['fixed'] and
            rows[3]['optimum'] == inputs['full'], 'endpoint')
    return dict(inputs=inputs, rows=rows, winners=winners,
                least={key: min(r['s'] for r in rows if r['at_most'] <= inputs[key])
                       for key in ('editable', 'full')})


if __name__ == '__main__':
    print(json.dumps(search(), default=str, indent=2))

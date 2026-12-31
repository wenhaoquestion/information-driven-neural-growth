"""Exact finite checks. Run through verify.sh with the pinned releases."""

from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import comb

import previous


def ceil_log7(x):
    h = 0
    while 7**h < x:
        h += 1
    return h


@lru_cache(None)
def walk(h):
    # Solve both absorbing-walk recurrences by elimination. States are
    # -h+1,...,h-1. Boundary payments are (1,0) on the left, (0,0) right.
    n = 2*h-1
    mat = [[F((8 if j == i else -1 if j == i-1 else -7 if j == i+1 else 0))
            for j in range(n)] + [F(i == 0), F(8)] for i in range(n)]
    for i in range(n):
        mat[i] = [a/mat[i][i] for a in mat[i]]
        for j in range(n):
            if j != i:
                mat[j] = [a-mat[j][i]*b for a, b in zip(mat[j], mat[i])]
    err, fee = mat[h-1][-2:]
    assert err == F(1, 1+7**h)
    assert fee == h*(1-2*err)*F(4, 3)
    return err, fee


@lru_cache(None)
def error(r):
    assert r > 0 and r % 2 == 1
    return F(sum(comb(r, k)*7**(r-k) for k in range(r//2+1, r+1)), 8**r)


def policy(d, h, r):
    p, length = walk(h)
    a, e = (1-p)**(2*d), error(r)
    fee = 2*d*length + 2*r
    reject_good = a*2*e*(1-e)
    accept_bad = (1-a)*2*e*(1-e)
    accept = a - reject_good + accept_bad
    wrong = a*e*e + accept_bad/2
    assert 0 < accept <= 1 and 0 < wrong < accept and fee >= 2*d*h+2*r
    retry = (fee + (2 << d)*wrong)/accept
    once = fee + (2 << d)*(wrong + (1-accept)/2)
    return retry, once, fee, a, reject_good, accept_bad, accept, wrong


def rank(d):
    # Omitted pairs cost more in guaranteed fees than this feasible policy.
    bound = policy(d, 2, 3)[0]
    table = []
    for h in range(1, int(bound)//(2*d)+1):
        for r in range(1, (int(bound)-2*d*h)//2+1, 2):
            table.append((policy(d, h, r)[0], h, r))
    best, u, v = min(table)
    ties = [(h, r) for cost, h, r in table if cost == best]
    print(f"d={d} guess={1 << d} floor_limit={int(bound)} tested={len(table)} "
          f"all_minimizers={ties}")
    fixed = ceil_log7(2*d*(1+ceil_log7(d))), 2*d+1
    choices = [(2, 3), fixed, (u, v)]
    for h, r in dict.fromkeys(choices):
        retry, once, fee, a, rg, ab, accept, wrong = policy(d, h, r)
        print(f"  h={h} r={r} fee={fee} pair={a} reject_good={rg} accept_bad={ab}")
        print(f"    accept={accept} wrong_accept={wrong} attempts={1/accept}")
        print(f"    paid_reads={fee/accept} mistake={wrong/accept} "
              f"restart={retry} once={once}")
    return sorted(set(choices) | {(h, r) for _, h, r in table})


def rows_four(choices):
    rows, delta, threshold = previous.matrix(4, 32)
    assert len(rows) == 512 and threshold == 8260
    print("Released row bytes SHA256", sha256(b"".join(rows)).hexdigest())
    # Group paths by actual probe replies and number of matching address
    # estimates. Weight each group using the solved hitting probabilities.
    patterns = {}
    for idx, row in enumerate(rows):
        i, j, b = idx//32, (idx//2) % 16, idx % 2
        assert len(row) == 16520 and delta[idx] == 32*(2*b-1)
        fields = [sum(row[8*g+2*k] << k for k in range(4)) for g in range(17)]
        assert fields[0] == i
        counts = defaultdict(int)
        for u, v in product(range(16), repeat=2):
            assert fields[u+1] == (j if u == i else 0)
            misses = (u ^ fields[0]).bit_count() + (v ^ fields[u+1]).bit_count()
            pos = 136 + 64*(16*u+v)
            pair = tuple(row[pos:pos+2])
            assert pair == ((b, b) if (u, v) == (i, j) else (0, 1))
            counts[misses, pair] += 1
        if b in patterns:
            assert counts == patterns[b]
        patterns[b] = counts
    for b, counts in patterns.items():
        for h, r in choices:
            p, length = walk(h)
            e = error(r)
            probs = [F(0), F(0), F(0)]  # correct, incorrect, restart
            for (misses, pair), count in counts.items():
                weight = count*p**misses*(1-p)**(8-misses)
                for x, y in product(range(2), repeat=2):
                    flips = (x != pair[0]) + (y != pair[1])
                    probs[2 if x != y else x ^ b] += weight*e**flips*(1-e)**(2-flips)
            good, bad, again = probs
            assert sum(probs) == 1
            retry, once, fee, _, _, _, accept, wrong = policy(4, h, r)
            assert 8*length + 2*r == fee and 1-again == accept and bad == wrong
            assert fee+32*bad+again*retry == retry and fee+32*(bad+again/2) == once
    print("All 512 rows and 256 address estimates per row verified for", len(choices), "settings")


def public_case():
    # Independently sum the six raw validation flips and the two-read
    # excursion from zero. Compare with the posted arithmetic check.
    weights = defaultdict(int)
    for bits in product(range(2), repeat=6):
        x, y = int(sum(bits[:3]) >= 2), int(sum(bits[3:]) >= 2)
        weights[x, y] += 7**(6-sum(bits))
    assert sum(weights.values()) == 8**6
    correct = F(49, 50)**8
    accept = (correct*(weights[0, 0]+weights[1, 1]) +
              (1-correct)*(weights[1, 0]+weights[0, 1])) / 8**6
    wrong = (correct*weights[1, 1]+(1-correct)*weights[1, 0]) / 8**6
    assert accept == (60146*correct + 5390*(1-correct))/65536
    assert wrong == (121*correct + 2695*(1-correct))/65536
    total = (8*F(2*64, 50)+6+32*wrong)/accept
    assert total == policy(4, 2, 3)[0] and total > 16
    assert round(total*10000) == 337004
    print("Public case agrees", total, "above guess 16")


def controls():
    names = []
    with open("control_results.txt", encoding="utf8") as stream:
        for line in stream:
            if line.startswith("d="):
                d = int(line.split()[0][2:])
            elif line.startswith("  "):
                name, *_, cost0, cost1 = line.split()
                worst = max(F(s.split("=")[1]) for s in (cost0, cost1))
                names.append((d, name))
                print(f"control d={d} {name} worst={worst}")
    assert names == [(4, a) for a in ("single", "paired", "overlap", "even", "full")] + [
        (8, "single"), (8, "paired")]


def proposals():
    # Tiny deterministic tree, including repeats, early stopping,
    # constant reads and dependence on past answers. Enumerate the prior.
    k, horizon = 8, 7
    t, ell, v, z, c = 1, 6, 1, 1, 2
    assert z+v+ell*t <= k*t and c <= 7**v and c*7**(t*ell) <= (7**t+1)**ell

    def visit(history, path, weights):
        step = len(path)
        if step == horizon or (step >= 3 and history % 11 == 2):
            return 0, 0, 0
        counts = [[0, 0] for _ in range(k+1)]
        for i, outcome in path:
            counts[i][outcome] += 1
        total = 7**counts[k][0]
        for a, b in counts[:k]:
            total *= 7**a+7**b
        assert total == sum(weights)
        candidate = max(range(1 << k), key=weights.__getitem__) ^ (history % 4)
        evidence = sum(1 if (candidate >> i) & 1 == y else -1
                       for i, y in path if i < k)
        low = evidence <= z
        award = weights[candidate]*low
        assert c*award <= total
        score = award * 8**(horizon-step)
        nodes, lows = 1, int(low)
        index = (step*3+history) % (k+1)
        for y in range(2):
            nxt = [w*(7 if (x >> index) & 1 == y else 1) for x, w in enumerate(weights)]
            a, m, n = visit(history*2+y, path+[(index, y)], nxt)
            score, nodes, lows = score+a, nodes+m, lows+n
        assert c*score <= (horizon-step)*8**(horizon-step)*total
        return score, nodes, lows

    score, nodes, lows = visit(0, [], [1]*(1 << k))
    assert 0 < lows < nodes < 2**horizon-1
    print(f"Adaptive check nodes={nodes} low={lows} "
          f"expected_low_correct={F(score, 8**horizon * 2**k)}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    rows_four(rank(4))
    rank(8)
    public_case()
    controls()
    proposals()

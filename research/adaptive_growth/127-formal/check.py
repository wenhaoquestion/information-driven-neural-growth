"""Rational replay of paid validation and two hard limits on batches."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import comb, isqrt
from pathlib import Path

import previous


@lru_cache(None)
def flip(r):
    assert r > 0 and r % 2
    return F(sum(comb(r, j)*7**(r-j) for j in range(r//2+1, r+1)), 8**r)


def ball(d, k):
    return sum(comb(d, t) for t in range(k+1))


@lru_cache(None)
def mass(d, k, p):
    return sum(comb(d, t)*p**t*(1-p)**(d-t) for t in range(k+1))


def bill(d, h, r, k):
    # k=None means a fresh three-batch fallback.
    R = 2*d+1
    p, e, q = map(flip, (h, r, R))
    a, g = (1-p)**d, (1-q)**d
    split = 2*e*(1-e)
    false_reject = a*a*split
    false_accept = (1-a*a)*split
    wrong = a*a*e*e + false_accept/2
    reject = false_reject + (1-a*a)*(1-split)
    if k is None:
        correct = reject*g*g
        extra = R*R
    else:
        # Joint probabilities of rejection and center at distance
        # zero or at distance one through k from the truth.
        center = false_reject + a*(1-a)*(1-split)
        inside = (mass(d, k, p)-a)*(1-split)
        outside = 1-mass(d, k, q)
        correct = g*(g*(center+inside) + outside*center)
        extra = (d*(1+ball(d, k))+1)*R
    assert 0 <= correct <= reject <= 1-wrong
    fees = 2*d*h + 2*r + reject*extra
    err0 = wrong + reject*q
    err1 = wrong + correct*q + (reject-correct)*(1-q)
    assert err0 <= err1 <= 1
    return dict(reject=reject, reject_good=false_reject, accept_bad=false_accept,
                early_wrong=wrong, fallback_fee=extra, fallback_hit=correct,
                fees=fees, err0=err0, err1=err1, b0=fees+(2 << d)*err0,
                b1=fees+(2 << d)*err1)


def fresh(d):
    R = 2*d+1
    q = flip(R)
    both = (1-q)**(2*d)
    return R*R+(2 << d)*q, R*R+(2 << d)*(both*q+(1-both)*(1-q))


def settings(d):
    # The finite examples are powers of two, so no rounded logs enter.
    log = d.bit_length()-1
    assert 2**log == d
    k = isqrt((d-1)//log)+1
    h5 = isqrt(64*d*log-1)+1
    h5 += 1-h5 % 2
    R = 2*d+1
    print(f"d={d} guess={1 << d} fresh_b0={fresh(d)[0]} fresh_b1={fresh(d)[1]}")
    tested = set()
    for batches, radii, displayed in [
        (6, [None], (4*log+1, R, None)), (5, range(1, d+1), (h5, R, k))
    ]:
        menu = {s: bill(d, *s)["b1"] for s in
                product(range(1, R+1, 2), range(1, R+1, 2), radii)}
        best = min(menu.values())
        ties = sorted(s for s, val in menu.items() if val == best)
        print(f"  batches={batches} tested={len(menu)} all_minimizers={ties}")
        tested.update(menu)
        tested.add(displayed)
        for tag, s in [("fixed", (3, 3, displayed[2])), ("order", displayed), ("best", ties[0])]:
            out = bill(d, *s)
            print(f"    {tag} h={s[0]} r={s[1]} k={s[2]}")
            for keys in [("reject", "reject_good", "accept_bad", "early_wrong"),
                         ("fallback_fee", "fallback_hit", "fees"), ("err0", "err1", "b0", "b1")]:
                print("      " + " ".join(f"{key}={out[key]}" for key in keys))
    return tested


def word_weights(x, d, r):
    # Integer numerators over 8^(rd) using a raw binomial tail per bit.
    good = sum(comb(r, t)*7**(r-t) for t in range(r//2+1))
    bad = 8**r-good
    return [bad**t * good**(d-t) for t in ((x ^ y).bit_count() for y in range(1 << d))]


def four(tested):
    # Compute each fallback from fresh read distributions on actual row
    # bytes. Unused estimates integrate to probability one but are paid.
    rows, delta, threshold = previous.matrix(4, 32)
    assert threshold == 8260 and len(rows) == 512
    print("Released row bytes SHA256", sha256(b"".join(rows)).hexdigest())
    R = 9
    table = [word_weights(x, 4, R) for x in range(16)]
    den = 8**(4*R)
    post = [word_weights(x, 1, R)[1] for x in range(2)]
    radius = [None, 1, 2, 3, 4]
    signatures = {}
    for idx, row in enumerate(rows):
        i, j, b = idx//32, idx//2 % 16, idx % 2
        assert len(row) == 16520 and delta[idx] == 32*(2*b-1)
        addr = [sum(row[8*g+2*t] << t for t in range(4)) for g in range(17)]
        assert addr[0] == i
        first = []
        initial = []
        for u in range(16):
            assert addr[1+u] == (j if i == u else 0)
            inner = 0
            counts = Counter()
            for v in range(16):
                p = 136+64*(16*u+v)
                pair = tuple(row[p:p+2])
                assert pair == ((b, b) if (i, j) == (u, v) else (0, 1))
                misses = (addr[0] ^ u).bit_count() + (addr[1+u] ^ v).bit_count()
                counts[misses, pair] += 1
                inner += table[addr[1+u]][v] * post[pair[0]]
            first.append(inner)
            initial.append(tuple(sorted(counts.items())))
        sig = Counter()
        for u in range(16):
            outputs = []
            for k in radius:
                blocks = [z for z in range(16) if k is None or (u ^ z).bit_count() <= k]
                if k is not None:
                    assert len(blocks) == ball(4, k)
                outputs.append(sum(table[addr[0]][z]*first[z if z in blocks else u]
                                   for z in range(16)))
            sig[initial[u], tuple(outputs)] += 1
        assert signatures.setdefault(b, sig) == sig
    # For every distinct row signature sum the four validation results
    # and the actual probability of decision one on rejection.
    for b, sig in signatures.items():
        for h, r, k in tested:
            a = word_weights(0, 1, h)
            m = [word_weights(x, 1, r) for x in range(2)]
            base = 8**(8*h+2*r)
            last = den**2 * 8**R
            wrong = rejects = total = 0
            for (counts, outputs), copies in sig.items():
                out = outputs[radius.index(k)]
                for (t, pair), num in counts:
                    w = copies*num*a[0]**(8-t)*a[1]**t
                    for x, y in product(range(2), repeat=2):
                        prob = w*m[pair[0]][x]*m[pair[1]][y]
                        total += prob
                        if x == y:
                            wrong += prob*last*(x != b)
                        else:
                            rejects += prob
                            wrong += prob*(out if b == 0 else last-out)
            assert total == base
            widths = [4*h, 4*h, 2*r]
            tail = [36, 36, 9] if k is None else [36*(1+ball(4, k)), 9]
            fee = sum(widths) + F(rejects, base)*sum(tail)
            res = bill(4, h, r, k)
            assert F(rejects, base) == res["reject"] and fee == res["fees"]
            assert fee+32*F(wrong, base*last) == res[f"b{b}"]
    print("Depth four verified all 512 rows, 256 initial estimates and", len(tested), "settings")

def comparisons():
    # Extract the existing exact fractions after verifying both reruns.
    seq = Path("seq_results.txt").read_text(encoding="utf8").splitlines()
    assert sum(line.startswith("control ") for line in seq) == 7
    for line in seq:
        if line.startswith("d="):
            d = int(line.split()[0][2:])
            ties = line.split("all_minimizers=")[1]
        elif line.startswith("  h="):
            h, r = (int(s.split("=")[1]) for s in line.split()[:2])
        elif " restart=" in line and str((h, r)) in ties:
            print(f"sequential d={d} h={h} r={r} restart={line.split('restart=')[1].split()[0]}")
        elif line.startswith("control "):
            print(line)


def public_case():
    x = bill(4, 3, 3, None)
    assert x["b1"] > x["b0"] > 16
    exact = [round(x[key]*10**6) for key in ("reject", "fees", "b1")]
    assert exact == [329778, 56711985, 57376337]
    print("Public check in millionths, rejection, fees and worst bill", *exact)


def layers():
    # Exhaust all 2^7 transcripts in a fixed example of the likelihood
    # comparison. The near layer pays fourth fees, the farther layer
    # can still lose named blocks in the fourth list.
    d, i, X = 10, 17, 1
    # Five first/second reads, followed by two in the inactive experiment.
    # Entries (position, owner), using None for an outer bit's owner.
    reads = [(1, None), (3, None), (9, i), (1, None), (0, 90), (7, None), (9, i)]
    def idle(u):
        return tuple((u >> t) & 1 if v is None else 0 for t, v in reads)
    ref = list(idle(i))
    ref[2] = 1  # active one-hot bit in batch two
    def weight(x, y):
        return 7**sum(a == b for a, b in zip(x, y))
    owners = {v or 0 for _, v in reads}
    for k in [2, 4]:
        ids = [u for u in range(1 << d) if (i ^ u).bit_count() == k]
        assert len(ids) == comb(d, k)
        for bit in range(d):
            assert d*sum(((i ^ u) >> bit) & 1 for u in ids) == k*len(ids)
        for y in product(range(2), repeat=len(reads)):
            extra = 0 if k == 2 else 11 + 3*y[2]
            assert 4*(len(reads)+extra) <= len(ids)
            seen = owners | set(ids[:extra])
            untouched = [u for u in ids if u not in seen]
            moves = {u: sum(a != b for a, b in zip(idle(i), idle(u))) for u in ids}
            assert sum(moves.values()) <= k*X*len(ids)
            kept = [u for u in untouched if moves[u] <= 4*k*X]
            assert 2*len(kept) >= len(ids)
            # Also test with the actual damage and largest retained shift.
            power = 1+max(moves[u] for u in kept)
            assert power <= 2*X+4*k*X
            mass = sum(weight(idle(u), y) for u in untouched)
            assert weight(ref, y)*len(ids) <= 2*7**power*mass
    print("All 128 histories on layers of sizes 45 and 210 passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    four(settings(4))
    settings(8)
    comparisons()
    public_case()
    layers()

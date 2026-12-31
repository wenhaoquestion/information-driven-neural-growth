"""Exact cap comparisons and independent raw-reply checks via verify.sh."""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb

import batch_check
import previous
import seq_check


def majority(r):
    assert r > 0 and r % 2
    return F(sum(comb(r, i)*7**(r-i) for i in range(r//2+1, r+1)), 8**r)


def validation(d, p, r):
    pair, e = (1-p)**(2*d), majority(r)
    split = 2*e*(1-e)
    reject_good = pair*split
    accept_bad = (1-pair)*split
    return reject_good+(1-pair)*(1-split), pair*e*e+accept_bad/2


def six(d, h, r, t, cap):
    # t=0 guesses fairly upon rejection. Positive t buys fresh address
    # bits then the first tag-zero orientation at the new pair.
    R = 2*d+1
    first = [d*h, d*h, 2*r]
    last = [d*t, d*t, R] if t else []
    assert len(first+last) <= 6 and sum(first+last) == cap
    reject, wrong = validation(d, majority(h), r)
    assert 0 < reject < 1 and 0 <= wrong <= 1-reject
    fee = sum(first) + reject*sum(last)
    if t:
        q, both = majority(R), (1-majority(t))**(2*d)
        tail = q, both*q + (1-both)*(1-q)
    else:
        tail = (F(1, 2),)*2
    e0, e1 = (wrong+reject*v for v in tail)
    assert e0 <= e1 and fee <= cap
    return reject, wrong, fee, e0, e1


def renew(d, h, r, cap):
    # Numerators with denominator 8^length. At lead 2 an address bit
    # needs a geometric number of two-read trials. At lead 1 one read
    # always suffices. The winning sign is independent of duration.
    assert h in (1, 2)
    reject, wrong = validation(d, F(1, 1+7**h), r)
    attempts = []
    for f in range(1 if h == 1 else cap//2+1):
        length = 2*d*h + 2*r + 2*f
        if length > cap:
            break
        weight = 8**length if h == 1 else comb(2*d+f-1, f)*50**(2*d)*14**f*8**(2*r)
        again, bad = weight*reject, weight*wrong
        assert again.denominator == bad.denominator == 1
        attempts.append((length, weight-int(again), int(bad), int(again)))
    reach = [1]+[0]*cap
    finish = [0]*(cap+1)
    errors = [0]*(cap+1)
    for start in range(cap+1):
        if not reach[start]:
            continue
        for length, accept, bad, again in attempts:
            end = start+length
            if end > cap:
                break
            finish[end] += reach[start]*accept
            errors[end] += reach[start]*bad
            reach[end] += reach[start]*again
    return finish, errors


def raw_dp(d, h, r, cap, b):
    # Independent one-read recursion. State comprises bit position,
    # current oriented lead, pair correctness so far and validation
    # counts (first ones, second ones, total validation reads).
    reset = (0, 0, True, 0, 0, 0)
    alive = Counter({reset: 1})
    finish = [0]*(cap+1)
    errors = [0]*(cap+1)
    for t in range(1, cap+1):
        nxt = Counter()
        for (pos, lead, ok, x, y, v), w in alive.items():
            for noise, count in [(0, 7*w), (1, w)]:
                if pos < 2*d:
                    z = lead + 1-2*noise
                    if abs(z) == h:
                        nxt[pos+1, 0, ok and z > 0, 0, 0, 0] += count
                    else:
                        nxt[pos, z, ok, 0, 0, 0] += count
                else:
                    label = b if ok else int(v >= r)
                    reply = label ^ noise
                    i, j = x+reply*(v < r), y+reply*(v >= r)
                    if v+1 < 2*r:
                        nxt[pos, 0, ok, i, j, v+1] += count
                    elif (i > r//2) == (j > r//2):
                        finish[t] += count
                        errors[t] += count*((i > r//2) != b)
                    else:
                        nxt[reset] += count
        assert 8*sum(alive.values()) == sum(nxt.values()) + finish[t]
        alive = nxt
    return finish, errors


def sequential(d, h, r, cap):
    finish, errors = renew(d, h, r, cap)
    for b in (0, 1):
        assert (finish, errors) == raw_dp(d, h, r, cap, b)
    mass = 8**cap
    stopped, bad, costs = 0, 0, 0
    for t, (a, w) in enumerate(zip(finish, errors)):
        assert 0 <= w <= a
        scale = 8**(cap-t)
        stopped += a*scale
        bad += w*scale
        costs += t*a*scale
    # Full price on every unfinished path, including a rejection on the
    # final read. Acceptances at t=cap have already been included.
    fallback = mass-stopped
    assert 0 < fallback <= mass
    fees = F(costs+cap*fallback, mass)
    err = F(2*bad+fallback, 2*mass)
    assert fees <= cap and err <= 1
    return F(fallback, mass), F(finish[cap], mass), fees, err


def menu(d):
    assert d in (4, 8)
    R = 2*d+1
    return [((3, 3) if d == 4 else (7, 7)), (4*(d.bit_length()-1)+1, R)]


def compare(d):
    M, R = 2 << d, 2*d+1
    seq = [(2, 3), (1, 1) if d == 4 else (2, 5)]
    print(f"d={d} guess={M//2} reliable_three={batch_check.fresh(d)[1]}")
    for h, r in seq:
        print(f"  unlimited h={h} r={r} bill={seq_check.policy(d, h, r)[0]}")
    for h, r in menu(d):
        P = 2*d*h+2*r
        for t, cap in [(0, P), (3, P+6*d+R), (R, P+R**2)]:
            reject, wrong, fee, e0, e1 = six(d, h, r, t, cap)
            scores = {"six": fee+M*e1, "guess": F(M//2)}
            if t == R:
                original = batch_check.bill(d, h, r, None)
                assert scores["six"] == original["b1"] and fee+M*e0 == original["b0"]
            print(f"  six h={h} r={r} t={t} K={cap} reject={reject} wrong_accept={wrong}")
            print(f"    fees={fee} error0={e0} error1={e1} bill={scores['six']}")
            for lead, copies in seq:
                forced, exact, paid, err = sequential(d, lead, copies, cap)
                name = f"walk({lead},{copies})"
                scores[name] = paid+M*err
                print(f"    {name} forced={forced} agreement_at_cap={exact}")
                print(f"      fees={paid} error={err} bill={scores[name]}")
            print("    winners", [key for key in scores if scores[key] == min(scores.values())])
    if d == 4:
        forced, exact, fee, err = sequential(4, 2, 3, 30)
        assert exact > 0
        values = [round(x*10**8) for x in (forced, fee, fee+32*err)]
        assert values == [28632844, 2692901345, 3173222469]
        print("Public check in hundred-millionths", *values)

def rows_four(rows):
    # Check all possible initial estimates on every original row.
    # An off-target pair must always read (0,1) even if a wrong block
    # generated the inner estimate from noisy zeros.
    hist = {}
    for index, row in enumerate(rows):
        i, j, b = index//32, index//2 % 16, index % 2
        words = [sum(row[8*g+2*t] << t for t in range(4)) for g in range(17)]
        assert words[0] == i
        freq = Counter()
        for u, v in product(range(16), repeat=2):
            assert words[1+u] == (j if u == i else 0)
            mismatch = (u ^ words[0]).bit_count()+(v ^ words[1+u]).bit_count()
            index0 = 136+64*(16*u+v)
            a, c = row[index0:index0+2]
            assert (a, c) == ((b, b) if (u, v) == (i, j) else (0, 1))
            freq[mismatch, a, c] += 1
        assert hist.setdefault(b, freq) == freq
    for b in (0, 1):
        def estimate(p, r):
            e = majority(r)
            rej = wrong = final = F(0)
            for (m, a, c), count in hist[b].items():
                w = count*p**m*(1-p)**(8-m)
                final += w*(e if a == b else 1-e)
                for x, y in product(range(2), repeat=2):
                    flips = (x != a)+(y != c)
                    prob = w*e**flips*(1-e)**(2-flips)
                    if x != y:
                        rej += prob
                    elif x != b:
                        wrong += prob
            return rej, wrong, final
        for h, r in menu(4):
            P = 8*h+2*r
            rej, bad, _ = estimate(majority(h), r)
            for t, cap in [(0, P), (3, P+33), (9, P+81)]:
                err = estimate(majority(t), 9)[2] if t else F(1, 2)
                out = six(4, h, r, t, cap)
                assert P*(1-rej)+cap*rej == out[2] and bad+rej*err == out[3+b]
        for h, r in [(1, 1), (2, 3)]:
            p = F(1, 1+7**h)
            assert estimate(p, r)[:2] == validation(4, p, r)
    print("All 512 rows and all 256 estimate pairs per row passed")


def reference(rows):
    # Four outer singleton addresses and one high inner singleton at d=4.
    sites = [(1 << a, 0) for a in range(4)]+[(0, 8)]
    m = len(sites)
    selected = [[rows[32*i+2*j+b] for i, j in sites] for b in (0, 1)]
    for q in range(16520):
        changed = {z for z in range(m) for b in (0, 1) if selected[b][z][q] != q % 2}
        assert len(changed) <= 1
    cap, h = 12, 2
    assert h == cap//m
    refsum = error = 0
    # History-dependent policy with a possible early stop padded by
    # ignored queries. Evaluate every raw reply string.
    for replies in product(range(2), repeat=cap):
        ask = []
        state = 0
        act = None
        for step, answer in enumerate(replies):
            i, j = sites[state % m]
            choices = [2*(state % 4), 14, 136+64*(16*i+j)+2*(state % 32)]
            query = choices[step % 3]+(state % 2) if act is None else 0
            ask.append(query)
            state = 2*state+answer
            if act is None and step > 4 and state % 7 == 0:
                act = state % 2
        if act is None:
            act = state % 2
        w = 7**sum(q % 2 == y for q, y in zip(ask, replies))
        e = sum(7**sum(row[q] == y for q, y in zip(ask, replies))
                for row in selected[1-act])
        assert (7+6*h)*m*w <= 7**(h+1)*e+6*cap*w
        refsum += w
        error += e
    assert refsum == 8**cap
    err = F(error, 2*m*refsum)
    floor = F((7+6*h)*m-6*cap, 2*m*7**(h+1))
    assert err >= floor
    print(f"Column check 16520, sites={m} leaves={2**cap} error={err} floor={floor}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    rows, delta, threshold = previous.matrix(4, 32)
    assert threshold == 8260 and delta == [-32, 32]*256
    print("Released row bytes SHA256", sha256(b"".join(rows)).hexdigest())
    rows_four(rows)
    reference(rows)
    compare(4)
    compare(8)

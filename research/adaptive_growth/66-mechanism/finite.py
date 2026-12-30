"""Conditional order statistics with exact integer binomial powers."""
from collections import defaultdict
import csv
from fractions import Fraction as F
import sys

from plans import ALL, MENU, MID, OUT, PREMIUM, average_bill, read

Q = 10**20
EPS = F(1, 10**14)
BATCHES = (*range(1, 65), 512, 4096)


def laws(group):
    """Value masses for Lemmas 1 and 2 of #61, conditional on a regime."""
    distributions = [defaultdict(int) for _ in range(2)]
    base = 0
    for i in group:
        j = min(i, 100-i)
        row = {a.code: a.fixed for a in MENU[j]}
        one = min(row['1'], row['11'])
        two = min(row['2'], row['22'])
        base += one
        t = F(700+11*j, 2500)
        p = one-two
        h = max(p, (one-row['21'])/t)
        l = (p-t*h)/(1-t)
        assert min(h, l) > 0 and h < 1
        # Feasible policy reads mandatory items first and visits the
        # optional ones until K observed alternatives beat the next index.
        if row['11'] < row['1']:
            zh = (row['11']-row['21'])/t
            zl = (row['11']-row['12'])/(1-t)
        elif h > p:
            zh, zl = h, (row['11']-row['12'])/(1-t)
        else:
            zh = zl = row['1']-row['2']
        assert 0 < zh <= h and 0 < zl <= l
        for d, a, b in zip(distributions, (h, zh), (l, zl)):
            d[round(Q*a)] += 700+11*j
            d[round(Q*b)] += 1800-11*j
    return base/len(group), distributions


def profile(dist, n):
    # For rank j the mean value is the sum over adjacent level gaps
    # times Pr[Bin(n, cumulative mass) >= j]. Work with common denominator
    # D**n up to a cut, checking that all additional ranks cost more.
    d = sum(dist.values())
    total = d**n
    cut = min(n, n//4 + 8)
    ranks = [0]*cut
    levels = sorted(dist, reverse=True)+[0]
    a = 0
    for v, w in zip(levels, levels[1:]):
        a += dist[v]
        b = d-a
        term = b**n
        tail = total
        for j in range(cut):
            tail -= term
            ranks[j] += (v-w)*tail
            if b and term:
                term = term*a*(n-j)//(b*(j+1))
    # Round each rank expectation down by less than 1/Q.
    savings = [value//total for value in ranks]
    assert cut == n or savings[-1] < Q//5-10**7
    assert all(a >= b for a, b in zip(savings, savings[1:]))
    return savings


def optimum(ranks, weight=1):
    k = sum(x > Q*weight//5 for x in ranks)
    assert min(abs(x-Q*weight//5) for x in ranks) > 10**5
    saving = F(sum(ranks[:k])-k*Q*weight//5, Q*weight)
    return k, saving


def bracket(n, inputs):
    base = inputs[ALL][0]-average_bill(ALL)
    assert base == (inputs[MID][0]+2*inputs[OUT][0])/3-average_bill(ALL)
    rec = dict(n=n)
    for idx, side in enumerate(('lower', 'upper')):
        u, v, w = [profile(inputs[g][1][idx], n) for g in (MID, OUT, ALL)]
        kc, sc = optimum([a+2*b for a, b in zip(u, v)], 3)
        km, sm = optimum(u)
        ko, so = optimum(v)
        ki, si = optimum(w)
        for label, gain, key in [('common', sc, str(kc)), ('independent', si, str(ki)),
                                 ('disclosed', (sm+2*so)/3, f'{km}/{ko}')]:
            rec[label+'_'+side] = base-gain/n
            rec[label+'_'+side+'_k'] = key
    for label in ('common', 'independent', 'disclosed'):
        lo, hi = rec[label+'_lower'], rec[label+'_upper']
        assert lo <= hi+EPS and lo > 0
        rec[label+'_winner'] = ('late' if lo-EPS > PREMIUM else
                                'pool' if hi+EPS < PREMIUM else 'open')
    return rec


if __name__ == '__main__':
    old = read('54-mechanism/refined.csv',
               'eb70aad4ad40dd93340f3fb7de9bc682dd97ee726b39252512a6b1d2b038fa5a')
    old = {int(row['n']): row for row in csv.DictReader(old.splitlines())}
    inputs = {g: laws(g) for g in (MID, OUT, ALL)}
    for n in BATCHES:
        rec = bracket(n, inputs)
        for side in ('lower', 'upper'):
            assert abs(rec['independent_'+side]-F(old[n][side])) < EPS
        if n == 1:
            writer = csv.DictWriter(sys.stdout, fieldnames=rec, lineterminator='\n')
            writer.writeheader()
        writer.writerow({k: f'{float(v):.15f}' if isinstance(v, F) else v
                         for k, v in rec.items()})

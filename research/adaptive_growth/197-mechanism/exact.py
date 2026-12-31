"""Rational audit of the decimal receipts, separate from array aggregation."""
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

PAST = Path('../185-mechanism')
half = F(1, 2)
prior = json.loads((PAST/'bills.json').read_text(), parse_float=F)
out = json.loads(Path('bills.json').read_text(), parse_float=F)
codes = [(F(a, 5), F(b, 5)) for a in (1, 3, 5) for b in range(-a, a+1, 2)]


def near(a, b):
    assert abs(a-b) < F(1, 10**12)


def archive():
    s, g, p = [prior['shared'][k] for k in ('Score', 'Sign', 'Pair')]
    a, b = s[0]-g[1], s[1]-g[0]
    c, d = g[0]-p[1], g[1]-p[0]
    lo, hi = a/(a+d), b/(b+c)
    print('archived differences', *(float(x*10**6) for x in (a, b, c, d)))
    print('archived retained fraction', round(float(lo), 9), round(float(hi), 9))
    assert F('.43') < lo < hi < F('.97')


def fixed():
    rates = (0, half, F(3, 4), 1)
    costs = {}
    with open('fixed.csv') as f:
        for row in csv.DictReader(f):
            i, k = int(row['score']), int(row['code'])
            p, name = F(i, 100), row['kind']
            a, b = codes[k]
            P, Q, U, V = (F(row[key]) for key in 'PQUV')
            pos, neg = (F(row[key]) for key in ('new_pos', 'new_neg'))
            near(F(row['design']), (p+P/(P+Q))/2)
            bill = costs.setdefault((name, i), [F('6.605')+F(row['ask'])/50]*4)
            old = (P+Q)*(a*a+b*b)-2*a*(U+V)-2*b*(U-V)
            for j, r in enumerate(rates):
                # Direct joint masses for (old sign, new sign).
                pp, pn = P*(r+(1-r)*p), P*(1-r)*(1-p)
                np, nn = Q*(1-r)*p, Q*(r+(1-r)*(1-p))
                bill[j] += old+(pp+np)*pos+(pn+nn)*neg
    for name in ('Pair', 'Score', 'Sign'):
        b = [sum(costs[name, max(i, 100-i)][j] for i in range(1, 100))/99 for j in range(4)]
        assert 2*b[2] == b[1]+b[3] and b[0] > b[1] > b[3]
        for x, y in zip((b[0], b[1], b[3]), out['fixed'][name]['at_0_half_1']):
            near(x, y)
        near(b[1]+F('0.0000002'), out['robust']['bills'][name][1])
        print(name, 'fixed at 0, 1/2, 3/4, 1', *(round(float(v), 10) for v in b))
    return costs


def bound(costs):
    prices = {}
    with open('fine.csv') as f:
        for r in csv.reader(f):
            if r[0] == 'p':
                continue
            i, q = map(int, r[:2])
            z = F('6.604999')+F(q, 50)+F(r[5])
            penalties = list(map(F, r[6:]))
            for j in {i, 100-i}:
                for m, n in product(range(4), repeat=2):
                    # m is used for positive products at original score j.
                    a, b = m, n
                    if j < 50:
                        a, b = [1, 0, 2, 3][n], [1, 0, 2, 3][m]
                    prices[j, q, m, n] = z-sum(penalties[12*(a if y > 0 else b)+k]
                                                  for k, (_, y) in enumerate(codes))
                prices[j, q, 4, 4] = z-sum(penalties[48:])
    def entry(i, m, n):
        return min(prices[i, q, m, n] for q in [0, 1])
    panel = out['robust']
    for m, n in product(range(4), repeat=2):
        near(sum(entry(i, m, n) for i in range(1, 100))/99, panel['Sign_families'][m][n])
    score = [min(entry(i, m, m) for m in range(4)) for i in range(1, 100)]
    near(sum(score)/99, panel['bills']['Score'][0])
    near(sum(entry(i, 4, 4) for i in range(1, 100))/99, panel['bills']['Pair'][0])
    win = {i: v-costs['Pair', max(i, 100-i)][1]-F('0.0000002') for i, v in enumerate(score, 1)}
    assert [i for i in win if win[i] > 0] == list(range(26, 75))
    near(sum(max(0, x) for x in win.values())/99, panel['nested_Score_minus_Pair_lower'])
    print('all 16 common family bounds and both unrestricted bounds agree')
    print('strict per-score certificates 26 through 74, including', round(float(win[50]*10**6), 5),
          'millionths at score 50')


if __name__ == '__main__':
    archive()
    bound(fixed())

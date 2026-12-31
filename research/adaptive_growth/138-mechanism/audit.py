"""Literal joint plans from the independent quadrature, using integer units."""
import csv
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from policy import GRID, first, second, commit

ROOT = Path(__file__).resolve().parent
# One unit of bill. All tabulated losses, route charges and both copy squares
# become integers, then all branch weights use the denominator 10,000.
U = 18*10**13
ASK, WIRE, EXTRA = U//50, U//1000, 201*U//1000
CODES = list(product(GRID,repeat=2))
MODES = ('Single','Share','Late')


def risk_rows(order):
    with (ROOT/'risks.csv').open() as stream:
        rows = {}
        for row in csv.DictReader(stream):
            values = [F(row[f'{a}_{order}'])*U for a in ('plus','minus','pair')]
            assert all(v.denominator==1 for v in values)
            rows[F(row['prior'])] = tuple(map(int,values))
        assert len(rows)==293
        return rows


def actions(mode, old, risks):
    """Ordered by tie preference. Each tuple is bill, prediction, physical route."""
    pos, neg, pair = risks
    out = [(pos+WIRE,pos,'+'), (neg+WIRE,neg,'-')]
    if mode != 'Single':
        for dest,source,sign in product((0,1),(0,1),(1,-1)):
            t = sign*old[source]
            loss = (pair+2*U+t*t*U)/2
            assert loss.denominator==1
            out.append((int(loss)+WIRE,int(loss), (dest,source,sign)))
    if mode == 'Late':
        # Include idle purchases, even buying before taking a copy.
        out.extend([(bill+EXTRA,loss,('idle',tag)) for bill,loss,tag in out])
        out.append((pair+EXTRA,pair,'P'))
    assert len(out)=={'Single':2, 'Share':10, 'Late':21}[mode]
    return out


def views(i):
    yield 10000, F(i,100)
    for rate in (72,28):
        right = (100-i)*(100-rate)
        yield i*rate+right, F(i*rate,i*rate+right)


def best(mode, code, i, rows):
    (_,r), (w,s), (v,t) = views(i)
    direct, plus, minus = [actions(mode,code,rows[p]) for p in (r,s,t)]
    # Enumerate all reply combinations, with the joint bill first.
    unasked = [(x[0]*10000,0,j,0) for j,x in enumerate(direct)]
    asked = [(10000*ASK+w*x[0]+v*y[0],1,j,k)
             for j,x in enumerate(plus) for k,y in enumerate(minus)]
    cost, ask, j, k = min(unasked+asked)
    branches = [(w,plus[j],'+'), (v,minus[k],'-')] if ask else [(10000,direct[j],None)]
    menu = second(mode,code,i)
    assert len(menu)==1+ask
    service, buys = 0,0
    for weight,(_,loss,tag),reply in branches:
        assert commit(menu,i,reply)==tag, (mode,code,i,reply,tag)
        service += weight*loss
        buys += weight*(tag=='P')
    assert cost == service+ask*10000*ASK+buys*EXTRA+(10000-buys)*WIRE
    return cost,service,ask,buys


def inside(value, bounds):
    assert F(bounds[0])<=value<=F(bounds[1]), (float(value),bounds)


def verify(order, report):
    rows = risk_rows(order)
    base, old, oldasks = 604*U//1000, 0, 0
    denom = 10000*99*U
    for i in range(1,100):
        (_,r), (w,s), (v,t) = views(i)
        no = 10000*rows[r][2]
        yes = w*rows[s][2]+v*rows[t][2]
        ask = 2*yes+10000*ASK < 2*no
        assert len(first(i))==1+ask
        old += yes if ask else no
        oldasks += ask
    totals = {}
    for mode in MODES:
        results = [[best(mode,c,i,rows) for i in range(1,100)] for c in CODES]
        assert all(line==results[0] for line in results)
        cost,loss,asks,buys = map(sum,zip(*results[0]))
        data = report[mode]
        assert F(oldasks,99)==F(data['rates']['clue_one'])
        assert F(asks,99)==F(data['rates']['clue_two'])
        assert F(buys,990000)==F(data['rates']['purchase'])
        assert 1-F(buys,990000)==F(data['rates']['signed'])
        for visit,amount in [('initial',old),('returning',old),('new',loss)]:
            inside(F(amount,denom),data['losses'][visit])
        total = F(2*old+cost+oldasks*10000*ASK,denom)+F(base,U)
        inside(total,data['bill'])
        totals[mode] = f'{float(total):.10f}'
    assert totals['Single']==totals['Share']
    return totals


if __name__ == '__main__':
    bills = json.loads((ROOT/'bills.json').read_text())
    for order in (48,96):
        print(order, verify(order,bills))
    count = len(CODES)*99*sum(n+n*n for n in (2,10,21))
    print(f'{count:,} complete second-task plans per order. All decisions and bounds matched.')

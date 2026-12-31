"""Enclose the finite decisions with exact fractions of published endpoints."""
import csv
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HALF = F(1, 2)
ROUTE, CLUE, BUY = map(F, ('.001', '.020', '.201'))
ZERO = (F(0),)*2


def inputs():
    pins = re.findall(r'\]\((\.\.[^)]*)\) \| (\w{64})', (HERE/'PROTOCOL.md').read_text())
    assert len(pins) == 7
    for name, h in pins:
        assert sha256((HERE/name).read_bytes()).hexdigest() == h
    with (HERE/'../90-mechanism/cells.csv').open() as file:
        for row in csv.DictReader(file):
            if row['levels'] != '4':
                continue
            x = F(row['prior'])
            pos, neg, pair = [tuple(F(row[key+'_'+end]) for end in ('lo','hi'))
                              for key in ('plus','minus','pair')]
            assert 0 < x <= HALF and all(a <= b for a,b in (pos, neg, pair))
            if x == HALF:
                # Flipping the second output interchanges the two signs.
                pos = neg = (max(pos[0],neg[0]), min(pos[1],neg[1]))
                assert pos[0] <= pos[1]
            else:
                assert neg[1] < pos[0]
            yield x, (pos, neg, pair)


def scale(k, a):
    assert k >= 0
    return tuple(k*v for v in a)


def add(*xs):
    return tuple(map(sum, zip(*xs)))


def const(v):
    return (F(v),)*2


def sub(a, b):
    return a[0]-b[1], a[1]-b[0]


def render(x, mode=ROUND_FLOOR):
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 48, mode
        z = Decimal(x.numerator)/Decimal(x.denominator)
        return format(z.quantize(Decimal('1e-11')), 'f')


def out(bounds):
    a, b = bounds
    assert a <= b
    if a == b:
        return str(a)
    return [render(a, ROUND_FLOOR), render(b, ROUND_CEILING)]


def branches(i):
    for left, right in ((100,100), (72,28), (28,72)):
        m = i*left+(100-i)*right
        yield F(m,10000), F(i*left,m)


def weighted(m, a, b):
    return add(scale(m,a), scale(1-m,b))


def choose(a, b):
    if a[1] < b[0]:
        return False, b[0]-a[1]
    assert b[1] < a[0], (out(a), out(b))
    return True, a[0]-b[1]


def risks(r):
    pos, neg, pair = TABLE[min(r, 1-r)]
    return (neg, pos, pair) if r > HALF else (pos, neg, pair)


def certify():
    # The global copy bound and the auxiliary decision before the clue.
    # Lines on [0,.28] and [.28,.50] need only be checked at their ends.
    center = risks(HALF)
    s, _, p = center
    s28, p28 = risks(F('.28'))[1:]
    assert risks(F('.01'))[2][0] > F('1.429')
    assert (F('1.429')-F('.01')*3)/F('.99') > F('1.4')
    assert s[1] < F('1.798') and p[0] > F('1.53')
    assert p28[0] > F('1.51') and s28[1] < F('1.640')
    assert F(19,9)-s[1] > F('.313')
    for x in map(F, ('0','.28','.50')):
        upper = min(F('1.486')+F('.626')*x, F('1.661'))
        assert F('1.601')+F('.26')*x-upper > F('.012')
        assert F('1.621')+F('.22')*x-upper > F('.012')
    # At the center the conditional sharing threshold is largest.
    threshold = sub(scale(2,s), add(p,const(2)))
    copy_gap = scale(HALF,sub(const(F(1,9)),threshold))
    assert copy_gap[0] > F('.02492')
    # Excess 2*S-P-2 is strictly smaller at the other chord endpoint.
    assert 2*(2*s[1]-F(19,9))-F('1.4')-2 < threshold[0]
    # Use the original positive risk endpoints for the public check.
    raw = tuple(map(F, ('1.79778213701', '1.79778223755')))
    assert raw[0] <= s[0] <= s[1] <= raw[1]
    price = sub(add(raw,const(ROUTE)),p)
    gap = sub(price,const(BUY))
    assert gap[0] > 0
    return dict(copy_threshold_squared=out(threshold), copy_gap=out(copy_gap),
                public_price=out(price), public_gap=out(gap))


def ranges(plans):
    start, result = 1, []
    for text, group in groupby(plans):
        stop = start+len(list(group))
        result.append(f'{start}-{stop-1} {text}')
        start = stop
    return ', '.join(result)


def solve(mode):
    # First combines both old visits. Other modes contribute one new visit.
    # P = pair, S = signed single. Two letters are positive then negative reply.
    totals = dict(loss=ZERO, clue=ZERO, route=ZERO, buy=ZERO)
    actions, menus, clue_gaps, buy_gaps, copy_gaps = {}, [], [], [], []
    for i in range(1,100):
        options = []
        for mass, r in branches(i):
            pos, neg, pair = risks(r)
            single = pos if r >= HALF else neg
            copy = add(const(F(19,18)), scale(HALF,pair))
            # Cheapest possible copy for any code. Both routes pay ROUTE.
            # Remove all copies only after checking strict branch dominance.
            if mode in ('Share', 'Late'):
                assert single[1] < copy[0]
            copy_gaps.append(copy[0]-single[1])
            buy, margin = choose(add(single,const(ROUTE)), add(pair,const(BUY)))
            buy_gaps.append(margin)
            take_pair = (mode == 'First' or (mode == 'Late' and buy))
            pay = take_pair and mode != 'First'
            n = 2 if mode == 'First' else 1
            loss = scale(n, pair if take_pair else single)
            line = dict(loss=loss, route=const(int(not take_pair)), buy=const(int(pay)))
            line['bill'] = add(loss, scale(ROUTE,line['route']), scale(BUY,line['buy']))
            code = 'P' if take_pair else 'S'
            actions[r] = code
            options.append((mass, code, line))
        (_, direct, d), (w, a, l), (v, b, h) = options
        assert w+v == 1
        mixed = {k: weighted(w,l[k],h[k]) for k in d}
        ask, margin = choose(d['bill'],add(mixed['bill'],const(CLUE)))
        clue_gaps.append(margin)
        menus.append(a+b if ask else direct)
        chosen = mixed if ask else d
        for key in totals:
            val = const(int(ask)) if key == 'clue' else chosen[key]
            totals[key] = add(totals[key],scale(F(1,99),val))
    assert len(actions)==293 and len(TABLE)==147 and min(copy_gaps)>F('.02492')
    assert totals['buy'][0]+totals['route'][0] == int(mode != 'First')
    return dict(plan=ranges(menus), menus=menus, actions=actions, totals=totals,
                margins={key:render(v) for key,v in
                         [('clue',min(clue_gaps)),('buy',min(buy_gaps)),('copy',min(copy_gaps))]})


def ledger(first, second):
    a,b = first['totals'], second['totals']
    losses = dict(initial=scale(HALF,a['loss']), new=b['loss'], returning=scale(HALF,a['loss']))
    rates = dict(clue_one=a['clue'],clue_two=b['clue'],signed=b['route'],copy=ZERO,
                 purchase=b['buy'],conversion=ZERO)
    fees = dict(reservation=const('.600'), installations=const('.004'),
                clue_one=scale(CLUE,a['clue']), clue_two=scale(CLUE,b['clue']),
                signed=scale(ROUTE,b['route']), copy=ZERO, purchase=scale(BUY,b['buy']))
    bill = add(*losses.values(), *fees.values())
    record = dict(first=first['plan'], second=second['plan'], bill=out(bill))
    for name, data in [('losses',losses), ('rates',rates), ('charges',fees)]:
        record[name] = {k:out(v) for k,v in data.items()}
    return record,bill


TABLE = dict(inputs())


def main():
    result = {'branch_checks':certify()}
    first = solve('First')
    bills = {}
    for mode in ('Single','Share','Late'):
        second = solve(mode)
        result[mode], bills[mode] = ledger(first,second)
        if mode == 'Late':
            result['minimum_positive_margins'] = dict(
                first_clue=first['margins']['clue'], single_clue=solve('Single')['margins']['clue'],
                late_clue=second['margins']['clue'], conditional_buy=second['margins']['buy'],
                conditional_copy=second['margins']['copy'])
    assert result['Share'] == result['Single']
    old = json.loads((HERE/'../126-mechanism/accounts.json').read_text(),parse_float=F)
    a,b = old['bill']
    bills['Recycle'] = (a,b+F('.0000000187'))
    result['Recycle_with_allowance'] = out(bills['Recycle'])
    differences = {'Single_minus_Share':'0'}
    for x,y in (('Share','Late'),('Share','Recycle'),('Late','Recycle')):
        gap = sub(bills[x],bills[y])
        assert gap[0]>0
        differences[x+'_minus_'+y] = out(gap)
    result['differences'] = differences
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()

"""Prune first menus using the possible prices faced by the second task."""
from fractions import Fraction as F
import csv
import json
from bills import data, options, ASK, EDIT, SIGN, menu, cost, at, HERE, schedule


def first(values, count):
    def row(ask, acts):
        item = [sum(2*w*values[r][0][b] + w*(EDIT if b else SIGN)
                    for w, r, b in acts) + ASK*ask]
        for g in range(count):
            item += [sum(w*b*values[r][1][g][j] for w, r, b in acts) for j in [0, 1]]
        return item
    return [[row(q, a) for q, a in options(i)] for i in range(1, 100)]


def slopes(lo, hi, x):
    # All plans at x that could minimize for any losses within the cells.
    left = right = F(0)
    for a, b in zip(lo, hi):
        cap = min(cost(l, x) for l in b)
        pairs = [l[2] for l in a if cost(l, x) <= cap]
        left += min(pairs)/99
        right += max(pairs)/99
    return left, right


def run(levels):
    count = levels-2
    lo, hi = [data(levels, side) for side in ('lo', 'hi')]
    lower, upper = menu(lo), menu(hi)
    def report(tag, plan):
        chunks, start = [], 1
        for i in range(1, 100):
            if i == 99 or plan[i] != plan[i-1]:
                chunks.append(f'{start}-{i} {schedule([plan[i-1]])}')
                start = i+1
        print(tag, ', '.join(chunks))

    def second(x):
        result = []
        for a, b in zip(lower, upper):
            cap = min(cost(l, x) for l in b)
            choice, = [j for j, l in enumerate(a) if cost(l, x) <= cap]
            result.append(choice)
        return result

    for price in (F(0), EDIT, F('.201')):
        a, b = slopes(lower, upper, price)
        assert a == b and (price > EDIT or a == 1)
        print(levels, 'price', price, 'pairs', a)
        report('second', second(price))
    he = [cost(at(m, EDIT), EDIT) for m in (lower, upper)]
    l, h = first(lo, count), first(hi, count)
    possible = [list(range(6)) for _ in l]
    ceiling = F('.16') if count == 1 else F('.145')
    for _ in range(20):
        ranges = []
        low, high = [1], [1]
        for g in range(count):
            i = 1+2*g
            def total(array, j, op):
                return sum(op(item[k][j] for k in cand) for item, cand in zip(array, possible))
            pl, ph = total(l, i, min), total(h, i, max)
            dl, dh = total(l, i+1, min), total(h, i+1, max)
            assert ph > 0
            a = dl/ph
            b = min(dh/pl, ceiling) if pl else ceiling
            ranges.append((a, b, pl/99, ph/99))
            x = slopes(lower, upper, EDIT+a)[1]
            y = slopes(lower, upper, EDIT+b)[0]
            al = cost(at(lower, EDIT+a), EDIT+a)-he[1]-x*a
            ah = cost(at(upper, EDIT+b), EDIT+b)-he[0]-y*b
            low.extend([max(0, al), y])
            high.extend([ah, x])
        def excess(u, v):
            # Use the same second policy for both first decisions.
            return sum(min((x-y)*a, (x-y)*b) for x, y, a, b in zip(u, v, low, high))
        updated = []
        for left, right, cand in zip(l, h, possible):
            updated.append([k for k in cand if all(
                excess(left[k], right[j]) <= 0 for j in cand)])
        assert all(updated)
        print('remaining first plans across scores', sum(map(len, updated)))
        if updated == possible:
            break
        possible = updated
    def check(name, plan):
        report(name+' first', plan)
        receipt = json.loads((HERE/'bills.json').read_text())[str(levels)]
        for side in ('lo', 'hi'):
            assert schedule(plan) == receipt[side][name]['first']

    assert all(len(p) == 1 for p in possible)
    check('Reuse', [p[0] for p in possible])
    for a, b, pl, ph in ranges:
        def bracket(x, y):
            return f'[{float(x)-1e-9:.9f}, {float(y)+1e-9:.9f}]'
        print('mass', bracket(pl, ph), 'damage', bracket(a, b))
        plan = second(EDIT+a)
        assert plan == second(EDIT+b)
        report('mixed second', plan)
        print('mixed pair fraction', slopes(lower, upper, EDIT+a)[0])
    plan = []
    for i in range(99):
        def free(row, j):
            # Replace the edit price by zero on initial pairs.
            return row[0]-EDIT*lower[i][j][2]
        cap = min(free(r, j) for j, r in enumerate(h[i]))
        winner, = [j for j, r in enumerate(l[i]) if free(r, j) <= cap]
        plan.append(winner)
    check('Four', plan)


if __name__ == '__main__':
    with (HERE/'cells.csv').open() as f:
        for row in csv.DictReader(f):
            if F(row['prior']) < F(1, 2):
                assert F(row['minus_hi']) < F(row['plus_lo'])
    for n in (3, 4):
        run(n)

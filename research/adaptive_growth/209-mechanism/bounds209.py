"""Charge the two sign quadrants separately, then compare nested policies."""
import json
from gate import F, Path, csv, CODES, OLD, programs, rows, average, UPPER, MILLION

NAMES = ['Score', 'Gate', 'Signs', 'Flag', 'Pair']


def data(root):
    released = rows(OLD/'fine.csv')
    new = released.copy()
    counts = []
    with (root/'tight.csv').open() as f:
        rd = csv.reader(f)
        assert len(next(rd)) == 30
        for row in rd:
            i, q, m, n, calls = map(int, row[:5])
            assert (m, n) == (512, 16384)
            counts.append(calls)
            z, pay = released[i, q]
            assert z == F(row[5])+F('6.604999')+F(q, 50)
            tightened = [list(map(F, row[j:j+12])) for j in (6, 18)]
            for a, b in zip(tightened, pay):
                assert max(x-y for x, y in zip(a, b)) < F('1e-12')
            new[i, q] = z, tightened+pay[2:]
    assert len(counts) == 54
    return new, max(counts)


def costs(z, pay):
    # A different table from a unique pure winner puts at least
    # 1/4 of its weight on another type. Each quadrant has half
    # the total integrated charge of one product group.
    def charges(group):
        return [sum(v for k, v in enumerate(t) if group(*CODES[k])) for t in pay[:4]]
    joint = charges(lambda a, b: True)
    sign = [charges(lambda a, b: b*g > 0) for g in (1, -1)]
    flag = [charges(lambda a, b: b*g > 0 and (abs(b) >= 3) == large)
            for g in (1, -1) for large in (True, False)]
    winners = [x.index(max(x)) for x in sign]
    # A missing core is a separate type, never a single side addition.
    # Charge it in full. For a complete core, one displaced side suffices.
    def displacement(x, j):
        if j >= 2:
            return F(0)
        runner = max(x[1-j], x[2])
        return min((x[j]-runner)/4, x[j]-x[3])
    margins = [displacement(x, j) for x, j in zip(sign, winners)]
    delta = min(margins)
    gate = z-sum(map(max, sign))
    # Halving even a zero displacement must keep the Gate floor exact.
    asymmetric = gate+delta/2
    assert isinstance(asymmetric, F) and 2*(asymmetric-gate) == delta
    any_pair = min(sum(pay[4]), sum(max(col) for col in zip(*pay[:4])))
    return dict(Score=z-max(joint), Gate=gate, Signs=gate,
                Flag=z-sum(map(max, flag)), Pair=z-any_pair,
                asymmetric=asymmetric,
                distinct=gate+(delta if winners[0] == winners[1] else 0))


def lower(d):
    result = {}
    for i in range(50, 100):
        branches = [costs(*d[i, q]) for q in (0, 1)]
        result[i] = {k: min(t[k] for t in branches) for k in branches[0]}
    return result


def evaluate(d, policy):
    L = lower(d)
    U = {i: {k: policy['Gate' if k == 'Signs' else k][i][1]+UPPER for k in NAMES}
         for i in L}
    comparisons = {}
    for i, l in L.items():
        u = U[i]
        assert all(l[k] <= u[k] for k in NAMES)
        # Start with direct differences. Intersect with nesting or the
        # lower bound conditional on inequivalent table contents.
        def up(a, b, alt=None):
            return max(0, u[a]-l[alt or b])
        def lo(a, b):
            return max(0, l[a]-u[b])
        asym = up('Gate', 'Signs', 'asymmetric')
        comparisons[i] = {
            'Score-Gate': (lo('Score','Gate'), up('Score','Gate','distinct')),
            'Gate-Signs': (0, asym),
            'Gate-Pair': (lo('Gate','Pair'), up('Gate','Pair')),
            'Signs-Pair': (lo('Signs','Pair'), up('Signs','Pair')),
            'Gate-Flag': (lo('Gate','Flag'), up('Gate','Flag')),
            'Signs-Flag': (max(l['Signs']-u['Flag'], -asym), u['Signs']-l['Flag']),
            'Flag-Pair': (lo('Flag','Pair'), up('Flag','Pair'))}
        assert all(a <= b for a, b in comparisons[i].values())
    bill = {k: [float(average({i: row[k] for i, row in table.items()})) for table in (L, U)]
            for k in NAMES}
    intervals = {k: [float(MILLION*average({i: r[k][j] for i, r in comparisons.items()}))
                     for j in (0, 1)] for k in comparisons[50]}
    return dict(bills=bill, millionths=intervals), L, U, comparisons


def report(root):
    policy = programs()
    fixed = {}
    for name, entries in policy.items():
        x = [average({i: row[j] for i, row in entries.items()}) for j in range(3)]
        assert x[0]+x[2] == 2*x[1] and x[0] > x[1] > x[2]
        fixed[name] = list(map(float, x))
    prior = json.loads((OLD/'bills.json').read_text())
    for k in ('Sign','Score','Pair'):
        assert max(abs(a-b) for a, b in zip(fixed[k], prior['fixed'][k]['at_0_half_1'])) < 1.e-12
    first = evaluate(rows(OLD/'fine.csv'), policy)[0]
    tight, count = data(root)
    result, l, u, gaps = evaluate(tight, policy)
    assert all(b[1] < prior['optimized_at_zero']['Pair'][0] for b in result['bills'].values())
    return dict(fixed_0_half_1=fixed, fixed_margin=float(UPPER), released=first, refined=result,
                max_crossings=count), l, u, gaps


if __name__ == '__main__':
    import sys
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
    print(json.dumps(report(root)[0], indent=2))

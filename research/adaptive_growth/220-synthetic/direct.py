"""Reconstruct the law from raw records and follow each refusal before signs."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from optimize import HERE, G, TARIFFS, UNIT, verify
from compare import evaluate
from replay import endpoints, dec
import check as raw  # the released sign enumerator in 172-synthetic

M, S = raw.MASS, raw.S


def move(dst, cells, edges, s, i, read, mass, count, t):
    a, b, d, options = cells[s][i]
    for j, l, h in edges[i][read]:
        part, rem = divmod(mass*(a*l+b*h), 32*(a+b))
        assert rem == 0
        if t < 64:
            x, z = cells[s][j][:2]
            assert x*b*h == z*a*l
        dst[s, j, count] += part
    return mass*((options[read][0]*S+d-1)//d)


def run(word, start, cells, edges, actions, rule, laws, trace=None):
    potential = [start.copy() for _ in G]
    live = [Counter({k: v*M**2 for k, v in start.items()}) for _ in G]
    closed = [Counter() for _ in G]
    inventory = [Counter({0: M}) for _ in G]
    loss = 0
    paid, denied, times = [0]*3, [0]*3, [0]*3
    for letter in word:
        i = int(letter)-1
        times[i] += 1
        t = times[i]
        if t == 1:
            continue
        residual = Counter()
        rivals = [inventory[j].items() for j in G if i != j]
        for (x, p), (y, q) in product(*rivals):
            residual[max(0, 3-x-y)] += p*q
        next_all, next_live, next_closed = Counter(), Counter(), Counter()
        for (s, k, g), mass in potential[i].items():
            weight = live[i][s, k, g]
            ask = g < 3 and rule[s, t, g][k]
            if ask:
                win = mass*sum(p for j, p in residual.items() if j > g)
                assert 0 <= win <= weight
                denied[i] += weight-win
                closed[i][s, k, None] += weight-win
                paid[i] += win
                weight = win
            r = 2 if ask else actions[s][t, 0][k]
            move(next_all, cells, edges, s, k, r, mass, g+ask, t)
            loss += move(next_live, cells, edges, s, k, r, weight, g+ask, t)
        for (s, k, _), mass in closed[i].items():
            r = actions[s][t, 0][k]
            loss += move(next_closed, cells, edges, s, k, r, mass, None, t)
        potential[i], live[i], closed[i] = next_all, next_live, next_closed
        assert sum(next_live.values())+denied[i] == M**3
        assert sum(next_closed.values()) == denied[i]
        inventory[i] = Counter()
        for (_, _, g), mass in next_all.items():
            inventory[i][g] += mass
        assert all(inventory[i][g]*UNIT == M*laws[t][g] for g in range(4))
        if trace is not None:
            trace.append((F(loss, S*M**3), F(sum(paid), M**3)))
    assert times == [64]*3
    end = Counter()
    for (i, p), (j, q), (k, r) in product(*(row.items() for row in inventory)):
        end[max(0, 3-i-j-k)] += F(p*q*r, M**3)
    grants = [F(n, M**3) for n in paid]
    assert sum(end.values()) == 1 and sum(grants) == 3-sum(k*p for k, p in end.items())
    return F(loss, M**3*S), grants, [F(n, M**3) for n in denied], end


def main():
    seal, data, laws, *_ = verify()
    _, sizes, edges = graph = raw.graph()
    cells = {s: raw.kernel(graph, s) for s in (0, -1)}
    lookup = {F(a, b): (s, i) for s in cells
              for i, (a, b, _, _) in enumerate(cells[s][:sizes[2]])}
    actions = {}
    for s in cells:
        _, actions[s] = raw.upper(cells[s], sizes, {}, ["R", 0], 1)
        for t in range(2, 65):
            assert actions[s][t, "R"] == data[1][1, s, t, "R"]
            assert actions[s][t, 0] == data[5][s, t]
    seen, _, first = raw.first("NXM", "RBZ")
    partner, rentals, _ = raw.trace(seen[1], "R", cells, actions, lookup, edges)
    ordinary = 3*(F(3, 16)+F(9, 32)*(1+rentals))
    start = Counter()
    for p, q in seen[0].values():
        start[(*lookup[F(p, q)], 0)] += (p+q)*(M//16384)
    # Same times, same last letter and same number of changes. These
    # prefixes need not have the same direct cost after the cut.
    suffix = "1"*58+"2"*59+"3"*61
    prefixes = ["1"*6+"2"*5+"3"*3, "2"*5+"1"*6+"3"*3]
    future = []
    for prefix in prefixes:
        trace = []
        run(prefix+suffix, start, cells, edges, actions, data[-2][0], laws, trace)
        # The trace omits the three openings, all before this cut.
        assert len(trace) == 189
        future.append(tuple(end-cut for end, cut in zip(trace[-1], trace[len(prefix)-4])))
    assert future[0][1] == future[1][1]
    delta = future[0][0]-future[1][0]
    assert abs(delta) > F(384, S)
    print("common suffix grants", dec(future[0][1]))
    print("direct suffix loss difference", dec(delta, 18))
    report = (HERE/"results.txt").read_text().splitlines()
    print("ordinary, fees", dec(ordinary), dec(F(3, 125)))
    for rate in TARIFFS:
        plan = seal["plans"][str(rate)]
        word = plan["word"]
        risk, paid, refused, end = run(word, start, cells, edges, actions, data[-2][0], laws)
        assert paid == evaluate(word, data[-1][0], laws)[1]
        assert [dec(end[k]) for k in range(4)] == report[0].split()[2:]
        switches = sum(word[t] != word[t-1] for t in range(1, len(word)))
        assert switches == 2+plan["extra"]
        charge = F(rate*(switches-2), 10**9)
        loss = 3*(first+partner)+risk
        bill = loss+ordinary+F(3, 125)+sum(paid)/3+charge
        i = next(i for i, r in enumerate(report) if r.startswith(f"price in billionths {rate} "))
        lo, hi = endpoints(report[i+5])
        assert lo <= bill-F(384, S) <= bill <= hi
        print("price", rate, "changes", switches, "exhaustion", dec(end[0]))
        print("grants", *map(dec, paid))
        print("denials", *map(dec, refused))
        print("loss, spot, changes, total", *map(dec, (loss, sum(paid)/3, charge, bill)))


if __name__ == "__main__":
    main()

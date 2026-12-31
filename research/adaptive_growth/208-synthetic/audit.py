"""Check the two grids using raw signs, refused paths and direct payments."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from bills import verify
from replay import HERE, BLOCKS, G, evaluate, endpoints, extra, dec, prior
import check as raw

M, S = raw.MASS, raw.S


def advance(dst, cells, edges, s, i, read, weight, count, t):
    a, b, d, trials = cells[s][i]
    for j, l, h in edges[i][read]:
        piece, rem = divmod(weight*(a*l+b*h), 32*(a+b))
        assert rem == 0
        if t < 64:
            x, z = cells[s][j][:2]
            assert x*b*h == z*a*l
        dst[s, j, count] += piece
    return weight*((trials[read][0]*S+d-1)//d)


def run(b, policies, initial, cells, edges, actions):
    full = [initial.copy() for _ in G]
    live = [Counter({key: p*M*M for key, p in initial.items()}) for _ in G]
    dead = [Counter() for _ in G]
    spent = [0]*3
    refused = [0]*3
    loss = 0
    supply = [Counter({0: M}) for _ in G]
    switches = 0
    for slot in range(192):
        i = (slot//b)%3
        t = (slot//(3*b))*b + slot%b + 1
        switches += slot > 0 and (slot-1)//b%3 != i
        if t == 1:
            continue
        u, v = (supply[j] for j in G if j != i)
        prob = [sum(p*q for x, p in u.items() for y, q in v.items() if x+y+g < 3)
                for g in G]
        future, open_next, closed_next = Counter(), Counter(), Counter()
        for (s, k, g), weight in full[i].items():
            active = live[i][s, k, g]
            ask = g < 3 and policies[i][s, t, g][k]
            if ask:
                win = weight*prob[g]
                assert 0 <= win <= active
                dead[i][s, k, None] += active-win
                refused[i] += active-win
                spent[i] += win
                active = win
            r = 2 if ask else actions[s][t, 0][k]
            advance(future, cells, edges, s, k, r, weight, g+ask, t)
            loss += advance(open_next, cells, edges, s, k, r, active, g+ask, t)
        for (s, k, _), weight in dead[i].items():
            r = actions[s][t, 0][k]
            loss += advance(closed_next, cells, edges, s, k, r, weight, None, t)
        full[i], live[i], dead[i] = future, open_next, closed_next
        supply[i] = Counter()
        for (_, _, g), p in future.items():
            supply[i][g] += p
        assert sum(supply[i].values()) == M
        assert sum(live[i].values())+refused[i] == M**3 and sum(dead[i].values()) == refused[i]
    assert switches == extra(b)+2
    end = Counter()
    for ((x, p), (y, q), (z, r)) in product(*(c.items() for c in supply)):
        end[max(0, 3-x-y-z)] += F(p*q*r, M**3)
    paid = [F(p, M**3) for p in spent]
    assert sum(paid) == sum((3-j)*v for j, v in end.items())
    return F(loss, S*M**3), paid, [end[j] for j in range(4)], F(sum(refused), M**3)


def main():
    data, policies, streams = verify()
    states, sizes, edges = graph = raw.graph()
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
    assert dec(ordinary) == "2.158816112638"
    initial = Counter()
    for p, q in seen[0].values():
        initial[(*lookup[F(p, q)], 0)] += (p+q)*(M//16384)
    print("b squared_error charges denials total")
    for name in ("unchanged", "positioned"):
        print(name)
        lines = (HERE/(name+".txt")).read_text().splitlines()
        for b in BLOCKS:
            team, events = (data[-2], data[-1]) if name == "unchanged" else (policies[b], streams[b])
            risk, paid, end, refused = run(b, team, initial, cells, edges, actions)
            pay, _, exit_law, _ = evaluate(b, events)
            assert pay == paid and exit_law == end
            loss = 3*(first+partner)+risk
            charges = ordinary+F(3, 125)+sum(paid)/3
            bill = loss+charges
            idx = next(i for i, line in enumerate(lines) if line.startswith(f"b {b} "))
            lo, hi = endpoints(lines[idx+2])
            assert lo <= bill-F(384, S) <= bill <= hi
            assert abs(loss-F(lines[idx+1].split()[6])) < F(501, 10**12)
            print(b, *map(dec, (loss, charges, refused, bill)))


if __name__ == "__main__":
    main()

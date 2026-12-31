"""Bound all single-pair changes against the other two sealed streams."""
from fractions import Fraction as F
from design import verify, rivals, marginal, start, Q, UNIT, FEE, G, DAYS, HERE
from score import interval

N = 6*UNIT**2
ERROR = F(10**8, Q)


def best(graph, model, gains, empty, prices):
    # Upper bound the saving by underpricing an inferior single sign.
    roots = {}
    for s, nodes in model.items():
        after = [[0]*graph[1][-1] for _ in range(4)]
        for t in reversed(DAYS):
            now = []
            for g in G:
                w, h, survival = prices[t, g]
                wait, buy = after[g], after[g+1]
                values = []
                for i, node in enumerate(nodes[:graph[1][t]]):
                    a, b, m, _, _, _, xp, xm, zp, zm, same, bx, bz = node
                    gain, penalty = gains[s, t][i]
                    x = ((14*a+8*b)*wait[xp]+(2*a+8*b)*wait[xm])//(16*m)
                    z = ((8*a+14*b)*wait[zp]+(8*a+2*b)*wait[zm])//(16*m)
                    if empty[s, t][i]:
                        x -= penalty*survival//N
                    else:
                        z -= penalty*survival//N
                    ask = (w*gain-h)//N
                    ask += (8*m*buy[same]+(7*a+b)*buy[bx]+(a+7*b)*buy[bz])//(16*m)
                    values.append(max(x, z, ask))
                now.append(values)
            after = now+[after[3]]
        roots[s] = after[0]
    return sum((x+z)*roots[s][i] for (s, i, _), (x, z) in start(graph).items())//UNIT


def main():
    graph, _, rows, model, gains, empty, seed, team, streams = verify()
    assert team[0] == team[1] == team[2] and streams[0] == streams[1] == streams[2]
    # The first X matches, B's bit is zero, then X misses. Agreement
    # of the two signs on each granted read preserves these odds.
    i = graph[2][1, -2]
    assert F(*model[-1][i][:2]) == F(15, 16)
    assert not empty[-1, 2][graph[2][1, -1]]
    for p in (team[0], seed):
        assert not p[-1, 2, 0][graph[2][1, -1]]
        assert all(p[-1, 3+g, g][i] for g in G)
    print("reachable consecutive applications 3, 4, 5 at X probability 15/31")
    prices = rivals(streams[1], streams[2])
    possible = best(graph, model, gains, empty, prices)
    change = F(possible-marginal(streams[0], prices), Q)
    assert change >= -ERROR
    print("possible unilateral saving", interval(0, change+ERROR, 30))
    isolated = 3*(F(rows[1, 3][0], Q)+FEE)
    gap = F(rows[1, 3][3], Q)
    lo = isolated-ERROR
    report = (HERE/"results.txt").read_text().splitlines()
    line = next(x for x in reversed(report) if x.startswith("feasible bill "))
    hi = F(line.split(", ")[1][:-1])
    assert lo+gap > hi
    print("simultaneous optimum", interval(lo, hi))
    print("excess of next reduced opening over feasible bill at least",
          interval(lo+gap-hi, lo+gap-hi).split(",")[0][1:])
    line, = [x for x in (HERE.parent/"184-synthetic"/"bounds.txt").read_text().splitlines()
             if x.startswith("private optimum ")]
    a, b = map(F, line.split("[")[1][:-1].split(", "))
    for name, mode, fee in (("binding", "binding", 0), ("separate", 1, FEE)):
        v = 3*(F(rows[1, mode][0], Q)+fee)
        assert v-ERROR > hi
        print("saving vs", name, interval(v-ERROR-hi, v+ERROR-lo))
    assert a > hi
    print("saving vs sequential", interval(a-hi, b-lo))


if __name__ == "__main__":
    main()

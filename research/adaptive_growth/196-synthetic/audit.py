"""Rebuild raw observations, enumerate priorities and follow rejected applicants."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from design import HERE, verify
import check as raw  # released independent sign enumeration from issue 172

M, S = raw.MASS, raw.S
ORDERS = list(permutations(range(3)))
W = len(ORDERS)*M**2


def move(dst, cells, edges, state, read, weight, count, t):
    s, i = state
    a, b = cells[s][i][:2]
    for j, l, h in edges[i][read]:
        piece, rem = divmod(weight*(a*l+b*h), 32*(a+b))
        assert rem == 0
        if t < 64:
            x, z = cells[s][j][:2]
            assert x*b*h == z*a*l
        dst[s, j, count] += piece


def priority(row):
    # Insert applicant zero with g earlier applications into each order.
    wins = Counter()
    for ((i, x), p), ((j, y), q), order in product(row.items(), row.items(), ORDERS):
        prior = i+j+sum((1, x, y)[k] for k in order[:order.index(0)])
        for g in range(3):
            if prior+g < 3:
                wins[g] += p*q
    totals = Counter()
    for triple in product(row.items(), repeat=3):
        (a, b, c), (p, q, r) = zip(*triple)
        left = 3-a[0]-b[0]-c[0]
        if left <= 0:
            continue
        for order in ORDERS:
            requests = [k for k in order if (a, b, c)[k][1]]
            refused = requests[left:]
            totals[0] += p*q*r*(len(requests) >= 2)
            totals[1] += p*q*r*bool(refused)
            totals[2] += p*q*r*len(refused)
            totals[3] += p*q*r*len(requests[:left])
    return wins, [F(totals[k], M*W) for k in range(4)]


def run(records, lookup, cells, edges, actions, policy):
    potential = Counter()
    for u, v in records.values():
        potential[(*lookup[F(u, v)], 0)] += (u+v)*(M//16384)
    live = Counter({k: p*W for k, p in potential.items()})
    closed = Counter()
    loss = uncapped = grants = denied = wanted = 0
    daily, table = [], {}
    for t in range(2, 65):
        row = Counter()
        for (s, i, g), p in potential.items():
            row[g, g < 3 and bool(policy[s, t, g][i])] += p
        table[t], counts = priority(row)
        daily.extend(counts)
        full_next, live_next, closed_next = Counter(), Counter(), Counter()
        for (s, i, g), p in potential.items():
            active = live[s, i, g]
            ask = g < 3 and policy[s, t, g][i]
            if ask:
                served = p*table[t][g]
                assert 0 <= served <= active
                grants += served
                wanted += p
                denied += active-served
                closed[s, i, None] += active-served
            else:
                served = active
            r = 2 if ask else actions[s][t, 0][i]
            _, _, d, trials = cells[s][i]
            risk = (trials[r][0]*S+d-1)//d
            loss += served*risk
            uncapped += p*risk
            move(full_next, cells, edges, (s, i), r, p, g+ask, t)
            move(live_next, cells, edges, (s, i), r, served, g+ask, t)
        # Rejections revert to one sign starting on the same request.
        for (s, i, _), weight in closed.items():
            r = actions[s][t, 0][i]
            assert r in (0, 1)
            _, _, d, trials = cells[s][i]
            loss += weight*((trials[r][0]*S+d-1)//d)
            move(closed_next, cells, edges, (s, i), r, weight, None, t)
        potential, live, closed = full_next, live_next, closed_next
        assert sum(potential.values()) == M
        assert sum(live.values())+denied == M*W and sum(closed.values()) == denied
    end = Counter()
    for (_, _, g), p in potential.items():
        end[g] += F(p, M)
    balance = Counter()
    for ((i, p), (j, q), (k, r)) in product(end.items(), repeat=3):
        balance[max(0, 3-i-j-k)] += p*q*r
    paid = F(3*grants, M*W)
    assert paid == sum(daily[3::4]) == 3-sum(k*p for k, p in balance.items())
    refused = F(3*denied, M*W)
    assert refused >= sum(daily[2::4])
    premium = F(3*loss, M*W*S)+paid/3-F(3*uncapped, M*S)-F(wanted, M)
    return daily, [balance[k] for k in range(4)], paid, refused, F(3*loss, M*W*S), premium, table


def digest(values):
    return sha256(" ".join(map(str, values)).encode()).hexdigest()


def show(*vals):
    return " ".join(f"{float(v):.12f}" for v in vals)


def main():
    _, codes, _, _, _, empty, seed, team, _ = verify()
    assert team[0] == team[1] == team[2]
    states, sizes, edges = g = raw.graph()
    cells = {s: raw.kernel(g, s) for s in (0, -1)}
    lookup = {F(a, b): (s, i) for s in cells
              for i, (a, b, _, _) in enumerate(cells[s][:sizes[2]])}
    actions = {}
    for s in cells:
        _, actions[s] = raw.upper(cells[s], sizes, {}, ["R", 0, 1, 2, 3], 1)
        for t in range(2, 65):
            assert actions[s][t, "R"] == codes[1, s, t, "R"]
            assert actions[s][t, 0] == empty[s, t]
            for k in (1, 2, 3):
                assert actions[s][t, k] == codes[1, s, t, k]
    seen, _, initial = raw.first("NXM", "RBZ")
    partner, rentals, _ = raw.trace(seen[1], "R", cells, actions, lookup, edges)
    common = 3*(F(3, 16)+F(9, 32)*(1+rentals)+F(1, 125))
    print("three pairs: memberships, bits, rentals, option fees")
    print(show(F(3, 16), F(3, 8), F(27, 32)*(1+rentals), F(3, 125)))
    report = (HERE/"results.txt").read_text().splitlines()
    for label, policy in (("seed", seed), ("team", team[0])):
        days, end, paid, refused, risk, premium, w = run(
            seen[0], lookup, cells, edges, actions, policy)
        loss = 3*(initial+partner)+risk
        bill = common+loss+paid/3
        h = next(i for i, line in enumerate(report) if line.startswith(label+" daily"))
        assert report[h].split()[3::3] == [digest(days), digest(end)]
        multi, clash, lost = (sum(days[i::4]) for i in range(3))
        check = [*end, multi, clash, lost, refused-lost, paid]
        printed = report[h+1].split()[2:]+report[h+3].split()
        for v, z in zip(check, printed, strict=True):
            assert abs(v-F(z)) <= F(1, 2*10**12)
        lo, hi = raw.endpoints(report[h+5])
        assert lo <= bill-F(384, S) <= bill <= hi
        print(label, "daily and exit hashes, live and refused mass matched")
        print("loss, spot charges, denials, total, premium over granting all requests")
        print(show(loss, paid/3, refused, bill, premium))
        print("first ask at 3, second at 4 after grant at 3, third at 5 given both")
        print(show(F(w[3][0], W), F(w[4][1], w[3][0]), F(w[5][2], w[4][1])))


if __name__ == "__main__":
    main()

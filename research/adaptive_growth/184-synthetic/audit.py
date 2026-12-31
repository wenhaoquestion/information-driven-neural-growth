"""Second calculation from the raw sign kernel, using unnormalized inventory weights."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from math import ceil, lcm
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"172-synthetic"
if not __debug__:
    raise RuntimeError("enable assertions")
for line in (HERE/"inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    assert sha256((HERE.parent/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(OLD))
import check as ref
from check import S, MASS, BUDGETS, OFFSETS, endpoints

REPORT = (HERE/"results.txt").read_text().splitlines()
BOUNDS = (HERE/"bounds.txt").read_text().splitlines()
SEAL = json.loads((HERE/"policy.json").read_text())


def enclosed(label, value, radius=F(2048, S), report=REPORT):
    line, = [r for r in report if r.startswith(label+" [")]
    lo, hi = endpoints(line)
    assert lo <= value-radius <= value+radius <= hi, (label, value)


def column(cells, sizes, p, future):
    # Values in grant column g carry the mass of ALL stocks >= g.
    unit = lcm(*(v.denominator for v in p))
    w = [int(x*unit) for x in p]
    tail = [sum(w[g:]) for g in BUDGETS]
    after = [[sum(w[k]*future[k-g] for k in range(g, 4))]*sizes[-1] for g in BUDGETS]
    depleted = [future[0]]*sizes[-1]
    action = {}
    for t in range(64, 1, -1):
        codes, now, empty = [bytearray() for _ in BUDGETS], [[] for _ in BUDGETS], []
        for _, _, d, trials in cells[:sizes[t]]:
            (ex, ((a, u), (b, v))), (ez, ((c, x), (f, y))), (eb, both) = trials
            fallback, r = min((ex*S+u*depleted[a]+v*depleted[b], 0),
                              (ez*S+x*depleted[c]+y*depleted[f], 1))
            empty.append(-(-fallback//d))
            codes[3].append(r)
            now[3].append(empty[-1]*w[3])
            for g in range(3):
                weight = S*tail[g]
                nxt = after[g]
                grant = eb*S*tail[g+1]+sum(q*after[g+1][j] for j, q in both)
                ask = grant+d*tail[g+1]*(S//3)+w[g]*fallback
                opts = sorted(((ex*weight+u*nxt[a]+v*nxt[b], 0),
                               (ez*weight+x*nxt[c]+y*nxt[f], 1), (ask, 2)))
                assert opts[1][0]-opts[0][0] > 2048*d*tail[g]
                now[g].append(-(-opts[0][0]//d))
                codes[g].append(opts[0][1])
        for g in BUDGETS:
            action[t, g] = bytes(codes[g])
        depleted, after = empty, now
    return [F(x, unit) for x in after[0][:sizes[2]]], action


def walk(initial, stock, actions, lookup, cells, edges):
    # Requests are functions of observations and number of grants only.
    hist = Counter()
    for u, v in initial.values():
        hist[(*lookup[F(u, v)], 0, False)] += (u+v)*(MASS//16384)
    error = 0
    denied = [0, 0]
    for t in range(2, 65):
        nxt = Counter()
        for (s, idx, used, known_empty), mass in hist.items():
            a, b, d, trials = cells[s][idx]
            code = actions[s][t, 3 if known_empty else used][idx]
            if code == 2:
                assert not known_empty
                if used == stock:
                    known_empty = True
                    code = actions[s][t, 3][idx]
                    denied[code] += mass
                else:
                    used += 1
            assert used <= stock
            error += mass*ceil(F(trials[code][0]*S, d))
            for j, l, r in edges[idx][code]:
                amount, rem = divmod(mass*(a*l+b*r), 32*(a+b))
                assert rem == 0
                if t < 64:
                    left, right = cells[s][j][:2]
                    assert left*b*r == right*a*l
                nxt[s, j, used, known_empty] += amount
        hist = nxt
        assert sum(hist.values()) == MASS
    end = [F(0)]*4
    assert sum(m for (*_, known), m in hist.items() if known) == sum(denied)
    for (_, _, used, _), mass in hist.items():
        end[stock-used] += F(mass, MASS)
    count = sum((stock-j)*p for j, p in enumerate(end))
    return F(error, S*MASS), count, F(denied[0], MASS), F(denied[1], MASS), end


def main():
    old = json.loads((OLD/"seal.json").read_text())
    assert sha256((OLD/"seal.json").read_bytes()).hexdigest() == SEAL["public"]
    for name, digest in SEAL["files"].items():
        assert sha256((HERE/name).read_bytes()).hexdigest() == digest
    graph = ref.graph()
    _, sizes, edges = graph
    cells = {s: ref.kernel(graph, s) for s in OFFSETS}
    lookup = {F(a, b): (s, i) for s in OFFSETS
              for i, (a, b, _, _) in enumerate(cells[s][:sizes[2]])}
    assert SEAL["opening"] == ["NXM", "RBZ"]
    seen, _, initial = ref.first(*SEAL["opening"])
    roots, bills = {}, {0: dict.fromkeys(BUDGETS, 0)}
    for n in (1, 2, 3):
        modes = (["R", "L", "U"] if n == 1 else [])+list(BUDGETS)
        actions = {}
        for s in OFFSETS:
            v, actions[s] = ref.upper(cells[s], sizes, bills[n-1], modes, n)
            if n == 1:
                roots[s] = dict(v, N=v[0])
            else:
                roots[s].update(v)
        order = [0, *[m for m in modes if m != 0]]
        data = b"".join(actions[s][t, m] for s in OFFSETS for t in range(2, 65) for m in order)
        assert sha256(data).hexdigest() == old["actions"][str(n)]
        bills[n] = {k: ref.search(k, roots, bills[n-1], lookup, old, n) for k in BUDGETS}
        if n == 1:
            binding = 3*ref.search("binding", roots, bills[0], lookup, old, 1)
            partner, rentals, _ = ref.trace(seen[1], "R", cells, actions, lookup, edges)
            fixed = F(3, 16)+(1+rentals)*F(9, 32)+F(1, 125)
    public = F(bills[3][3], S)
    separate = F(3*bills[1][1], S)
    binding = F(binding, S)
    for label, amount in (("public", public), ("separate", separate), ("binding", binding)):
        enclosed(label, amount)
    print("Public actions, openings, fees and all three comparator intervals matched")

    def opening(values):
        result = initial+fixed+partner
        for u, v in seen[0].values():
            s, idx = lookup[F(u, v)]
            result += F(u+v, 16384*S)*values[s][idx]
        return result

    dist = [F(0), F(0), F(0), F(1)]
    paid = grants = denied = F(0)
    for pos in range(3):
        n = 3-pos
        assert dist == list(map(F, SEAL["priors"][pos]))
        if pos == 0:
            policy = {s: {(t, g): actions[s][t, 3-g] for t in range(2, 65)
                          for g in BUDGETS} for s in OFFSETS}
            target = public
        else:
            vals, policy = {}, {}
            for s in OFFSETS:
                vals[s], policy[s] = column(cells[s], sizes, dist, bills[n-1])
            target = opening(vals)
            excess = target-sum(p*F(bills[n][k], S) for k, p in enumerate(dist))
            enclosed(f"pair {pos+1} excess with public future", excess)
            if pos == 1:
                penalty, prior = excess-F(2048, S), dist
        data = b"".join(policy[s][t, g] for s in OFFSETS for t in range(2, 65)
                        for g in (0, 1, 2, 3, 3))
        assert sha256(data).hexdigest() == SEAL["actions"][pos]
        start, = [i for i, r in enumerate(REPORT) if r.startswith(f"pair {pos+1} entry law")]
        nxt, current = [F(0)]*4, F(0)
        for k, p in enumerate(dist):
            if not p:
                continue
            err, count, x, z, end = walk(seen[0], k, policy, lookup, cells, edges)
            loss = initial+partner+err
            bill = fixed+count/3+loss
            row = REPORT[start+2+(k if pos else 0)].split()
            raw = " ".join(map(str, (count, x+z, x, z, *end))).encode()
            assert int(row[0]) == k and sha256(raw).hexdigest() == row[-1]
            for token, value in zip(row[1:-1], (count, x+z, x, z, loss, bill, *end), strict=True):
                assert abs(F(token)-value) <= F(1, 2*10**12)
            current += p*bill
            grants += p*count
            denied += p*(x+z)
            for j in BUDGETS:
                nxt[j] += p*end[j]
        paid += current
        dist = nxt
        assert grants+sum(j*w for j, w in enumerate(dist)) == 3
        assert abs(current+sum(w*F(bills[n-1][j], S) for j, w in enumerate(dist))-target) < F(256, S)
        print("Pair", pos+1, "actions, predictive transitions, denials, losses and bills matched")
    enclosed("feasible private", paid)
    print("Grants and denials in trillionths", round(grants*10**12), round(denied*10**12))

    # Put the surcharge directly in the first pair's terminal bills.
    lower = []
    for j in BUDGETS:
        changed = bills[2].copy()
        changed[j] += int(penalty*S/prior[j])
        first = {s: ref.upper(cells[s], sizes, changed, BUDGETS, 3)[0][3] for s in OFFSETS}
        delta = opening(first)-public-F(2048, S)
        assert abs(delta-F(BOUNDS[j].split()[-1])) < F(1, 2*10**15)
        lower.append(delta)
    err = F(2048, S)
    premium = min(lower)
    assert premium > 0 and paid+err < binding-err < separate-2*err
    for label, a, b in (("private optimum", public+premium-err, paid+err),
                        ("saving vs binding", binding-paid-2*err, binding-public-premium+2*err),
                        ("saving vs separate", separate-paid-2*err, separate-public-premium+2*err),
                        ("disclosure premium", premium, paid-public+2*err)):
        line, = [r for r in BOUNDS if r.startswith(label+" [")]
        lo, hi = endpoints(line)
        assert lo <= a <= b <= hi
    print("All four modified terminal bills and both strict signs verified")


if __name__ == "__main__":
    main()

"""Reconstruct the opportunity savings directly from the raw experiment."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json

from baseline import HERE  # verifies released inputs and adds the sibling directory
from audit import geometry
from observations import weights, posterior_map, error_fraction, records

UNIT = 1 << 160


def opening(states):
    # Keep both unobserved signs in the enumeration, then mask them.
    lookup = posterior_map(states)
    beliefs = defaultdict(lambda: [0, 0])
    joint = Counter()
    for h, prior in enumerate((9, 7)):
        for x, z, u, v, y, t in product((-1, 1), repeat=6):
            mass = prior*(7 if (x, z)[h] == y else 1)*(7 if (u, v)[h] == t else 1)
            bit = int(u != v and v == t)
            joint[int(x == y), bit] += mass
            beliefs[x, y, bit][h] += mass
    assert [joint[k] for k in sorted(joint)] == [8*m for m in (387, 205, 1197, 259)]
    start = Counter()
    for (x, y, bit), (a, b) in beliefs.items():
        s, i, j = lookup[F(a, b)]
        start[s, states.index((i, j))] += a+b
    assert sum(start.values()) == 16384
    return start


def setup():
    states, sizes, edges = geometry()
    start = opening(states[:sizes[2]])
    # Map each private state to the possible X and Z successors.
    keys = {2: sorted(start)}
    for d in range(2, 64):
        keys[d+1] = sorted({(s, u) for s, k in keys[d] for r in edges[k][:2] for u, _, _ in r})
    fixed, live, cells = {}, {}, {}
    for s in {s for s, k in start}:
        fixed[s] = live[s] = [0]*sizes[-1]
        cells[s] = []
        for (i, j), moves in zip(states, edges):
            a, b = weights(s, i, j)
            cell = []
            for read, paths in zip("XZB", moves):
                num, den = error_fraction(s, i, j, read)
                branch = [(k, (a*x+b*z)*(4*(a+b))**2) for k, x, z in paths]
                assert sum(w for k, w in branch) == den
                cell.append((num*UNIT, branch))
            cells[s].append((den, cell))

    kernel, immediate, dates = {}, {}, []
    for d in range(64, 1, -1):
        index = set(keys[d])
        loc = {key: i for i, key in enumerate(keys.get(d+1, []))}
        exercise, keep = {}, {}
        for s, grid in cells.items():
            no, yes = [], []
            for k, (den, cell) in enumerate(grid[:sizes[d]]):
                single = [loss+sum(w*fixed[s][u] for u, w in paths) for loss, paths in cell[:2]]
                installed = [loss+sum(w*live[s][u] for u, w in paths) for loss, paths in cell]
                installed[2] += 5*(UNIT//32)*den
                n, l = ((min(row)+den-1)//den for row in (single, installed))
                no.append(n)
                yes.append(l)
                exercise[s, k] = n-l-UNIT//2
                if d < 64 and (s, k) in index:
                    links = [z for _, branch in cell[:2] for u, w in branch for z in (loc[s, u], w)]
                    keep[s, k] = (den, n*den-single[0], n*den-single[1], *links)
            fixed[s], live[s] = no, yes
        immediate[d] = [exercise[key] for key in keys[d]]
        assert min(map(abs, immediate[d])) > 126
        if max(immediate[d]) > 0:
            dates.append(d)
        if d < 64:
            kernel[d] = [keep[key] for key in keys[d]]
    return [start[k] for k in keys[2]], keys, kernel, immediate, sorted(dates)


def benefit(d, future, kernel):
    delta, codes = [], bytearray()
    for den, lx, lz, i, a, j, b, k, c, h, e in kernel[d]:
        x = (lx+a*future[i]+b*future[j])//den
        z = (lz+c*future[k]+e*future[h])//den
        assert abs(x-z) > 126
        delta.append(max(x, z))
        codes.append(int(z > x))
    return delta, codes


def exercise(d, delta, codes, immediate):
    for i, g in enumerate(immediate[d]):
        assert abs(g-delta[i]) > 126
        if g > delta[i]:
            delta[i] = g
            codes[i] = 4


def trace(dates, keys, start, path, immediate):
    states = geometry()[0]

    def odds(key):
        return F(*weights(key[0], *states[key[1]]))

    hist = Counter({odds(key): F(mass, 16384) for key, mass in zip(keys[2], start)})
    payments = Counter()
    for d in sorted(path):
        position = {odds(k): i for i, k in enumerate(keys[d])}
        nxt = Counter()
        for ratio, mass in sorted(hist.items()):
            q = ratio/(1+ratio)
            i = position[ratio]
            action = path[d][i]
            if action == 4:
                assert d in dates
                payments[d] += mass
                lo, hi = [(immediate[d][i]+e)*10**10//UNIT for e in (-126, 126)]
                assert lo == hi
                print("  buy on", d, "posterior", q, "path mass", mass,
                      "floor(1e10 * gain vs never)", lo)
            elif d < dates[-1]:
                assert action in (0, 1)
                for x, z in records("XZ"[action]).values():
                    nxt[ratio*F(x, z)] += mass*(q*x+(1-q)*z)/32
            else:
                assert action == 3
                nxt[ratio] += mass
        assert sum(payments.values())+sum(nxt.values()) == 1
        hist = nxt
    assert payments[3] == F(2401, 16384)
    assert payments[7] == (F(2812001, 67108864) if 7 in dates else 0)


def check_menus(start, keys, kernel, immediate, dates, seal):
    winners = {}
    benefits = {(): 0}
    for last in dates:
        path = {}
        now = [0]*len(immediate[last])
        codes = bytearray([3])*len(now)
        exercise(last, now, codes, immediate)
        path[last] = codes
        for day in range(last-1, 1, -1):
            now, path[day] = benefit(day, now, kernel)
            if day in dates:
                # Reuse the continuation with only the later opportunity.
                earlier, trial = now.copy(), path.copy()
                trial[day] = path[day].copy()
                exercise(day, earlier, trial[day], immediate)
                for t in range(day-1, 1, -1):
                    earlier, trial[t] = benefit(t, earlier, kernel)
                record((day, last), trial, earlier, start, benefits, seal, winners)
        record((last,), path, now, start, benefits, seal, winners)
    assert len(benefits) == 1+len(dates)+len(list(combinations(dates, 2)))
    for n in (1, 2):
        best, second = sorted((v, p) for p, v in benefits.items() if len(p) <= n)[-2:][::-1]
        gain, plan = best
        assert gain-second[0] > 126*16384
        assert list(plan) == seal[str(n)]["dates"]
        assert 125*(gain+126*16384) < 16384*UNIT
        lo, hi = (F(gain+r*126*16384, 16384*UNIT)*10**14 for r in (-1, 1))
        trace(plan, keys, start, winners[plan], immediate)
        print("winner", plan, "runner-up", second[1], "gross in 1e-14 units", lo//1, -(-hi//1))


def record(dates, path, delta, start, benefits, seal, winners):
    benefits[dates] = sum(p*x for p, x in zip(start, delta, strict=True))
    winner = seal[str(len(dates))]
    if list(dates) == winner["dates"]:
        digest = sha256(b"".join(path[t] for t in sorted(path))).hexdigest()
        assert digest == winner["actions"]
        winners[dates] = path.copy()
        print("matched all pre-installation decisions", dates, digest)


if __name__ == "__main__":
    seal = json.loads((HERE/"seal.json").read_text())
    start, keys, kernel, immediate, dates = setup()
    assert dates == seal["candidate_dates"]
    assert sha256(json.dumps(keys, separators=(",", ":")).encode()).hexdigest() == seal["uninstalled_states"]
    print("raw joint masses over 2048", 387, 205, 1197, 259)
    print("reachable time and belief pairs", sum(map(len, keys.values())))
    check_menus(start, keys, kernel, immediate, dates, seal["date_decisions"])

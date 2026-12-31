"""Independent upper bounds from visible records. No optimizer imports."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path

from observations import (records, first, symbol, weights, error_fraction,
                          increments, posterior_map, START)

SCALE = 1 << 192
HERE = Path(__file__).resolve().parent
MODES = ("N", "R", "L", "AN", "AR", "G")


def encoders(read):
    raw = records(read)
    classes = defaultdict(list)
    for rec, likelihood in raw.items():
        classes[F(*likelihood)].append(rec)
    groups = list(classes.values())
    extremes = list(product((0, 1), repeat=len(groups)))
    reps = "0EXZ" if read == "B" else "0M"
    images = set()
    for code in reps:
        bits = []
        for group in groups:
            bit, = {int(symbol(code, rec)) for rec in group}
            bits.append(bit)
        images.update((tuple(bits), tuple(1-b for b in bits)))
    assert images == set(extremes)
    for bits in product((0, 1), repeat=len(raw)):
        mapping = dict(zip(raw, bits))
        probs = []
        for group in groups:
            p, = {F(sum(mapping[r]*raw[r][h] for r in group),
                    sum(raw[r][h] for r in group)) for h in (0, 1)}
            probs.append(p)
        mixture = [prod(p if b else 1-p for p, b in zip(probs, image)) for image in extremes]
        assert sum(mixture) == 1
        for h in (0, 1):
            truth = sum(mapping[r]*raw[r][h] for r in raw)
            sizes = [sum(raw[r][h] for r in group) for group in groups]
            assert truth == sum(w*sum(b*n for b, n in zip(image, sizes))
                                for w, image in zip(mixture, extremes))
    print(read, len(raw), "records,", 2**len(raw), "maps,", len(reps), "representatives")
    return reps


def geometry():
    states = [(0, 0)]
    ids = {(0, 0): 0}
    sizes, edges = [1], []
    for _ in range(65):
        for i, j in states[len(edges):]:
            moves = []
            for read in "XZB":
                branch = []
                for u, v, left, right in increments(read):
                    key = i+u, j+v
                    if key not in ids:
                        ids[key] = len(states)
                        states.append(key)
                    branch.append((ids[key], left, right))
                moves.append(branch)
            edges.append(moves)
        sizes.append(len(states))
    return states, sizes, edges


def upper(s, graph, seal):
    states, sizes, edges = graph
    cells = []
    for (i, j), moves in zip(states, edges):
        a, b = weights(s, i, j)
        kernel = []
        for read, dst in zip("XZB", moves):
            num, den = error_fraction(s, i, j, read)
            terms = [(k, (a*l+b*r)*(4*(a+b))**2) for k, l, r in dst]
            assert sum(w for k, w in terms) == den
            kernel.append((num*SCALE+den-1, den, terms))
        cells.append((int(a < b), kernel))

    # Round the full expected step up once. Enumerate immediate order
    # with every live read, including ordering for a single sign.
    later = [(0,)*6]*sizes[-1]
    tables = []
    for n in reversed(sizes[2:-1]):
        day = [bytearray() for _ in MODES]
        today = []
        for greedy, kernel in cells[:n]:
            menu = [[] for _ in MODES]
            for r, (loss, den, terms) in enumerate(kernel):
                for m, fee in enumerate((None, 9, 5, None, 9, None)):
                    if (r == 2 and fee is None) or (m == 5 and r != greedy):
                        continue
                    v = (loss+sum(w*later[k][m] for k, w in terms))//den
                    if r == 2:
                        v += fee*(SCALE//32)
                    menu[m].append((v, r))
                    if m == 2:
                        for uninstalled in (3, 4):
                            menu[uninstalled].append((v+SCALE//2, r+4))
            best = []
            for actions, codes in zip(menu, day):
                actions.sort()
                v, r = actions[0]
                assert len(actions) == 1 or actions[1][0]-v > 63
                codes.append(r)
                best.append(v)
            today.append(best)
        tables.append(b"".join(day))
        later = today
    assert sum(sizes[2:-1]) == seal["nodes_per_grid"]
    code = sha256(b"".join(reversed(tables))).hexdigest()
    assert code == seal["grids"][str(s)]["decisions"]
    print("grid", s, "all actions match", code)
    return later


def menu(direction, codes):
    scripts = [[], []]
    for side, turn in enumerate(("AB", "BA")):
        for arm, read in product("NRL", "XZB"):
            if arm == "N" and read == "B":
                continue
            for code in codes[read] if direction in (turn, "both") else "-":
                scripts[side].append(arm+read+code)
    for a, b in product(*scripts):
        if a[:2] != "RB" or b[:2] != "RB":
            yield a, b


def total(law, timing, pair, index, values):
    _, local, loss = first(law, pair)
    cost = int(loss*SCALE)
    assert cost == loss*SCALE
    for (arm, read, code), states in zip(pair, local):
        cost += (code != "-")*(SCALE//16)
        cost += {"R": SCALE//16, "L": SCALE//2, "N": 0}[arm]
        if read == "B":
            cost += {"R": 9, "L": 5}[arm]*(SCALE//32)
        if timing == "adaptive" and arm != "L":
            arm = "A"+arm
        for x, z in states.values():
            s, k = index[F(x, z)]
            cost += F((x+z)*values[s][k][MODES.index(arm)], START)
    return cost


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    seal = json.loads((HERE/"seal.json").read_text())
    codes = {r: encoders(r) for r in "XZB"}
    graph = geometry()
    values = {s: upper(s, graph, seal) for s in (-1, 0, 1)}
    states = graph[0][:graph[1][2]]
    index = {odds: (s, states.index((i, j))) for odds, (s, i, j)
             in posterior_map(states).items()}
    for law in ("common", "independent"):
        opt = []
        for timing in ("fixed", "adaptive"):
            wins = {}
            for d in ("none", "AB", "BA", "both"):
                name = "-".join((law, timing, d))
                costs = {p: total(law, timing, p, index, values) for p in menu(d, codes)}
                best = min(costs.values())
                assert best == costs[tuple(seal["starts"][name])]
                assert min(v-best for v in costs.values() if v > best) > 126
                wins[d] = best
                print(name, "minimizers", sum(v == best for v in costs.values()),
                      "of", len(costs), "floor(1e12 * upper)", best*10**12//SCALE)
            direction = seal["optional"][law+"-"+timing]
            assert all(v-wins[direction] > 126 for d, v in wins.items() if d != direction)
            opt.append(wins[direction])
        gap = (opt[0]-opt[1])*10**14
        floor = (gap-126*10**14)//SCALE
        ceil = -((-gap-126*10**14)//SCALE)
        assert 0 < floor < ceil == floor+1
        print(law, "optional timing gap in 1e-14 units", floor, ceil)


if __name__ == "__main__":
    main()

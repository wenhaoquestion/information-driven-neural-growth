"""Upper bounds by enumerating raw records and all read/order combinations."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"128-synthetic"))
from audit import geometry
from observations import START, records, first, posterior_map, error_fraction, weights

U = 1 << 176
L, IM, D, DR, N, R, IR = range(7)


def solve(s, graph, expected):
    states, sizes, edges = graph
    nodes = []
    for (i, j), paths in zip(states, edges):
        a, b = weights(s, i, j)
        kernel = []
        for r, branch in zip("XZB", paths):
            num, den = error_fraction(s, i, j, r)
            terms = [(k, (x*a+z*b)*(4*(a+b))**2) for k, x, z in branch]
            assert sum(w for k, w in terms) == den
            kernel.append((num*U+den-1, den, terms))
        nodes.append(kernel)

    later = [(0,)*7]*sizes[-1]
    actions, gaps, closest = {}, {}, None
    for day in range(64, 1, -1):
        now = []
        codes = [bytearray() for _ in range(7)]
        difference = []
        for k, kernel in enumerate(nodes[:sizes[day]]):
            menu = [[] for _ in codes]
            buy = [[] for _ in codes]
            for r, (base, den, terms) in enumerate(kernel):
                for mode in (L, IM, D, DR, N, R, IR):
                    if r == 2 and mode in (N, IM, D):
                        continue
                    v = (base+sum(w*later[u][mode] for u, w in terms))//den
                    price = (5 if mode == L else 9)*(U//32) if r == 2 else 0
                    menu[mode].append((v+price, r))
                    if mode == L:
                        for m in (IM, IR, D, DR):
                            if r == 2 and m == D:
                                continue
                            # The current pair is a rental if delivery is pending.
                            fee = 9*(U//32) if m == DR and r == 2 else price
                            buy[m].append((v+fee+U//2, 4+r))
            g = tuple(min(menu[m])[0]-min(buy[m])[0] for m in (IM, D))
            difference.append(g)
            if closest is None or g[1] > closest[0]:
                closest = g[1], day, k
            if day == 64:
                assert all(min(buy[m])[0]-min(menu[m])[0] == U//2 for m in (D, DR))
            row = []
            for m, out in enumerate(codes):
                choices = sorted(menu[m]+buy[m])
                assert choices[1][0]-choices[0][0] > 63
                row.append(choices[0][0])
                out.append(choices[0][1])
            now.append(row)
        later = now
        actions[day] = tuple(map(bytes, codes))
        gaps[day] = difference
    digest = sha256(b"".join(actions[t][m] for t in range(2, 65) for m in range(4))).hexdigest()
    assert digest == expected
    print("offset", s, "private decisions matched", digest)
    print("  nonmember delayed orders across grid", sum(
        code >= 4 for t in actions for code in actions[t][D]))
    print("  largest nonmember margin in 1e-12 units", closest[0]*10**12//U,
          "at", closest[1], "state", closest[2])
    return later, actions, gaps


def scripts(arms):
    for arm, read in product(arms, "XZB"):
        if arm == "N" and read == "B":
            continue
        for symbol in ("-0M" if read != "B" else "-0XZE"):
            yield arm+read+symbol


def openings(values, graph):
    states, sizes, _ = graph
    lookup = {odds: (s, states.index((i, j))) for odds, (s, i, j)
              in posterior_map(states[:sizes[2]]).items()}
    for timing in ("fixed", "immediate", "delayed", "full"):
        bills = {}
        lag = timing == "delayed"
        for a, b in product(scripts("NR" if lag else "NRL"), scripts("NRL")):
            if a[:2] == b[:2] == "RB":
                continue
            _, local, risk = first("common", (a, b))
            for order in ((0, 1) if lag else (0,)):
                total = risk*U+order*U//2
                for side, (arm, read, bit) in enumerate((a, b)):
                    total += (bit != "-")*(U//16)+(arm == "R")*(U//16)+(arm == "L")*(U//2)
                    if read == "B":
                        total += (9 if arm == "R" else 5)*(U//32)
                    m = {"N": N, "R": R, "L": L}[arm]
                    if lag and not side:
                        m = L if order else (D if arm == "N" else DR)
                    if timing == "full" or (timing == "immediate" and not side):
                        m = {N: IM, R: IR, L: L}[m]
                    for x, z in local[side].values():
                        s, k = lookup[F(x, z)]
                        total += F((x+z)*values[s][k][m], START)
                bills[a, b, order] = total
        optimum = min(bills.values())
        winners = sorted(p for p, v in bills.items() if v == optimum)
        assert min(v-optimum for v in bills.values() if v != optimum) > 126
        assert winners[0] == ("NXM", "RBZ", 0)
        ref = "60.438924888703" if timing in ("delayed", "fixed") else "60.429198609152"
        assert abs(optimum/U-F(ref))+F(126, U) < F(1, 2*10**12)
        print(timing, len(bills), winners, "bill in 1e-14 units",
              (optimum-126)*10**14//U, -(-optimum*10**14//U))


def histories(graph, actions, gaps):
    # This comparison starts with the unreduced bit table and uses the raw
    # probabilities on each single-read transition until the first order.
    states, sizes, _ = graph
    odds = {F(*weights(s, i, j)): (s, k)
            for s in (-1, 0) for k, (i, j) in enumerate(states[:sizes[-1]])}
    joint = Counter()
    hist = Counter()
    for world, prior in enumerate((9, 7)):
        for x, z, y, u, v, t in product((-1, 1), repeat=6):
            w = prior*(7 if (x, z)[world] == y else 1)*(7 if (u, v)[world] == t else 1)
            joint[x == y, u != v and v == t] += w
    assert [joint[k] for k in sorted(joint)] == [8*n for n in (387, 205, 1197, 259)]
    for (a, b), mass in joint.items():
        ratio = F(9, 7)*(F(7, 4) if a else F(1, 4))*(F(1, 7) if b else F(5, 3))
        hist[ratio] += F(mass, 16384)
    report = (HERE/"results.txt").read_text().split("delayed_margin\n")[1]
    rows = {}
    for line in report.splitlines():
        t, q, imm, lag, common, code, later, im, dl = line.split()
        assert code == "order-B" and later.startswith("wait-")
        rows[int(t), F(q)] = F(imm), F(lag), F(common), later[-1], im, dl
    # Surviving common histories and the whole no-purchase stream.
    shared = hist.copy()
    matched, purchase, peak = 0, F(0), None
    for day in range(2, 65):
        surviving, nxt = Counter(), Counter()
        for ratio, p in sorted(hist.items()):
            s, k = odds[ratio]
            q = ratio/(1+ratio)
            table = actions[s][day]
            i, d = table[IM][k], table[D][k]
            assert d == table[N][k] < 2
            gap = gaps[s][day][k]
            if peak is None or gap[1] > peak[0]:
                peak = gap[1], day, q, p
            if i != d:
                assert i == 6
                im, dl, common, read, ig, dg = rows[day, q]
                assert im == common == shared[ratio] and dl == p and read == "XZ"[d]
                for x, interval in zip(gap, (ig, dg)):
                    low, high = map(F, interval[1:-1].split(","))
                    assert low <= F(x-63, U) <= F(x+63, U) <= high
                matched += 1
                purchase += common
            for l, r in records("XZ"[d]).values():
                branch = (q*l+(1-q)*r)/32
                dest = ratio*F(l, r)
                nxt[dest] += branch*p
                if i == d:
                    surviving[dest] += branch*shared[ratio]
        shared, hist = surviving, nxt
        assert sum(shared.values())+purchase == sum(hist.values()) == 1
    assert matched == len(rows)
    print("changed decisions verified", matched, "first difference mass", purchase)
    v, t, q, p = peak
    print("closest delayed margin on path, day", t, "belief", q, "mass", p,
          "in 1e-14 units", (v-63)*10**14//U, -((-(v+63)*10**14)//U))


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        expected, path = line.split()
        assert sha256((HERE.parent/path).read_bytes()).hexdigest() == expected
    seal = json.loads((HERE/"seal.json").read_text())
    graph = geometry()
    values, actions, gaps = {}, {}, {}
    for s in (-1, 0, 1):
        values[s], actions[s], gaps[s] = solve(s, graph, seal["actions"][str(s)])
    openings(values, graph)
    histories(graph, actions, gaps)


if __name__ == "__main__":
    main()

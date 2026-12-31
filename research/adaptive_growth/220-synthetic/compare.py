"""Score sealed orders and compare with both grids at both switch prices."""
from fractions import Fraction as F
from itertools import groupby, product
from optimize import HERE, GRID, TARIFFS, BILLION, SCALE, UNIT, Q, G, verify
from replay import controls, BLOCKS, extra, endpoints, dec, interval, ERROR


def evaluate(word, stream, laws):
    pos, paid, score = [0]*3, [0]*3, 0
    for letter in word:
        i = int(letter)-1
        pos[i] += 1
        if pos[i] == 1:
            continue
        a, b = (laws[pos[j]] for j in G if j != i)
        for (g, ask), (p, x) in stream[pos[i]].items():
            if ask:
                w = sum(a[j]*b[k] for j, k in product(G, repeat=2) if g+j+k < 3)
                paid[i] += p*w
                score += x*w
    assert pos == [64]*3
    return F(score, Q*UNIT**3), [F(v, UNIT**3) for v in paid]


def grid(name):
    lines = (GRID/(name+".txt")).read_text().splitlines()
    result = {}
    for b in BLOCKS:
        i = next(i for i, row in enumerate(lines) if row.startswith(f"b {b} "))
        assert int(lines[i].split()[3]) == extra(b)
        result[b] = endpoints(lines[i+2])
    return result


def main():
    seal, data, laws, _, _ = verify()
    base, public, *_ = controls(data[2])
    original, tailored = grid("unchanged"), grid("positioned")
    stream = data[-1][0]
    end = [0]*4
    for a, b, c in product(range(4), repeat=3):
        end[max(0, 3-a-b-c)] += laws[-1][a]*laws[-1][b]*laws[-1][c]
    assert sum(end) == UNIT**3
    print("exit 0..3", *[dec(F(x, UNIT**3)) for x in end])
    exercise = sum(F((3-j)*v, UNIT**3) for j, v in enumerate(end))
    print("grants, spot", dec(exercise), dec(exercise/3))
    for b in BLOCKS:
        word = "".join(str(i+1)*b for _ in range(64//b) for i in G)
        gain, paid = evaluate(word, stream, laws)
        lo, hi = original[b]
        assert lo <= base-gain-ERROR <= base-gain+ERROR <= hi and sum(paid) == exercise
    for rate in TARIFFS:
        plan = seal["plans"][str(rate)]
        word, n = plan["word"], plan["extra"]
        runs = [(i, len(list(group))) for i, group in groupby(word)]
        assert n == len(runs)-3
        print("price in billionths", rate, "extra", n)
        print("runs", " ".join(f"{i}x{size}" for i, size in runs))
        gain, paid = evaluate(word, stream, laws)
        assert sum(paid) == exercise
        price = F(rate, BILLION)
        assert gain-n*price == F(int(plan["numerator"]), SCALE)
        bill = base-gain+n*price
        print("grants", *map(dec, paid))
        print("before changes", interval(base-gain-ERROR, base-gain+ERROR, 18))
        print("switch cost", dec(n*price))
        print("bill", interval(bill-ERROR, bill+ERROR, 18))
        print("saving vs informed", interval(public-bill-ERROR, public-bill+ERROR, 18))
        print("b, saving over common, saving over tailored")
        for b in BLOCKS:
            values = []
            for table in (original, tailored):
                lo, hi = table[b]
                shift = price*extra(b)-bill
                values.append(interval(lo+shift-ERROR, hi+shift+ERROR, 16))
            print(b, *values)
        other = seal["plans"][str(42-rate)]
        other_cost = base-evaluate(other["word"], stream, laws)[0]+price*other["extra"]
        print("saving over other chosen order at this price",
              interval(other_cost-bill-ERROR, other_cost-bill+ERROR, 18))


if __name__ == "__main__":
    main()

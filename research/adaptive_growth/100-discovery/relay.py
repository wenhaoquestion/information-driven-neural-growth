"""A converse when every second send relays the first reception injectively."""
from functools import cache
from fractions import Fraction as Q
import json
from itertools import product
from pathlib import Path

SIGNS = (-1, 1)
PAIRS = list(product(SIGNS, repeat=2))
C = Q(5199, 784)
D = 224**2


def cells():
    # Sort by first occurrence to remove redundant labelings.
    for code in product(range(4), repeat=4):
        if list(dict.fromkeys(code)) == list(range(1+max(code))):
            yield code


def length(part, probs):
    if len(part) <= 2:
        return 0
    if len(part) == 4:
        return 1
    return 1-max(sum(probs[q] for q in c) for c in part)


@cache
def price(t, even, future, closed):
    before = SIGNS if t > 1 else (0,)
    results = []
    for x0, u0 in product(SIGNS, before):
        ps = [Q(4+3*x*x0, 8)*Q(4+3*u*u0, 8) for x, u in PAIRS]
        values = [4*x+81*u for x, u in PAIRS]
        options = []
        for h in cells():
            if closed and (h[0] != h[1] or h[2] != h[3]):
                continue
            groups = [[j for j in range(4) if h[j] == k] for k in set(h)]
            r = 0
            for cell in groups:
                m = sum(ps[j] for j in cell)
                target = sum(ps[j]*values[j] for j in cell)/m
                r += sum(ps[j]*(values[j]-target)**2 for j in cell)
            missed = sum(ps[j] for j in range(4) if h[j] == h[j ^ 2])
            # Even fresh sign needed one hop away now. Odd fresh sign
            # needed three hops away next time, unless service ends here.
            coefficient = 112 if even else (81 if t < 3 else 0)
            addon = Q(7*coefficient**2, 16*D)
            options.append(r/D + length(groups, ps)*Q(1, 20) + missed*(future+addon))
        results.append(min(options))
    return results


def lane(i, mask):
    weight, total = 0, 0
    for t in (3, 2, 1):
        a = price(t, i % 2 == 0, weight, False)
        b = price(t, i % 2 == 0, weight, True)
        if (mask >> ((i+2*t-2) % 6)) & 1:
            total += sum(a)/len(a)
            weight = min(y-x for x, y in zip(a, b))
            assert weight >= 0
        else:
            total += sum(b)/len(b)
            weight = 0
    return total


def main():
    assert len(list(cells())) == 15
    values = [Q(5589, 1024)+Q(m.bit_count(), 8)+sum(lane(i, m) for i in range(6))
              for m in range(64)]
    lower = min(values)
    assert lower > C and lower == values[63]
    gain = Q(7, 32)*(lower-C)
    assert gain < Q(607077, 114688)-Q(2355, 448)
    result = dict(conditional=lower, minimum_saving=gain, storage=values)
    print('Injective relays', lower, 'minimum saving', gain)
    Path("relay.json").write_text(json.dumps(result, default=str, indent=2)+"\n")


if __name__ == '__main__':
    main()

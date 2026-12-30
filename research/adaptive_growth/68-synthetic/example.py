"""Price the short seal by raw enumeration, including both first observations."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
import short


def triples(world):
    for x, z, y in product((-1, 1), repeat=3):
        yield x, z, y, F(7 if (x, z)[world] == y else 1, 32)


def check():
    if not __debug__:
        raise RuntimeError("enable assertions")
    seal = json.loads((short.ROOT/"two.json").read_text())
    assert seal == short.seal()
    rules = {(mask, match, event): (src, F(coef))
             for mask, match, buy, event, src, coef in seal["final"]}
    loss, prob, spend = (defaultdict(F) for _ in range(3))
    for world in range(2):
        for x, z, y, weight in triples(world):
            match = x == y
            prob[match] += weight/2
            for mask in range(4):
                buy = bool(mask & (1 if match else 2))
                event = ("agree" if x == z else "differ") if buy else "hidden"
                src, coef = rules[mask, match, event]
                spend[mask] += weight*buy/2
                for u, v, t, mass in triples(world):
                    err = (t - coef*(u if src == "X" else v))**2
                    loss[mask, match] += err*weight*mass/2
    assert prob == {True: F(11, 16), False: F(5, 16)}
    gain = {}
    for match in (True, False):
        gain[match] = (loss[0, match]-loss[3, match])/prob[match]
        print("match" if match else "miss", "probability", prob[match],
              "later error reduction", gain[match])
    average = sum(prob[m]*gain[m] for m in prob)
    price = F(1, 64)
    assert gain[False] < price < average < gain[True]
    bills = [F(55, 64)+sum(loss[k, m] for m in prob)+price*spend[k] for k in range(4)]
    assert min(range(4), key=bills.__getitem__) == 1
    assert bills[3] < bills[0]
    assert bills[3]-bills[1] == prob[False]*(price-gain[False])
    print("commit threshold", average, "selection saving at 1/64", bills[3]-bills[1])


if __name__ == "__main__":
    check()

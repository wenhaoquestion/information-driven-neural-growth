"""Replay the sealed policies on paired examples. Independent of fit.py."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
from typing import NamedTuple

SEAL = "5c84ed8d6fd75fcb4c325cf96c54c819e84767eb49c31726da1cd24c603d1b81"
MODES = ("One", "Resident", "Split", "1", "2", "Ordered", "Copy")
PRICES = {"main": (256, 128), "free": (0, 0), "fee": (0, 128), "high": (256, 1024)}
REGIMES = ("overall", "shared", "distinct")
SIGNS = (1, -1)
HISTORIES = {"".join(word) for n in (2, 4) for word in product("+-", repeat=n)}


def load():
    raw = Path("policies.json").read_bytes()
    assert sha256(raw).hexdigest() == SEAL
    panel = json.loads(raw)
    for name, digest in panel["inputs"].items():
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    assert set(panel["panels"]) == set(PRICES)
    for key, policy in panel["policies"].items():
        assert sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest() == key
        assert policy["initial"][0] == [1, 2, 2]
        assert set(policy["actions"]) == HISTORIES
    return panel


def pilot_history(d, flips):
    # Build both feature products from the actual residual, in half units.
    h = ""
    products = 0
    for i, flip in enumerate(flips):
        x = SIGNS[i // 2]
        label = max(0, x * d[i % 2] * flip)
        inherited = max(0, x)
        residual = 2 * label - inherited
        features = [max(0, s*x) * residual for s in SIGNS]
        reconstructed = sum(features) + inherited
        assert reconstructed == 2 * label
        h += "+" if (reconstructed > 0) == (x > 0) else "-"
        products += 2 * (2 if i < 2 else 1)  # replay the first pair
    assert products == 12
    return h, products


def valid(units):
    assert 1 <= len(units) <= 2
    for sign, a, b in units:
        assert sign in SIGNS and a in range(5) and b in range(5)


def replay(model, policy, h, d):
    state = policy["initial"]
    valid(state)
    periods = len(state)
    assert periods == (2 if model in ("Resident", "Ordered", "Copy") else 1)
    dates, writes, predictions = [], [], []
    squared = 0
    for t in (1, 2):
        split, slot, new, mask, z = policy["actions"][h[:2*t]]
        valid(new)
        if split:
            assert len(state) == 1
            state = state + [[state[0][0], 0, 0]]
            dates.append(t)
        assert len(state) == len(new) and 0 <= mask < 4 ** len(new)
        changes = [i+1 for i in range(len(new)) if new[i] != state[i]]
        assert changes == ([slot] if slot else [])
        writes.extend(changes)
        state = new
        periods += len(state)
        for j in (0, 1):
            for x2 in (-3, -1, 1, 3):
                # x2 is twice the input. Both predictions and targets use eighths.
                pred = sum(max(0, sign * x2) * (a, b)[j]
                           for i, (sign, a, b) in enumerate(state)
                           if mask & (1 << (2*i + j)))
                assert pred == abs(x2) * z[2*j + int(x2 < 0)]
                predictions.append(pred)
                for flip, weight in [(1, 7), (-1, 1)]:
                    y = 4 * max(0, d[j] * flip * x2)
                    squared += weight * (pred - y)**2
    if model != "Split":
        assert dates == ([int(model)] if model in ("1", "2") else [])
    if model == "Ordered":
        assert writes == sorted(writes)
    # Four predictions, four inputs per prediction, eight flip tickets.
    return F(squared, 4*4*8*64), periods, len(writes), dates, predictions


class Bill(NamedTuple):
    loss: F
    search: F
    changes: F
    storage: F
    fee: F
    periods: F
    writes: F
    early: F
    late: F

    @property
    def total(self):
        return sum(self[:5])


def evaluate(panel, name):
    p = panel["panels"][name]
    assert tuple(p["prices"]) == PRICES[name] and set(p["policies"]) == set(MODES)
    s, f = (F(x, 8192) for x in p["prices"])
    rows = {r: [] for r in REGIMES}
    for d in product(SIGNS, repeat=2):
        regime = "shared" if d[0] == d[1] else "distinct"
        for flips in product(SIGNS, repeat=4):
            mass = F(prod(7 if x == 1 else 1 for x in flips), 4*8**4)
            h, products = pilot_history(d, flips)
            bills, pred = {}, {}
            for m in MODES:
                pol = panel["policies"][p["policies"][m]]
                loss, n, writes, dates, pred[m] = replay(m, pol, h, d)
                bills[m] = Bill(loss, F(products, 8192), F(writes, 256), n*s, len(dates)*f,
                                n, writes, int(1 in dates), int(2 in dates))
            assert pred["Copy"] == pred["Split"]
            assert bills["Copy"].writes <= bills["Split"].writes
            for r in ("overall", regime):
                rows[r].append((mass, bills))

    result = {}
    for r, cases in rows.items():
        mass = sum(w for w, _ in cases)
        assert mass == (1 if r == "overall" else F(1, 2))
        mean = {m: Bill(*(sum(w*b[m][i] for w, b in cases) / mass for i in range(9)))
                for m in MODES}
        for m in MODES:
            paired = sum(w*(b[m].total - b["Split"].total) for w, b in cases) / mass
            assert paired == mean[m].total - mean["Split"].total
        result[r] = mean
    return result


def commit(mean):
    return min(("One", "1", "2"), key=lambda m: (mean[m].total, mean[m].early + mean[m].late,
                                                mean[m].writes))


def report():
    panel = load()
    for name in PRICES:
        if name != "main":
            print()
        bills = evaluate(panel, name)
        fixed_date = commit(bills["overall"])
        print(name, *[F(x, 8192) for x in PRICES[name]], "Commit", fixed_date)
        for regime, group in bills.items():
            print(regime, *Bill._fields, "total", "total_minus_split")
            for m, row in group.items():
                print(m, *row, row.total, row.total-group["Split"].total)


if __name__ == "__main__":
    report()

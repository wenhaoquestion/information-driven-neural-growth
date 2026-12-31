"""Check the sealed actions and pair literal service examples. No fitting imports."""
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
from typing import NamedTuple

SEAL = "b5b9f9162838cb32b40ab4bbfe86913863a31d751111375975fa0430c83608f6"
SHAPES = [(4, 0), (0, 4)] + [(4, i) for i in range(1, 5)] + [(i, 4) for i in range(1, 4)]
MODELS = ("One", "Resident", "Early", "Late", "Split")
H = F(3, 224)
Q = F(1, 8192)
ZERO = F(0)


def read():
    raw = Path("policies.json").read_bytes()
    assert sha256(raw).hexdigest() == SEAL
    data = json.loads(raw)
    for f, digest in data["inputs"].items():
        assert sha256(Path(f).read_bytes()).hexdigest() == digest
    for d in ("original", "expanded"):
        for k, p in data[d]["policies"].items():
            assert sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() == k
            assert len(p["actions"]) == 20
    return data


def decode(i):
    a, b = SHAPES[i//25]
    return a, b, i//5 % 5, i % 5


def pilots(d, flips, n):
    history = ""
    products = 0
    for i, f in enumerate(flips):
        x = 1 if i < 2 else -1
        y = max(0, d[i % 2]*f*x)
        inherited = max(0, x)
        residual = 2*y - inherited
        scores = [(a*max(0, x) + b*max(0, -x))*residual for a, b in SHAPES[:n]]
        products += len(scores)*(2 if i < 2 else 1)
        label = sum(scores[:2])//4 + inherited
        assert label == 2*y
        history += "+" if (label > 0) == (x > 0) else "-"
    assert products == n*6
    return history


@cache
def cases(n):
    result = []
    signs = (1, -1)
    for d in product(signs, repeat=2):
        for flips in product(signs, repeat=4):
            w = prod(7 if f == 1 else 1 for f in flips)
            result.append((d, pilots(d, flips, n), w))
    assert sum(w for _, _, w in result) == 4*8**4
    return result


class Counts(NamedTuple):
    loss: F
    changes: F
    periods: F
    early: F
    late: F

    def bill(self, n, h=ZERO, q=ZERO):
        assert n == 9 or h == q == 0
        return (self.loss, self.changes/256, self.periods/32, (self.early+self.late)/64,
                12*Q, h*self.periods, 6*(n-2)*q)

    def total(self, *args):
        return sum(self.bill(*args))


def path(n, p, d, h, model):
    state = [12, p["preload"]]
    assert (state[1] is not None) == (model == "Resident")
    periods = 1 + int(state[1] is not None)
    if periods == 2:
        assert 0 <= state[1] < n*25
    changes = error = 0
    dates = []
    for t in (1, 2):
        split, slot, after, mask, z = p["actions"][h[:2*t]]
        if split:
            assert state[1] is None
            state = [state[0], 25*(state[0]//25)]
            dates.append(t)
        width = 1 + int(state[1] is not None)
        assert len(after) == 2 and (after[1] is None) == (width == 1)
        assert all(0 <= i < n*25 for i in after[:width])
        changed = [j+1 for j in range(width) if state[j] != after[j]]
        assert changed == ([slot] if slot else [])
        changes += len(changed)
        assert 0 <= mask < 4**width
        periods += width
        state = after
        for j in range(2):
            for x in (-3, -1, 1, 3):  # twice the input
                pred = 0
                for k, i in enumerate(state[:width]):
                    a, b, u, v = decode(i)
                    if mask & (1 << (2*k+j)):
                        pred += (a*max(0, x) + b*max(0, -x)) * (u, v)[j]
                assert pred == abs(x)*z[2*j + int(x < 0)]
                for f, w in ((1, 7), (-1, 1)):
                    target = 16*max(0, d[j]*f*x)
                    error += w*(pred-target)**2
    if model in ("One", "Resident", "Early", "Late"):
        assert dates == {"Early": [1], "Late": [2]}.get(model, [])
    if model == "Wait":
        assert 1 not in dates
    return Counts(F(error, 32**2*4*8*4), F(changes), F(periods), F(1 in dates), F(2 in dates))


def select(data, h):
    if str(h) in data["split"]:
        return data["split"][str(h)]
    boundaries = list(map(F, data["cuts"]))
    a, b = next((a, b) for a, b in zip(boundaries, boundaries[1:]) if a < h < b)
    return data["split"][str((a+b)/2)]


def replay(data, n, h=ZERO, group="all", prefix=""):
    keys = dict(data["models"], Split=select(data, h))
    plans = {m: data["policies"][k] for m, k in keys.items()}
    if len(prefix) == 4:
        for i, actions in enumerate(data["forced"]):
            assert actions[prefix[:2]] == plans["Split"]["actions"][prefix[:2]]
            assert actions[prefix][0] == bool(i)
            plans[("Keep", "Create")[i]] = {"preload": None, "actions": actions}
    rows = []
    for d, history, w in cases(n):
        if group not in ("all", "shared" if d[0] == d[1] else "distinct"):
            continue
        if history.startswith(prefix):
            rows.append((w, {m: path(n, p, d, history, m) for m, p in plans.items()}))
    mass = sum(w for w, _ in rows)
    means = {m: Counts(*(sum(w*r[m][i] for w, r in rows)/mass for i in range(5))) for m in plans}
    for m, c in means.items():
        paired = sum(w*(r[m].total(n, h) - r["Split"].total(n, h)) for w, r in rows)/mass
        assert paired == c.total(n, h) - means["Split"].total(n, h)
    return F(mass, 4*8**4), means


def date(g, n, h):
    return min(("One", "Early", "Late"), key=lambda m: (g[m].total(n, h),
                                                        g[m].early+g[m].late, g[m].changes))


def prior(group, g):
    lines = Path("../232-synthetic/results.txt").read_text().splitlines()
    index = next(i for i, x in enumerate(lines) if x.startswith(group.replace("all", "overall")))
    for line in lines[index+1:index+6]:
        key, *numbers = line.split()
        m = {"1": "Early", "2": "Late"}.get(key, key)
        b = g[m]
        loss, change, storage, fee, search, _, _ = b.bill(2)
        assert list(map(F, numbers)) == [loss, search, change, storage, fee, b.periods,
                                         b.changes, b.early, b.late, b.total(2),
                                         b.total(2)-g["Split"].total(2)]


def report(data, n, h, q):
    print("shapes", n, "h", h, "q", q)
    for group in ("all", "shared", "distinct"):
        mass, g = replay(data, n, h, group)
        if n == 2:
            prior(group, g)
        if group == "all":
            committed = date(g, n, h)
        print(group, mass, "loss writes storage fee search extra_storage extra_search",
              "total minus_split periods changes early late")
        for m in MODELS:
            b = g[m]
            print(m, *b.bill(n, h, q), b.total(n, h, q),
                  b.total(n, h, q)-g["Split"].total(n, h, q), b.periods, b.changes, b.early, b.late)
        print("Commit", committed, g[committed].total(n, h, q)-g["Split"].total(n, h, q))


def diagnostic(data, n):
    for word in ("++--", "--++", "+-", "-+"):
        mass, g = replay(data, n, prefix=word)
        print("conditional episode", word, "mass", mass, "loss total minus_split decision")
        labels = ("Keep", "Create") if len(word) == 4 else ("Wait", "Early")
        for m in ("One", "Resident", *labels, "Split"):
            if m in ("Keep", "Create"):
                act = data["forced"][int(m == "Create")][word]
            else:
                digest = select(data, ZERO) if m == "Split" else data["models"][m]
                act = data["policies"][digest]["actions"][word]
            print(m, g[m].loss, g[m].total(n), g[m].total(n)-g["Split"].total(n), act)


if __name__ == "__main__":
    panel = read()
    for menu, count in (("original", 2), ("expanded", 9)):
        data = panel[menu]
        report(data, count, ZERO, ZERO)
        diagnostic(data, count)
        if count == 9:
            for h, q in [(H, ZERO), (ZERO, Q), (H, Q)]:
                report(data, count, h, q)

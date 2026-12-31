"""Read the seal and score literal predictions, using the original service inputs."""
from fractions import Fraction as F
from itertools import product
from hashlib import sha256
from math import prod
from pathlib import Path
from typing import NamedTuple
import json

SEAL = "e8b72cc8250b56b6edc9a54dde1f6291e54ccd11c843ec5987c13b8f2336a7f3"
SIGNS = ("++", "+-", "-+", "--")
SHAPES = [(4, 0), (0, 4)] + [(4, i) for i in range(1, 5)] + [(i, 4) for i in range(1, 4)]
MODELS = ("One", "Resident", "Early", "Late", "Adaptive")
DATES = ("One", "Early", "Late")
GROUPS = ("all", "shared", "distinct", "+-", "-+")
G = F(1, 256)
HIGH = F(1, 112)


def read():
    raw = Path("policies.json").read_bytes()
    assert sha256(raw).hexdigest() == SEAL
    data = json.loads(raw)
    for name, digest in data["inputs"].items():
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    for digest, policy in data["policies"].items():
        assert sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest() == digest
        assert len(policy["actions"]) == 20
    return data


def decode(i):
    return *SHAPES[i//25], i//5 % 5, i % 5


def draws():
    for directions in product((1, -1), repeat=2):
        for noise in product((1, -1), repeat=4):
            history = ""
            products = 0
            for i, flip in enumerate(noise):
                x = 1 if i < 2 else -1
                target = max(0, directions[i % 2]*flip*x)
                inherited = max(0, x)
                residual = 2*target-inherited
                scores = [(a*max(0, x)+b*max(0, -x))*residual for a, b in SHAPES]
                products += 2*(2 if i < 2 else 1)
                label = sum(scores[:2])//4 + inherited
                assert label == 2*target
                history += "+" if (label > 0) == (x > 0) else "-"
            assert products == 12
            yield directions, history, prod(7 if s == 1 else 1 for s in noise)


class Bill(NamedTuple):
    loss: F
    periods: F
    writes: F
    flips: F
    early: F
    late: F

    def parts(self, r=0, g=G):
        return (self.loss, F(self.periods, 32), F(self.writes, 256), F(self.early+self.late, 64),
                F(12, 8192), 3*r, self.flips*g)

    def total(self, r=0, g=G):
        return sum(self.parts(r, g))

    def key(self, r=0, g=G):
        return self.total(r, g), self.early+self.late, self.writes, self.flips


def path(p, menu, model, directions, word):
    state = [12, p["preload"]]
    assert (state[1] is not None) == (model == "Resident")
    if state[1] is not None:
        assert 0 <= state[1] < 225
    periods = 1 + int(state[1] is not None)
    prior = "++"
    dates = []
    flips = writes = squared = 0
    for t in (1, 2):
        s, create, slot, after, mask, z = p["actions"][word[:2*t]]
        assert s in SIGNS and (menu not in SIGNS or s == menu)
        flips += sum(a != b for a, b in zip(prior, s))
        prior = s
        if create:
            assert state[1] is None
            state = [state[0], 25*(state[0]//25)]
            dates.append(t)
        width = 1 + int(state[1] is not None)
        assert len(after) == 2 and (after[1] is None) == (width == 1)
        assert all(0 <= i < 225 for i in after[:width]) and 0 <= mask < 4**width
        changed = [k+1 for k in range(width) if after[k] != state[k]]
        assert changed == ([slot] if slot else [])
        state = after
        writes += len(changed)
        periods += width
        for j in range(2):
            for x in (-3, -1, 1, 3):  # twice the original input
                signed = x if s[j] == "+" else -x
                pred = 0
                for k, index in enumerate(state[:width]):
                    a, b, u, v = decode(index)
                    if mask & (1 << (2*k+j)):
                        pred += (u, v)[j]*(a*max(0, signed)+b*max(0, -signed))
                assert pred == z[2*j + int(x < 0)]*abs(x)
                for flip, weight in ((1, 7), (-1, 1)):
                    y = 16*max(0, x*directions[j]*flip)
                    squared += weight*(pred-y)**2
    if model in (*DATES, "Resident"):
        assert dates == {"Early": [1], "Late": [2]}.get(model, [])
    if model == "Wait":
        assert 1 not in dates
    return Bill(F(squared, 4*4*8*32**2), periods, writes, flips, int(1 in dates), int(2 in dates))


def evaluate(panel):
    groups = {k: [] for k in GROUPS}
    for d, word, mass in draws():
        scores = {key: path(panel["policies"][key], menu, model, d, word)
                  for menu, plans in panel["menus"].items() for model, key in plans.items()}
        for group in ("all", "shared" if d[0] == d[1] else "distinct", word[:2]):
            if group in groups:
                groups[group].append((mass, scores))
    means = {}
    for group, cases in groups.items():
        denom = sum(w for w, _ in cases)
        assert denom == {"all": 16384, "shared": 8192, "distinct": 8192}.get(group, 4096)
        means[group] = {k: Bill(*(sum(w*b[k][i] for w, b in cases)*F(1, denom)
                                  for i in range(6))) for k in panel["policies"]}
    return means, groups


def check_prior(panel, means):
    prior = Path("../244-synthetic")
    old = json.loads((prior/"policies.json").read_bytes())["expanded"]
    lines = (prior/"results.txt").read_text().split("shapes 9 h 0 q 0\n")[1].splitlines()
    for model, key in panel["menus"]["++"].items():
        digest = old["split"]["0"] if model == "Adaptive" else old["models"][model]
        policy = panel["policies"][key]
        ref = old["policies"][digest]
        assert ref["preload"] == policy["preload"]
        assert ref["actions"] == {w: row[1:] for w, row in policy["actions"].items()}
    for group in GROUPS[:3]:
        index = next(i for i, row in enumerate(lines) if row.startswith(group+" "))
        for line in lines[index+1:index+6]:
            name, *values = line.split()
            model = "Adaptive" if name == "Split" else name
            b = means[group][panel["menus"]["++"][model]]
            ref = means[group][panel["menus"]["++"]["Adaptive"]]
            loss, storage, writes, creation, search, _, _ = b.parts()
            assert list(map(F, values)) == [loss, writes, storage, creation, search, 0, 0,
                                             b.total(), b.total()-ref.total(), b.periods,
                                             b.writes, b.early, b.late]


def report(panel, means, groups, menu, r):
    g = G if menu == "paid" else F(0)
    keys = panel["menus"]
    choices = panel["choices"][menu + str(int(bool(r)))]
    print("flip", g, "reservation", r)
    chosen = {}
    for model, (s, date) in choices.items():
        dates = DATES if model == "Commit" else (model,)
        options = [(means["all"][keys[k][m]].key(r if k == menu else 0, g), k, m)
                   for k in ("++", menu) for m in dates]
        assert (s, date) == min(options, key=lambda x: x[0])[1:]
        chosen[model] = (keys[s][date], r if s == menu else 0)
    for group in GROUPS[:3]:
        print(group, "menu date loss storage writes creation search reservation flips",
              "total minus_adaptive periods write_count flip_count early late")
        ref, charge = chosen["Adaptive"]
        cases = groups[group]
        for m in (*MODELS, "Commit"):
            k, fee = chosen[m]
            b = means[group][k]
            gap = b.total(fee, g) - means[group][ref].total(charge, g)
            paired = sum(w*(row[k].total(fee, g) - row[ref].total(charge, g)) for w, row in cases)
            assert paired == gap*sum(w for w, _ in cases)
            print(m, *choices[m], *b.parts(fee, g), b.total(fee, g), gap, *b[1:])


def controls(panel, means):
    for menu in (*SIGNS, "paid", "free"):
        g = 0 if menu == "free" else G
        keys = panel["menus"][menu]
        print("branch", menu, "excluding reservation, loss periods writes flips early late",
              "total_paid_or_menu total_free_at_same_actions")
        for m in (*MODELS, "Wait"):
            b = means["all"][keys[m]]
            print(m, *b, b.total(0, g), b.total(0, 0))
            if menu in SIGNS:
                ref = means["all"][panel["menus"]["++"][m]]
                assert b.total(0, 0) == ref.total() and b.flips == menu.count("-")
        for h in GROUPS[3:]:
            row = means[h]
            one, wait, early, adaptive = [row[keys[m]].total(0, g)
                                          for m in ("One", "Wait", "Early", "Adaptive")]
            assert adaptive == min(wait, early)
            print(h, "One Wait Early Adaptive Wait-Early", one, wait, early, adaptive, wait-early)


if __name__ == "__main__":
    data = read()
    means, groups = evaluate(data)
    check_prior(data, means)
    controls(data, means)
    for mode, r in product(("paid", "free"), (F(0), HIGH)):
        report(data, means, groups, mode, r)

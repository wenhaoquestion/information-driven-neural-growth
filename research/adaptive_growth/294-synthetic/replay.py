"""Replay the seal on original service inputs, including every extra evaluation."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
from typing import NamedTuple

SEAL = "77ca9cef12e80c59864214c012523e504ce16fdc8693f70fb30d5b2a443c6757"
PRIOR = Path("../281-synthetic")
RULES = ("control", "substitute", "sum")
SHAPES = [(4, 0), (0, 4)] + [(4, j) for j in range(1, 5)] + [(j, 4) for j in range(1, 4)]
PAIRS = ("++", "+-", "-+", "--")
MODELS = ("One", "Resident", "Early", "Late", "Wait", "Adaptive")
DATES = ("One", "Early", "Late")
GROUPS = ("all", "agree", "conflict", *PAIRS, "shared", "distinct")
RENT = F(1, 112)


def read():
    raw = Path("policies.json").read_bytes()
    assert sha256(raw).hexdigest() == SEAL
    p = json.loads(raw)
    for name, digest in p["inputs"].items():
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    for line in Path("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        assert sha256((Path("..")/name).read_bytes()).hexdigest() == digest
    for digest, plan in p["policies"].items():
        assert sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest() == digest
        assert set(plan["actions"]) == {*PAIRS, *(x+y for x in PAIRS for y in PAIRS)}
        assert len(plan["enable"]) == len(set(plan["enable"]))
        assert set(plan["enable"]) <= plan["actions"].keys()
    return p


class Bill(NamedTuple):
    loss: F
    periods: F
    writes: F
    flips: F
    early: F
    late: F
    reserve: F
    first: F
    second: F

    extra1: F
    extra2: F
    summed: F

    def parts(self):
        return (self.loss, F(self.periods, 32), F(self.writes, 256), F(self.early+self.late, 64),
                F(12, 8192), 3*RENT*self.reserve, F(self.flips, 256),
                F(self.first+self.second, 64), RENT*(2*self.first+self.second),
                F(self.extra1+self.extra2, 64))

    def total(self):
        return sum(self.parts())

    def key(self):
        return self.total(), self.early+self.late, self.writes, self.flips


def draws():
    for d in product((-1, 1), repeat=2):
        for noise in product((-1, 1), repeat=4):
            word = ""
            for i, f in enumerate(noise):
                x = 1 if i < 2 else -1
                label = max(0, d[i % 2]*f*x)
                residual = 2*label-max(0, x)
                seen = residual+max(0, x)
                word += "+" if (seen > 0) == (x > 0) else "-"
            yield d, word, prod(7 if f == 1 else 1 for f in noise)


def path(plan, rule, mode, model, arm, d, word):
    reserved = mode == "reserved"
    prior, enabled = "++", reserved
    state = [12, plan["preload"]]
    assert (state[1] is not None) == (model == "Resident")
    if state[1] is not None:
        assert 0 <= state[1] < 225
    periods = 1+int(state[1] is not None)
    installs, creates, extra = [], [], []
    flips = writes = squared = summed = 0
    for t in (1, 2):
        h = word[:2*t]
        signs, create, slot, after, m, coeff, e = plan["actions"][h]
        if create:
            assert state[1] is None
            state = [state[0], 25*(state[0]//25)]
            creates.append(t)
        n = 1+int(state[1] is not None)
        assert len(after) == 2 and (after[1] is None) == (n == 1)
        assert all(0 <= x < 225 for x in after[:n])
        assert 0 <= m < 4**n and 0 <= e < 4**n
        assert rule != "control" or e == 0
        assert rule != "substitute" or not (m & e)
        extra.append(e.bit_count())
        summed += (m & e).bit_count()
        periods += n
        install = h in plan["enable"]
        if t == 1 and arm:
            assert install == (arm == 2)
        if install:
            assert not enabled
            installs.append(t)
            enabled = True
        assert signs in PAIRS and (enabled or signs == "++")
        changes = [j+1 for j in range(n) if state[j] != after[j]]
        assert changes == ([slot] if slot else [])
        f = sum(a != b for a, b in zip(signs, prior))
        assert f + len(changes) + install <= 1
        flips += f
        writes += len(changes)
        prior, state = signs, after
        for j in range(2):
            for x in (-3, -1, 1, 3):  # twice the original input
                y = x if signs[j] == "+" else -x
                pred = 0
                for i, index in enumerate(state[:n]):
                    a, b = SHAPES[index//25]
                    weight = (index//5 % 5, index % 5)[j]
                    for mask, signed in ((m, y), (e, -y)):
                        if mask & (1 << (2*i+j)):
                            pred += weight*(a*max(0, signed)+b*max(0, -signed))
                assert pred == coeff[2*j+int(x < 0)]*abs(x)
                for z, w in ((1, 7), (-1, 1)):
                    label = 16*max(0, d[j]*z*x)
                    squared += w*(label-pred)**2
    if model in (*DATES, "Resident"):
        assert creates == {"Early": [1], "Late": [2]}.get(model, [])
    if model == "Wait":
        assert 1 not in creates
    return Bill(F(squared, 4*4*8*32**2), periods, writes, flips,
                int(1 in creates), int(2 in creates), int(reserved),
                int(1 in installs), int(2 in installs), *extra, summed)


def evaluate(p):
    groups = {g: [] for g in GROUPS}
    for d, word, mass in draws():
        history = word[:2]
        scores = {}
        for rule, menus in p["menus"].items():
            for mode, models in menus.items():
                for model, keys in models.items():
                    for arm, k in enumerate(keys):
                        scores[rule, mode, model, arm] = path(
                            p["policies"][k], rule, mode, model, arm, d, word)
        for g in ("all", "shared" if d[0] == d[1] else "distinct", history,
                  "agree" if history[0] == history[1] else "conflict"):
            groups[g].append((mass, scores))
    means = {}
    for g, cases in groups.items():
        den = sum(w for w, _ in cases)
        assert den == (16384 if g == "all" else 4096 if g in PAIRS else 8192)
        means[g] = {k: Bill(*(F(sum(w*b[k][i] for w, b in cases), den) for i in range(len(Bill._fields))))
                    for k in cases[0][1]}
    return means, groups


def paired(cases, i, j):
    return sum(w*(b[i].total()-b[j].total()) for w, b in cases)/sum(w for w, _ in cases)


def selected(p, rule, m):
    return rule, *p["choices"][rule][m], 0


def control(p, means):
    old = json.loads((PRIOR/"policies.json").read_text())
    assert old["choices"]["consumes"] == p["choices"]["control"]
    n = 0
    for mode, menu in p["menus"]["control"].items():
        for m, keys in menu.items():
            assert len(keys) == len(old["menus"][mode][m])
            for i, k in enumerate(keys):
                ref = old["policies"][old["menus"][mode][m][i]]
                expected = {h: row+[0] for h, row in ref["actions"].items()}
                assert p["policies"][k] == {**ref, "actions": expected}
                n += len(expected)
    rows = (PRIOR/"results.txt").read_text().splitlines()
    for g in GROUPS:
        start = next(i for i, x in enumerate(rows) if x.startswith("consumes "+g+" mode "))
        for line in rows[start+1:start+8]:
            m, mode, date, *nums = line.split()
            k = selected(p, "control", m)
            assert k[1:3] == (mode, date)
            b = means[g][k]
            ref = means[g][selected(p, "control", "Adaptive")]
            assert list(map(F, nums)) == [*b.parts()[:9], b.total(), b.total()-ref.total(), 0,
                                          b.early, b.late, b.first, b.second]
    print("Control matched", n, "actions and 63 itemized bills from #288")


def report(p, means, groups):
    for rule in RULES:
        for m in (*MODELS, "Commit"):
            dates = DATES if m == "Commit" else (m,)
            options = [(rule, mode, d, 0) for mode in ("consumes", "reserved") for d in dates]
            assert selected(p, rule, m) == min(options, key=lambda t: means["all"][t].key())
        for g in GROUPS:
            print(rule, g, "mode date loss slots writes creation search advance flips enable rent",
                  "evaluations total minus_adaptive minus_control create1 create2 install1 install2",
                  "extra1 extra2 summed")
            for m in (*MODELS, "Commit"):
                k = selected(p, rule, m)
                b = means[g][k]
                gaps = []
                for other in (selected(p, rule, "Adaptive"), selected(p, "control", m)):
                    gap = paired(groups[g], k, other)
                    assert gap == b.total()-means[g][other].total()
                    gaps.append(gap)
                print(m, *k[1:3], *b.parts(), b.total(), *gaps, b.early, b.late, b.first, b.second,
                      b.extra1, b.extra2, b.summed)

    for rule in RULES:
        for g in ("all", *PAIRS):
            print(rule, g, "unreserved defer install_now reserved unreserved_extra reserved_extra")
            for m in MODELS:
                off, later, now = [means[g][rule, "consumes", m, a] for a in range(3)]
                on = means[g][rule, "reserved", m, 0]
                if g != "all":
                    assert off.key() == min(later.key(), now.key())
                print(m, off.total(), later.total(), now.total(), on.total(),
                      off.extra1+off.extra2, on.extra1+on.extra2)


if __name__ == "__main__":
    panel = read()
    means, groups = evaluate(panel)
    control(panel, means)
    report(panel, means, groups)

"""Replay the sealed contracts using the released literal service scorer."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from typing import NamedTuple


SEAL = "208761f93c69288a000a3096e5c22e7567ec7048bdd05de55b37bad81229c4ea"
PRIOR = Path("../268-synthetic")
RULES = ("advance", "outside", "consumes")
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

    def parts(self):
        return (self.loss, F(self.periods, 32), F(self.writes, 256), F(self.early+self.late, 64),
                F(12, 8192), 3*RENT*self.reserve, F(self.flips, 256),
                F(self.first+self.second, 64), RENT*(2*self.first+self.second))

    def total(self):
        return sum(self.parts())

    def key(self):
        return self.total(), self.early+self.late, self.writes, self.flips


def score(literal, plan, mode, model, arm, d, word):
    # The released scorer verifies the clone, actual tuple changes and masks.
    # Check access and the shared opportunity independently at both prefixes.
    reserved = mode == "reserved"
    prior, enabled = "++", reserved
    dates = []
    for t in (1, 2):
        h = word[:2*t]
        signs, _, slot, *_ = plan["actions"][h]
        install = h in plan["enable"]
        if t == 1 and arm:
            assert install == (arm == 2)
        if install:
            assert not enabled and mode in ("outside", "consumes")
            enabled = True
            dates.append(t)
        assert enabled or signs == "++"
        flips = sum(a != b for a, b in zip(signs, prior))
        assert flips + bool(slot) + (install and mode == "consumes") <= 1
        prior = signs
    core = literal(plan, mode, model, d, word)
    return Bill(*core, int(reserved), int(1 in dates), int(2 in dates))


def evaluate(p):
    old = run_path("../256-synthetic/replay.py")
    groups = {g: [] for g in GROUPS}
    for d, word, mass in old["draws"]():
        history = word[:2]
        scores = {}
        for mode, menu in p["menus"].items():
            for model, keys in menu.items():
                for arm, k in enumerate(keys):
                    scores[mode, model, arm] = score(old["path"], p["policies"][k], mode,
                                                     model, arm, d, word)
        for g in ("all", "shared" if d[0] == d[1] else "distinct", history,
                  "agree" if history[0] == history[1] else "conflict"):
            groups[g].append((mass, scores))
    means = {}
    for g, cases in groups.items():
        den = sum(w for w, _ in cases)
        assert den == (16384 if g == "all" else 4096 if g in PAIRS else 8192)
        means[g] = {k: Bill(*(F(sum(w*b[k][i] for w, b in cases), den) for i in range(9)))
                    for k in cases[0][1]}
    return means, groups


def paired(cases, i, j):
    return sum(w*(b[i].total()-b[j].total()) for w, b in cases)/sum(w for w, _ in cases)


def controls(p, means):
    prior = json.loads((PRIOR/"policies.json").read_text())
    names = {"reserved": "shared", "advance": "decline"}
    for mode, name in names.items():
        for m in MODELS:
            plan = p["policies"][p["menus"][mode][m][0]]
            ref = prior["policies"][prior["menus"][name][m]]
            assert plan == {**ref, "enable": []}
    rows = (PRIOR/"results.txt").read_text().split("rule shared reservation 1/112\n")[1].splitlines()
    for group in ("all", "shared", "distinct"):
        start = next(i for i, row in enumerate(rows) if row.startswith(group+" "))
        for line in rows[start+1:start+7]:
            m, name, date, *nums = line.split()
            mode, picked = p["choices"]["advance"][m]
            assert (names[mode], picked) == (name, date)
            b = means[group][mode, date, 0]
            ref = means[group][*p["choices"]["advance"]["Adaptive"], 0]
            assert list(map(F, nums)) == [*b.parts()[:7], b.total(), b.total()-ref.total(), *b[1:6]]
    print("Control matched 240 actions and 18 itemized rows at 1/112")


def report(p, means, groups):
    selected = {}
    for rule in RULES:
        for m in (*MODELS, "Commit"):
            options = [(mode, date, 0) for mode in (rule, "reserved")
                       for date in (DATES if m == "Commit" else (m,))]
            k = min(options, key=lambda t: means["all"][t].key())
            assert list(k[:2]) == p["choices"][rule][m]
            selected[rule, m] = k
        for g in GROUPS:
            ref = selected[rule, "Adaptive"]
            print(rule, g, "mode date loss slots writes creation search advance flips enable rent",
                  "total minus_adaptive minus_control create1 create2 install1 install2")
            for m in (*MODELS, "Commit"):
                k = selected[rule, m]
                b = means[g][k]
                diffs = []
                for other in (ref, selected["advance", m]):
                    gap = paired(groups[g], k, other)
                    assert gap == b.total() - means[g][other].total()
                    diffs.append(gap)
                print(m, *k[:2], *b.parts(), b.total(), *diffs, b.early, b.late, b.first, b.second)

    for rule in RULES[1:]:
        for g in PAIRS:
            print(rule, g, "unreserved defer install defer_minus_install chosen reserve_instead")
            for m in MODELS:
                k, i, j = [(rule, m, arm) for arm in range(3)]
                b, defer, install = (means[g][x] for x in (k, i, j))
                assert b.key() == min(defer.key(), install.key())
                gap = paired(groups[g], i, j)
                assert gap == defer.total() - install.total()
                print(m, defer.total(), install.total(), gap, b.total(),
                      means[g]["reserved", m, 0].total())


if __name__ == "__main__":
    panel = read()
    means, groups = evaluate(panel)
    controls(panel, means)
    report(panel, means, groups)

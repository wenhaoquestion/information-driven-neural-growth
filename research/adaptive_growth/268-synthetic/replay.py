"""Validate all change constraints and pair the sealed bills on literal examples."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from runpy import run_path

SEAL = "a6449ceacab84ce1b29d00a4890ef1a5ea952c1b881a7f0f6324f3a5598291be"
PRIOR = Path("../256-synthetic")
assert sha256((PRIOR/"replay.py").read_bytes()).hexdigest() == (
    "f6bf397d7ac5ee0331fb10b5351f10a1fc646e7fd34515cec2d49e2a778700e8")
old = run_path(str(PRIOR/"replay.py"))
MODELS, DATES, HIGH, GROUPS = (old[k] for k in ("MODELS", "DATES", "HIGH", "GROUPS"))
RULES = ("shared", "fused", "independent")


def read():
    raw = Path("policies.json").read_bytes()
    assert sha256(raw).hexdigest() == SEAL
    panel = json.loads(raw)
    for name, digest in panel["inputs"].items():
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    for digest, p in panel["policies"].items():
        assert sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() == digest
        assert len(p["actions"]) == 20
    return panel


def usage(p, rule):
    # Check the limit from the prior signs and actual changed slot. The
    # literal replay separately reconstructs writes from consecutive states.
    used = set()
    for k, (s, _, slot, _, _, _) in p["actions"].items():
        prev = "++" if len(k) == 2 else p["actions"][k[:2]][0]
        f = sum(a != b for a, b in zip(prev, s))
        w = int(slot != 0)
        assert w <= 1
        if rule == "decline":
            assert f == 0
        elif rule == "shared":
            assert f+w <= 1
        elif rule == "fused":
            assert f <= 1
        else:
            assert rule == "independent" and f <= 2
        used.add((f, w))
    return sorted(used)


def evaluate(p):
    for rule, models in p["menus"].items():
        for digest in models.values():
            usage(p["policies"][digest], rule)
    # The pinned scorer loops over all four directions and 16 pilot noise
    # patterns. It recomputes each prediction at four inputs and both flips.
    return old["evaluate"](p)


def prior_check(p, means):
    prior = json.loads((PRIOR/"policies.json").read_bytes())
    for rule, name in (("decline", "++"), ("independent", "paid")):
        assert p["menus"][rule] == prior["menus"][name]
        for digest in p["menus"][rule].values():
            assert p["policies"][digest] == prior["policies"][digest]
    text = (PRIOR/"results.txt").read_text()
    for high, r in enumerate((0, HIGH)):
        rows = text.split(f"flip 1/256 reservation {r}\n")[1].splitlines()
        for group in GROUPS[:3]:
            start = next(i for i, row in enumerate(rows) if row.startswith(group+" "))
            for line in rows[start+1:start+7]:
                m, name, date, *numbers = line.split()
                rule = "decline" if name == "++" else "independent"
                assert p["choices"]["independent"+str(high)][m] == [rule, date]
                b = means[group][p["menus"][rule][date]]
                fee = 0 if rule == "decline" else r
                ref = means[group][p["menus"]["independent"]["Adaptive"]]
                assert list(map(F, numbers)) == [*b.parts(fee), b.total(fee),
                                                 b.total(fee)-ref.total(r), *b[1:]]


def paired(cases, first, second):
    i, a = first
    j, b = second
    return sum(w*(scores[i].total(a)-scores[j].total(b)) for w, scores in cases) / sum(
        w for w, _ in cases)


def branches(panel, means, groups):
    for menu in ("decline", *RULES):
        keys = panel["menus"][menu]
        print(menu, "before reservation fee")
        for h in ("all", "+-", "-+"):
            print(h, "loss storage writes creation search reservation flips total",
                  "minus_Adaptive periods writes flips early late")
            for m in (*MODELS, "Wait"):
                b = means[h][keys[m]]
                gap = paired(groups[h], (keys[m], 0), (keys["Adaptive"], 0))
                assert gap == b.total() - means[h][keys["Adaptive"]].total()
                print(m, *b.parts(), b.total(), gap, *b[1:])
            if h != "all":
                a = means[h][keys["Adaptive"]]
                assert a.total() == min(means[h][keys[m]].total() for m in ("Wait", "Early"))
                print("Wait minus Early", paired(groups[h], (keys["Wait"], 0), (keys["Early"], 0)))
                for m in ("One", "Wait", "Early", "Adaptive"):
                    print(m, h, panel["policies"][keys[m]]["actions"][h])
        for m, digest in keys.items():
            print(m, "used (flips,writes)", usage(panel["policies"][digest], menu))


def report(p, means, groups, rule, r):
    decisions = p["choices"][rule+str(int(bool(r)))]
    keys = p["menus"]
    chosen = {}
    print("rule", rule, "reservation", r)
    for m, (menu, date) in decisions.items():
        options = [(means["all"][keys[k][d]].key(r if k == rule else 0), k, d)
                   for k in ("decline", rule) for d in (DATES if m == "Commit" else (m,))]
        assert min(options, key=lambda t: t[0])[1:] == (menu, date)
        chosen[m] = keys[menu][date], (r if menu == rule else 0)
    for h in GROUPS[:3]:
        print(h, "menu date loss storage writes creation search reservation flips",
              "total minus_Adaptive periods writes flips early late")
        k, charge = chosen["Adaptive"]
        for m in (*MODELS, "Commit"):
            digest, fee = chosen[m]
            b = means[h][digest]
            gap = paired(groups[h], chosen[m], chosen["Adaptive"])
            assert gap == b.total(fee) - means[h][k].total(charge)
            print(m, *decisions[m], *b.parts(fee), b.total(fee), gap, *b[1:])


if __name__ == "__main__":
    panel = read()
    means, groups = evaluate(panel)
    prior_check(panel, means)
    branches(panel, means, groups)
    for rule, r in product(RULES, (0, HIGH)):
        report(panel, means, groups, rule, r)

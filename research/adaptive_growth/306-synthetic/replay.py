"""Replay the seal on original service inputs, including every extra evaluation."""
from functools import cache
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
from typing import NamedTuple

SEAL = "5d23b8c1210b727a3e8cd7542ab9219c27325e90058763df9221f4fbe84e723f"
RULES = ("none", "fixed", "selective")
FEE = F(687275, 13508608)
QUERIES = ("0", "A", "B")
SHAPES = [(4, 0), (0, 4)] + [(4, j) for j in range(1, 5)] + [(j, 4) for j in range(1, 4)]
PAIRS = ("++", "+-", "-+", "--")
MODELS = ("One", "Resident", "Early", "Late", "Wait", "Adaptive")
DATES = ("One", "Early", "Late")
PREFIXES = [a+t for a in PAIRS for t in ("0.", "A+", "A-", "B+", "B-")]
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
    for plans in p["plans"].values():
        for menu in plans.values():
            assert set(menu) == set(PREFIXES)
            for h in PREFIXES:
                assert set(menu[h]["actions"]) == {h, *(h+b for b in PAIRS)}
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
    paid: F

    def parts(self):
        return (self.loss, F(self.periods, 32), F(self.writes, 256), F(self.early+self.late, 64),
                F(12, 8192), 3*RENT*self.reserve, F(self.flips, 256),
                F(self.first+self.second, 64), RENT*(2*self.first+self.second),
                FEE*(self.extra1+self.extra2), F(self.paid, 64))

    def total(self):
        return sum(self.parts())

    def key(self):
        return self.total(), self.early+self.late, self.writes, self.flips


def draws():
    for d in product((-1, 1), repeat=2):
        for noise in product((-1, 1), repeat=6):
            word = ""
            for i, f in enumerate(noise):
                x = 1 if i < 4 else -1
                label = max(0, d[i % 2]*f*x)
                residual = 2*label-max(0, x)
                seen = residual+max(0, x)
                word += "+" if (seen > 0) == (x > 0) else "-"
            yield d, word, prod(7 if f == 1 else 1 for f in noise)


def path(plan, mode, name, d, word, other):
    model = "Resident" if name.isdigit() else name
    reserved = mode == "reserved"
    prior, enabled = "++", reserved
    state = [12, int(name) if name.isdigit() else None]
    assert (state[1] is not None) == (model == "Resident")
    if state[1] is not None:
        assert 0 <= state[1] < 225
    periods = 1+int(state[1] is not None)
    installs, creates, extra = [], [], []
    flips = writes = squared = 0
    for t in (1, 2):
        h = word[:2+2*t]
        row = plan["actions"][h]
        if t == 2 and model in ("Adaptive", "Wait") and not creates:
            assert len(row) == 8 and row[1] != row[7][1]
            row = row[7] if other else row[:7]
        signs, create, slot, after, m, coeff, e = row
        if create:
            assert state[1] is None
            state = [state[0], 25*(state[0]//25)]
            creates.append(t)
        n = 1+int(state[1] is not None)
        assert len(after) == 2 and (after[1] is None) == (n == 1)
        assert all(0 <= x < 225 for x in after[:n])
        assert 0 <= m < 4**n and 0 <= e < 4**n
        assert not (m & e)
        extra.append(e.bit_count())
        periods += n
        install = t == 1 and plan["enable"]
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
                int(1 in installs), int(2 in installs), *extra, int(word[2] != "0"))


def observed(raw, q):
    return raw[:2]+q+{"0": ".", "A": raw[2], "B": raw[3]}[q]+raw[-2:]


def mean(rows):
    mass = sum(w for w, _ in rows)
    return Bill(*(F(sum(w*x for (w, _), x in zip(rows, col)), mass)
                  for col in zip(*(b for _, b in rows))))


def when(b):
    return "first" if b.early else "last" if b.late else "keep"


def report(p):
    @cache
    def score(mode, name, d, word, other=False):
        return path(p["plans"][mode][name][word[:4]], mode, name, d, word, other)

    cases = list(draws())
    mass = sum(w for _, _, w in cases)
    assert len(cases) == 256 and mass == 4*8**6

    @cache
    def conditional(mode, name, prefix, other=False):
        rows = []
        for d, raw, w in cases:
            word = observed(raw, prefix[2])
            if word.startswith(prefix):
                rows.append((w, score(mode, name, d, word, other)))
        return mean(rows)

    # Exercise every plan, including alternatives outside the chosen contract.
    for mode, plans in p["plans"].items():
        for name in plans:
            for h in PREFIXES:
                b = conditional(mode, name, h)
                if name == "Adaptive":
                    opts = [conditional(mode, m, h) for m in ("Early", "Wait")]
                    assert b.key() == min(x.key() for x in opts)
                if name in ("Wait", "Adaptive") and not b.early:
                    for pair in PAIRS:
                        assert conditional(mode, name, h+pair).key() <= conditional(
                            mode, name, h+pair, True).key()

    def route(c, d, raw):
        word = observed(raw, c["query"][raw[:2]])
        return score(c["mode"], c["name"], d, word)

    contracts = p["contracts"]
    print("regime class sign plan loss slots writes creation search reserve flips install rent",
          "opposite pilot total minus_adaptive minus_none create1 create2 install1 install2",
          "extra1 extra2 paid")
    for regime in RULES:
        for m in (*MODELS, "Commit"):
            c = contracts[regime][m]
            name = c["name"]
            if m == "Resident":
                assert name == str(c["preload"])
            else:
                assert c["preload"] is None
                assert name in (DATES if m == "Commit" else (m,))
            assert set(c["query"]) == set(PAIRS)
            rows = [(w, route(c, d, raw)) for d, raw, w in cases]
            b = mean(rows)
            gaps = []
            for ref in (contracts[regime]["Adaptive"], contracts["none"][m]):
                paired = [(w, route(ref, d, raw)) for d, raw, w in cases]
                gap = sum(w*(x.total()-y.total()) for (w, x), (_, y) in zip(rows, paired))/mass
                assert gap == b.total()-mean(paired).total()
                gaps.append(gap)
            print(regime, m, c["mode"], name, *b.parts(), b.total(), *gaps, b.early,
                  b.late, b.first, b.second, b.extra1, b.extra2, b.paid)

    print("regime class before choice tied skip buy_A buy_B")
    for regime in RULES:
        choices = ("0",) if regime == "none" else QUERIES
        for m in (*MODELS, "Commit"):
            c = contracts[regime][m]
            for key in PAIRS if regime == "selective" else ("advance",):
                group = PAIRS if key == "advance" else (key,)
                tables = {q: mean([(w, score(c["mode"], c["name"], d, observed(raw, q)))
                                   for d, raw, w in cases if raw[:2] in group])
                          for q in choices}
                opt = min(tables, key=lambda q: tables[q].key())
                tied = [q for q in choices if tables[q].total() == tables[opt].total()]
                assert c["ties"][key] == tied and all(c["query"][a] == opt for a in group)
                print(regime, m, key, opt, "".join(tied), *(b.total() for b in tables.values()))

    print("regime class observed_prefix conditional_cost create1 create2")
    for regime in RULES:
        for m in (*MODELS, "Commit"):
            c = contracts[regime][m]
            for h in PREFIXES:
                if h[2] == c["query"][h[:2]]:
                    for suffix in ("", *PAIRS):
                        b = conditional(c["mode"], c["name"], h+suffix)
                        print(regime, m, h+suffix, b.total(), b.early, b.late)

    mode = contracts["none"]["Adaptive"]["mode"]
    assert all(contracts[r]["Adaptive"]["mode"] == mode for r in RULES)
    a, e, r = F(1303193, 4194304), F(3293661, 8388608), F(25, 32)
    assert a+(1+r*r)*FEE == e
    for pair in PAIRS:
        h = pair+"0."
        one, early, adaptive = [conditional(mode, m, h).total()
                                for m in ("One", "Early", "Adaptive")]
        if pair[0] == pair[1]:
            assert one == adaptive == a
        else:
            assert one == early == e and adaptive == a+FEE+r*r*F(13, 256)
            assert (one-adaptive)/2 == F(806875, 27665629184)
    print("Control #305 recovered", a, e, F(806875, 27665629184))

    print("Adaptive prefix selected early_minus_wait keep_or_create last_create_minus_keep",
          "same_regular_without_purchase")
    for h in PREFIXES:
        selected = h[2] == contracts["selective"]["Adaptive"]["query"][h[:2]]
        diff = conditional(mode, "Early", h).total()-conditional(mode, "Wait", h).total()
        for pair in PAIRS:
            k = h+pair
            b = conditional(mode, "Adaptive", k)
            last = "-"
            if not b.early:
                other = conditional(mode, "Adaptive", k, True)
                last = (b.total()-other.total())*(1 if b.late else -1)
            base = conditional(mode, "Adaptive", h[:2]+"0."+pair)
            print("Adaptive", k, int(selected), diff, when(b), last, when(base))

    print("Adaptive timing joint mass, none to selective")
    joint = {}
    for d, raw, w in cases:
        key = tuple(when(route(contracts[rule]["Adaptive"], d, raw))
                    for rule in ("none", "selective"))
        joint[key] = joint.get(key, 0)+F(w, mass)
    assert sum(joint.values()) == 1
    for key, value in sorted(joint.items()):
        print(*key, value)


if __name__ == "__main__":
    report(read())

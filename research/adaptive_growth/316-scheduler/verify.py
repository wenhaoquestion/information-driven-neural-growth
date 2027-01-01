"""Round 024. Reprice released decisions without importing study code."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import csv
import json
from pathlib import Path
from subprocess import check_output

if not __debug__:
    raise RuntimeError("Enable assertions for this check")

PINS = {
    311: ("7c3d94bd61d7e2d43585279928df6a91784013ae", "309-formal"),
    312: ("6dfce8923f8175aa1ddc4e8e665a09967db39f2d", "310-mechanism"),
    313: ("24bc95cfb737af4958b333bad1e5edcb1dca42cd", "308-theory"),
    314: ("92d9853d1b8ab1a4c3fa6e80128b3bc799107b92", "306-synthetic"),
    315: ("c49cacd901262f9480302d2dc73035235923251d", "307-discovery"),
}
PAIRS = ("++", "+-", "-+", "--")
MODES = ("unreserved", "reserved")
FEE = F(687275, 13508608)
MAPS = tuple(map("".join, product("0AB", repeat=4)))
CLASSES = ("One", "Early", "Late", "Wait", "Adaptive")


def blob(pr, name):
    sha, folder = PINS[pr]
    path = f"{sha}:research/adaptive_growth/{folder}/{name}"
    return check_output(["git", "cat-file", "blob", path],
                        cwd=Path(__file__).resolve().parent).decode()


def probability(votes):
    """Positive direction of the next noisy example, after the pilot votes."""
    a, b = 7 ** votes.count("+"), 7 ** votes.count("-")
    return F(7*a + b, 8*(a+b))


def bill(mode, name, plan, h, last):
    # Use the sealed response on each original input half, in sixteenths.
    # Each half integrates x^2 to 5/8. Each prediction carries weight 1/4.
    signs = "++"
    slots = 2 if name == "68" else 1
    total = F(12, 8192) + F(slots, 32) + F(h[2] != "0", 64)
    total += F(3, 112) if mode == "reserved" else 0
    assert not plan["enable"]
    for prefix in (h, h + last):
        row = plan["actions"][prefix]
        now, create, write, _, _, coeff, extra = row[:7]
        slots += create
        flips = sum(x != y for x, y in zip(signs, now))
        assert flips + bool(write) <= 1 and slots <= 2
        total += F(slots, 32) + F(create, 64) + F(flips + bool(write), 256)
        total += FEE * extra.bit_count()
        signs = now
        for i, task in enumerate("AB"):
            votes = h[i] + (h[3] if h[2] == task else "")
            if len(prefix) == 6:
                votes += last[i]
            p = probability(votes)
            x, y = coeff[2*i:2*i+2]
            total += F(5, 8192)*(x*x + y*y + 256 - 32*(x*p + y*(1-p)))
    return total


def conditional(menu, mode, name, pair, query):
    # Average the answer before selecting a target. Regular last pilots stay.
    cost = mass = 0
    for answer in ("." if query == "0" else "+-"):
        h = pair + query + answer
        seen = list(pair)
        first = F(1)
        if query != "0":
            i = "AB".index(query)
            first = F(25 if pair[i] == answer else 7, 32)
            seen[i] += answer
        for last in PAIRS:
            w = first
            for votes, s in zip(seen, last):
                p = probability(votes)
                w *= p if s == "+" else 1-p
            cost += w * bill(mode, name, menu[h], h, last)
            mass += w
    assert mass == 1
    return cost


def synthetic():
    raw = blob(314, "policies.json")
    assert sha256(raw.encode()).hexdigest() == (
        "5d23b8c1210b727a3e8cd7542ab9219c27325e90058763df9221f4fbe84e723f")
    plans = json.loads(raw)["plans"]
    assert plans["unreserved"]["Wait"]["+-B+"]["actions"]["+-B+"][6] == 0
    off_plans = plans["unreserved"]
    changed = set()
    count = 0
    for h, plan in off_plans["One"].items():
        for prefix, row in plan["actions"].items():
            wait = off_plans["Wait"][h]["actions"][prefix]
            adaptive = off_plans["Adaptive"][h]["actions"][prefix]
            assert row[5] == wait[5]
            count += 1
            if wait[:7] != adaptive[:7]:
                changed.add(h)
    assert count == 100 and changed == {"+-B-", "-+A-"}
    rows = blob(314, "results.txt").splitlines()
    fields = rows[0].split()
    reports = {}
    for row in rows[1:22]:
        d = dict(zip(fields, row.split(), strict=True))
        assert sum(F(d[x]) for x in fields[4:15]) == F(d["total"])
        reports[d["regime"], d["class"]] = d
    assert len(reports) == 21

    cells = {(mode, name, pair, q): conditional(menu, mode, name, pair, q)
             for mode, names in plans.items() for name, menu in names.items()
             for pair in PAIRS for q in "0AB"}
    assert len(cells) == 132
    for pair in PAIRS:
        for q in "0AB":
            a, w, o = (cells["unreserved", k, pair, q]
                       for k in ("Adaptive", "Wait", "One"))
            conflict = pair in ("+-", "-+")
            target = (pair, q) in (("+-", "B"), ("-+", "A"))
            assert o - w == conflict * F(806875, 13832814592)
            assert w - a == target * F(12958277, 2161377280) * F(25, 32)
    for row in rows[37:65]:
        regime, name, pair, _, _, *amounts = row.split()
        d = reports[regime, name]
        assert list(map(F, amounts)) == [
            cells[d["sign"], d["plan"], pair, q] for q in "0AB"]

    # The sign contract and any date are chosen before either vote.
    values = {}
    for m in MAPS:
        for name in CLASSES:
            off, on = [sum(cells[mode, name, x, q] for x, q in zip(PAIRS, m))/4
                       for mode in MODES]
            values[name, m] = min(off, on)
            if name in ("One", "Wait", "Adaptive"):
                assert off < on
        values["Commit", m] = min(values[k, m] for k in ("One", "Early", "Late"))

    fixed = ("0000", "AAAA", "BBBB")
    for regime, maps in (("none", fixed[:1]), ("fixed", fixed), ("selective", MAPS)):
        for name in (*CLASSES, "Commit"):
            v = min(values[name, m] for m in maps)
            assert v == F(reports[regime, name]["total"])
    # The source optimized over all Resident preloads. Its unrestricted
    # minimum lower-bounds Resident under every restricted sensing rule.
    resident = F(reports["selective", "Resident"]["total"])
    assert resident > max(values["One", m] for m in MAPS)
    g = F(806875, 27665629184)
    delta = F(64791385, 27665629184)
    for m in MAPS:
        one, wait, adaptive = (values[k, m] for k in ("One", "Wait", "Adaptive"))
        p = F((m[1] == "B") + (m[2] == "A"), 2)
        assert values["Commit", m] == one
        assert one - wait == g
        assert wait - adaptive == p * delta

    best = min(values["Adaptive", m] for m in MAPS)
    assert [m for m in MAPS if values["Adaptive", m] == best] == ["0BA0"]
    assert values["One", "0BA0"] == min(values["One", m] for m in MAPS)
    for target in ("A", "B"):
        legal = [m for m in MAPS if set(m) <= {"0", target}]
        for name in ("One", "Wait", "Adaptive", "Commit"):
            best = min(values[name, m] for m in legal)
            assert [m for m in legal if values[name, m] == best] == [
                "0" + target*2 + "0"]
    for m in ("0000", "0AB0", "0AA0", "0BB0", "0BA0"):
        a = values["Adaptive", m]
        print(m, "Adaptive", a, "One minus Adaptive", values["One", m]-a)

    one, adapt = (reports["selective", k] for k in ("One", "Adaptive"))
    error = F(adapt["loss"]) - F(one["loss"])
    saved = F(one["opposite"]) - F(adapt["opposite"])
    other = sum(F(adapt[k])-F(one[k]) for k in fields[5:13])
    assert one["pilot"] == adapt["pilot"] == "1/128"
    assert saved == F(2850, 4096)*FEE and error > 0 and other > 0
    assert saved - error - other == g + delta
    assert delta == F(25, 64)*F(12958277, 2161377280)
    print("Saved evaluations, added error, other increase", saved, error, other)
    assert error == F(25, 64)*(F(247737, 1310720) - F(24331, 131072))
    print("21 totals, 84 offers, 100 coefficient matches and 81 map identities passed")


def other_checks():
    # #311. Enumerate choices in the six-site illustration, not the full game.
    result = blob(311, "results.txt").splitlines()
    groups = ((1,), (2, 3), (4, 5, 6))
    sites = range(1, 7)
    for start, count in ((0, True), (5, False)):
        def score(a, b, group):
            x, y = int(a in group), int(b in group)
            return x + y if count or a != b else x

        totals = [sum(max(score(a, b, group) for b in sites)
                      for group in groups) for a in sites]
        choices = [a for a in sites if totals[a-1] == max(totals)]
        ways = 0
        for a in choices:
            multiplicity = 1
            for group in groups:
                scores = [score(a, b, group) for b in sites]
                # The second name is chosen separately for every revealed G.
                multiplicity *= scores.count(max(scores)) ** len(group)
            ways += multiplicity
        assert result[start+2] == f"middle {F(max(totals), 6)} ties {ways}"
        assert list(map(int, result[start+4].split()[2:])) == choices
        print("Between names", result[start], ways, choices)

    # #312. Check the interpolation in millionths, conditional on input bounds.
    probes = list(csv.DictReader(blob(312, "prices.csv").splitlines()))
    bounds = {}
    for row in probes:
        b = int(row["probe"])
        bounds[b] = max(0, F(row["least_gap"])) * F(4, b)
        assert bounds[b] == F(row["excess_at_four"])
    assert bounds[4] == 0 and bounds[12288] > F("0.00269691")
    assert F("0.00269691") * F("0.04") / F("0.89188") > F("0.00012095")
    print("Price bounds", len(bounds), "mixture floor passed")

    # #313. Check normalized margins, assignment counts and guarantee at 0.01.
    audit = blob(313, "verification.txt").splitlines()
    assert len(audit[5:-2]) == 16 and min(int(r.split()[-1]) for r in audit[5:-2]) > 0
    assert min(map(int, audit[-2].split()[-2:])) == 13500 > 10000
    coord = blob(313, "coordination.txt").splitlines()
    pairs = [r.split() for r in coord if r.startswith("New warning")]
    (a, u), (b, v) = [(int(r[4]), int(r[7])) for r in pairs]
    assert coord[-1] == f"Pairs {a*b} constant within both warnings {u*v}"
    reduction = F(200, 1024)*F(1, 100)*F(10, 10**6)
    assert reduction == F(1, 51200000)
    print("Assignments", a*b, "constant", u*v, "regret reduction at least", reduction)

    # #315. Check the charge, threshold and propagation to both starts and fees.
    c = json.loads(blob(315, "comparison.json"))
    sealed = json.loads(blob(315, "verified.json"))["second"]
    x, y = map(F, sealed["totals"])
    bits = sum(F(n) for row in sealed["extras"] for n in row)
    upper = (x + 3*y)/4 + F(6, 8) + bits/40
    assert upper == F(c["U"]) == F(sealed["bill"])
    cutoff, lower = F(c["cutoff"]), F(c["floor"])
    assert F(c["old"]) - upper == F(c["gain"]) > 0
    assert max(F(c[k]) for k in ("without_pairing", "without_collision")) < cutoff
    assert upper - cutoff == F(c["shortfall"]) > F(c["best_possible_gain"]) == upper - lower
    assert cutoff < lower < upper
    assert (9*upper + 7*F(5199, 784))/16 + 2*F(729, 14336) == F(c["ceiling"])
    assert F(c["ceiling"]) < F("7.22124012")
    signed = list(map(F, c["signed"]))
    assert signed[0] < 0 < signed[1] and len(c["trees"]) == 4
    for tree in c["trees"].values():
        assert [F(a)-F(b) for a, b in tree] == signed
    slots = c["slots"]
    assert [i for i, z in enumerate(slots["31-stationary"]) if F(z) <= 0] == [3]
    assert all(F(z) <= 0 for z in slots["63-stationary"])
    assert c["missing_odd_placement"] == {
        str(63 ^ (1 << i)): (i-2) % 6 for i in (1, 3, 5)}
    print("Relay family floor minus cutoff", lower-cutoff, "four intervals straddle zero")


if __name__ == "__main__":
    synthetic()
    other_checks()

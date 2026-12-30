"""Cross-check the offline round 005 decision using the five reviewed revisions."""

import csv
import hashlib
import json
import re
import subprocess
from fractions import Fraction as Q
from pathlib import Path

PINS = {
    81: ("88010940e0696ac0f589f6ed38cba4ad1b67e705", "77-theory"),
    82: ("73079001295352b1a24d1516da89f27489dd50a7", "79-formal"),
    83: ("d7e87864ab41a682a35791837b975210bcb5de88", "80-synthetic"),
    84: ("5b55cc5178c36f1782c025613aed2a9c0ab0e38c", "78-mechanism"),
    85: ("a0216caeea23f24d25cbdaafd11ede8d7363e243", "76-discovery"),
}


def blob(pr, name):
    head, study = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{study}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def rows(pr, name):
    return list(csv.DictReader(lines(pr, name)))


def timing():
    seal = json.loads(blob(83, "seal.json"))
    for name in ("PROTOCOL.md", "plan.py"):
        assert seal[name] == hashlib.sha256(blob(83, name)).hexdigest()
    table = {}
    tol = Q(4, 10**12)
    for line in lines(83, "results.txt"):
        if not line[0:1].isdigit():
            continue
        prior, policy, *vals = line.split(" | ")
        loss, paid, start, reads, access, use, bill = map(Q, vals)
        assert 0 <= start <= paid <= 1 and 0 <= reads <= 64
        assert abs(paid/2 - access) < tol and abs(5*reads/32 - use) < tol
        assert abs(loss+access+use-bill) < tol
        table.setdefault(prior, {})[policy] = (bill, paid, start, reads, loss)
    assert len(table) == 11 and set(table) == set(seal["panels"])
    for t in table.values():
        assert len(t) == 6
        never = t["Never"][0]
        assert t["Adaptive1"][0] == never < min(t["Order1"][0], t["Select"][0])
        assert t["Adaptive0"][0] <= min(never, t["Live"][0]) + tol
    t = table["9/16"]
    live, _, _, uses, err = t["Live"]
    adaptive, paid, start, _, _ = t["Adaptive0"]
    assert start == 0 and live < t["Never"][0]
    gap = live-adaptive
    assert abs(gap-Q("0.006392546503")) < tol
    assert Q("0.03214") < (gap-tol)/(paid+tol) < (gap+tol)/(paid-tol) < Q("0.03215")
    assert gap-Q("0.032")*paid > Q("0.0000279")+tol

    # Reprice the fixed Live orders, with no change in information or switching.
    alternative = err+Q(1, 16)+Q(9, 32)*uses
    assert abs(alternative-(live-Q(7, 16)+uses/8)) < tol
    assert abs(alternative-Q("30.426683797938")) < tol
    assert adaptive-alternative > Q("0.0280714")+tol
    neutral_fee = adaptive-err-Q(9, 32)*uses
    assert Q("0.0905714")+tol < neutral_fee < Q("0.0905715")-tol
    u = table["11/16"]
    assert u["Adaptive0"][0] < u["Never"][0] < u["Live"][0]
    assert table["1/2"]["Adaptive0"][0] == table["1/2"]["Live"][0]
    bounds = lines(83, "bounds.txt")
    scale = int(bounds[0].split()[-1])
    assert Q(int(bounds[1].split()[-1]), scale) > Q("0.14132")
    top, = (s for s in bounds if s.startswith("D0 maximum"))
    low, index, high = map(int, re.findall(r"\b\d+\b", top))
    assert Q("0.015836") < Q(low, scale) <= Q(high, scale) < Q("0.016004")
    print(f"#83 66 bills, best fixed minus adaptive {float(gap):.12f}, "
          f"alternative bill {float(alternative):.12f}, maximum witness index {index}")


def retention():
    cuts = rows(81, "switches.csv")
    assert len(cuts) == 4
    for t in cuts:
        lo, hi = Q(t["lower"]), Q(t["upper"])
        m = Q(t["magnitude"])
        cost = {"late": Q(5, 2), "optional": Q(2)}[t["timing"]]
        assert 9*(1-lo*m)**2 > cost > 9*(1-hi*m)**2
        assert hi-lo == Q(1, 10**12)
    profiles = rows(81, "profiles.csv")
    assert len(profiles) == 60
    for phase in range(5):
        times = [t for t in profiles if int(t["phase"]) == phase]
        assert len({(r["menu"], r["probes"]) for r in times}) == 12
        assert all(Q(r["d0"]) >= 0 and Q(r["d1"]) >= 0 for r in times)
    for rho in [Q(0), Q(1, 4), Q(1, 2), Q(1)]:
        phase = sum(rho >= Q(t["upper"]) for t in cuts)
        risk = {(t["menu"], int(t["probes"])): sum(
            Q(t[f"c{i}"])*rho**i for i in range(3))
            for t in profiles if int(t["phase"]) == phase}
        late = risk["late", 2]
        assert risk["late", 0] == Q(41, 2)
        if not rho:
            assert late == risk["late", 1] == risk["late", 0]
        else:
            assert late < risk["late", 1] < risk["late", 0]
        wait_gain = risk["optional", 2]-late
        assert wait_gain == {0: 0, Q(1, 4): 0, Q(1, 2): Q("0.01296875"), 1: Q(89, 256)}[rho]
        if rho == 1:
            assert late == Q("10.74328125") and risk["one", 2]-late == Q(507, 256)
    print("#81 60 polynomial rows, four switches and four retention controls")


def weights():
    grid = {(Q(r["rho"]), r["policy"]): r for r in rows(84, "initial.csv")}
    resolved = {(Q(r["rho"]), r["policy"]): r for r in rows(84, "resolved.csv")}
    assert len(grid) == len(resolved) == 15 and grid.keys() == resolved.keys()
    for k in range(5):
        p = Q(k, 4)
        reuse, late, four = [grid[p, arm] for arm in ("Reuse", "Late", "Four")]
        a, b = Q(reuse["gap_low"]), Q(reuse["gap_high"])
        assert 0 <= a <= b < Q("0.001") and (a > 0) == (p > 0)
        assert Q(four["low"]) > Q(reuse["high"])
        for arm in ("Reuse", "Late"):
            t = resolved[p, arm]
            assert t["pairs_only"] == "1"
            if k == 2:
                assert int(t["refined_score"]) == 24 and Q(t["skip_minus_ask_upper"]) < 0
        if k == 4:
            assert Q("0.000003622") < a <= b < Q("0.000004351")
            assert Q("0.0001655") < Q(late["buy_low"]) < Q(late["buy_high"]) < Q("0.0001964")
    print("#84 five return probabilities, paired gains and resolved first choices")


def bandwidth():
    comp = json.loads(blob(85, "comparison.json"))
    bills = json.loads(blob(85, "bills.json"))
    switch = Q(comp["forced"][3])
    assert all(Q(comp["forced"][i]) > Q(comp["plain"][i]) for i in range(3))
    assert bills["rules"]["full"]["reserved"] == 36
    late = bills["rules"]["late111"]
    assert late["reserved"] == 27
    tie = (switch-Q(late["before_reservations"][3]))/27
    assert tie == Q(comp["tie_through"]) == Q(1765, 112896)
    cases = json.loads(blob(85, "bounds.json"))["cases"]
    plain, = (row for row in cases if not row["forbid"])
    terms = {int(k): Q(v) for k, v in plain["lower"].items()}
    upper = max((switch-b)/k for k, b in terms.items() if k)
    assert upper == Q(comp["strict_above"]) == Q(1563309659, 73500000000)
    assert min(b+k*upper for k, b in terms.items()) == switch
    assert all(min(map(Q, c["lower"].values())) > switch for c in cases if 1 in c["forbid"])
    for fee, saving in comp["saving_lower"].items():
        margin = min(b+k*Q(fee) for k, b in terms.items())-switch
        assert min(Q(7, 32)*margin, Q(comp["other"])-Q(2355, 448)) == Q(saving) > 0
    assert Q(comp["saving_lower"]["1/40"]) == Q(274190341, 56000000000)
    print(f"#85 tie through {tie}, strict above {upper}, equality in bound at upper endpoint")


def menus():
    result = lines(82, "results.txt")
    assert "  certificate K<=15 u=8 lower=49/4 target=12" in result
    assert 16-Q(15, 4) > 12 == 16-Q(16, 4)
    assert 6*4+10*2 == 44 and Q(6*10+10*13, 16) == Q(95, 8) < 12
    assert "  rotate-blocks seeds=16 K=44 min=95/8 worst=95/8" in result
    for d in (3, 4):
        n = 2**d
        assert f"  guess seeds=2 K=0 min={n} worst={n}" in result
        assert f"  skip-1 seeds=1 K={n*n//2} min={2*d+1} worst={2*d+1}" in result
    print("#82 depth-four minimum bracket 16 to 44, mixture bill 95/8")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    timing()
    retention()
    weights()
    bandwidth()
    menus()

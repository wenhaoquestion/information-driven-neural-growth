"""Round 009. Check the price deductions and selected arithmetic from pinned outputs."""

import csv
import hashlib
import json
import re
import subprocess
from fractions import Fraction as Q
from itertools import product
from pathlib import Path


PINS = {
    129: ("5bcb8d17cabcc768e3fcdb6912be20a4c8c11263", "125-theory"),
    130: ("e112664140ee7379c31cd35b8ed49780ff27b19c", "127-formal"),
    131: ("e4da2a86b1e98dd1a62f0bdf6b5a69a7e513d419", "128-synthetic"),
    132: ("a7dadbb5ebaf06723e61845cd49388dc705907cc", "124-discovery"),
    133: ("dcb43cdd43ebaa2b7bdd4f7bf25949a2ac46088e", "126-mechanism"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def check_messages():
    seal = table(131, "seal.json")
    for name in ("PROTOCOL.md", "continuation.py", "plan.py"):
        assert hashlib.sha256(blob(131, name)).hexdigest() == seal[name]
    audit = lines(131, "audit.txt")
    assert all(v["decisions"] in "\n".join(audit) for v in seal["grids"].values())
    assert sum(int(x.split()[4]) for x in audit if "minimizers" in x) == 3036
    rows = lines(131, "results.txt")
    bill = {}
    tol = Q(4, 10**12)
    for row in rows[1:37:2]:
        key, _, _, _, *amounts = row.split()
        loss, orders, rents, uses, entry, rent, buy, use, bits, fees, total = map(Q, amounts)
        law, arm, direction = key.split("-")
        count = {"none": 0, "AB": 1, "BA": 1, "both": 2}[direction]
        assert bits == Q(count, 16)
        assert max(abs(orders/2-buy), abs(9*rents/32-rent), abs(5*uses/32-use)) < tol
        assert abs(entry+rent+buy+use+bits-fees) < tol and abs(loss+fees-total) < tol
        bill[law, arm, direction] = total-bits
    assert len(bill) == 18
    ranges = {}
    for row in rows[37:]:
        if "[" in row:
            name, pair = row.split(" [")
            lo, hi = map(Q, pair.rstrip("]").split(", "))
            assert 0 < hi-lo <= Q(1, 10**14)
            ranges[name] = lo, hi
    for law in ("common", "independent"):
        for arm in ("adaptive", "fixed"):
            assert bill[law, arm, "AB"] == bill[law, arm, "BA"]
        for d in ("none", "AB", "BA", "both"):
            lo, hi = ranges[f"{law} {d} fixed minus adaptive"]
            assert 0 < lo-tol < bill[law, "fixed", d]-bill[law, "adaptive", d] < hi+tol
            if law == "independent":
                for arm in ("adaptive", "fixed"):
                    assert bill[law, arm, d] == bill[law, arm, "none"]
    g0 = ranges["common none fixed minus adaptive"]
    g1 = ranges["common both fixed minus adaptive"]
    assert g1 == ranges["common AB fixed minus adaptive"] == ranges["common BA fixed minus adaptive"]
    assert g0[1] < Q(".008") < g1[0]

    # A reports an X match. B reports disagreement with a Z win.
    bit_law = []
    for a, b in product((0, 1), repeat=2):
        mass = 0
        for prior, xmatch, zwin in ((9, 7, 1), (7, 4, 7)):
            mass += prior*(xmatch if a else 8-xmatch)*(zwin if b else 16-zwin)
        bit_law.append(Q(mass, 2048))
    assert bit_law == [Q(t, 2048) for t in (387, 205, 1197, 259)]
    posterior = Q(9*7*15, 1197)
    assert posterior == Q(15, 19)
    miss = posterior/8+(1-posterior)/2
    assert posterior/8/miss == Q(15, 31) and bit_law[2]*miss == Q(1953, 16384)

    # Enclose the switches using directed differences, measured at 1/16.
    # Common privacy has the same timing gap as independent privacy.
    x = ranges["common adaptive AB minus best"]
    y = ranges["common adaptive none minus best"]
    z = ranges["common fixed none minus best"]
    for i, j in product((0, 1), repeat=2):
        r = x[i]+Q(1, 16)
        a = y[i]-x[j]+Q(1, 16)
        assert Q(".209369197864") < r < Q(".209369197865")
        assert Q(".324687320439") < a < Q(".324687320441")
        for k in (0, 1):
            f = z[i]-x[j]-g1[k]+Q(1, 16)
            assert Q(".321353587391") < f < Q(".321353587392")
            assert 0 < r < f < a
        paid = z[i]-x[j]+Q(1, 16)-Q(".008")
        assert Q(".323079866943") < paid < Q(".323079866944")
    # Check the menu formula at both extremes, all switches, and unequal prices.
    # A common gap for the paid directions follows from the optimal policies.
    delta0, delta1 = (sum(v)/2 for v in (g0, g1))
    fixed = [bill["common", "fixed", k] for k in ("none", "AB", "BA", "both")]
    adaptive = [fixed[0]-delta0]+[v-delta1 for v in fixed[1:]]
    f, r = fixed[0]-fixed[1], fixed[1]-fixed[3]
    a = adaptive[0]-adaptive[1]
    tests = [(c, c, 2*c) for c in (0, r, f, (a+f)/2, a, 1)]
    tests += list(product((0, Q(".2"), Q(".323"), 1), repeat=3))
    for menu in tests:
        best = lambda arm: min(v+t for v, t in zip(arm, (0,)+menu))
        h = fixed[0]-min(v+t for v, t in zip(fixed[1:], menu))
        assert best(fixed)-best(adaptive) == min(delta1, max(delta0, h+delta1))
    print("#131 18 bills, direction gaps, posterior, thresholds and", len(tests), "menus")


def protection():
    c = {r["quantity"]: (Q(r["lower"]), Q(r["upper"]))
         for r in csv.DictReader(lines(129, "certificate.csv"))}
    assert len(c) == 25 and all(0 < u-l <= Q(1, 10**14) for l, u in c.values())
    names = ["mixture_slope", "fixed_slope", "paid_only_rate", "optimal_slope"]
    assert all(c[x][1] < c[y][0] for x, y in zip(names, names[1:]))
    for i, j, k, m in product((0, 1), repeat=4):
        lam, g, n, root = (c[name][pos] for name, pos in
                           zip(("contact", "linear", "quadratic", "root"), (i, j, k, m)))
        l2 = (Q(1, 2)-lam)**2
        assert abs(g*root+n*root**2-Q(".01")) < Q(1, 10**13)
        for v, budget, gain in ((root, "first_budget", "first_gain"),
                                (lam*(1-lam), "saturation_budget", "plateau")):
            allowance = Q(".01")+g*l2+n*v*(v+2*l2)
            reduction = (g+2*n*v)/4-allowance
            assert abs(allowance-c[budget][0]) < Q(1, 10**13)
            assert abs(reduction-c[gain][0]) < Q(1, 10**13)
        slope = 1/(4*(root+l2))-1
        assert abs(slope-c["optimal_slope"][0]) < Q(1, 10**12)
        assert Q(".08040965") < Q(".001")/c["first_budget"][i] < Q(".08040967")
    print("#129 25 interval widths, slope ordering and both joins")


def feedback():
    rows = lines(130, "results.txt")
    best = {}
    tested = 0
    settings = 0
    for i, line in enumerate(rows):
        if line.startswith("d="):
            d = int(line.split()[0][2:])
        if line.startswith("  batches="):
            batches = int(line.split()[0].split("=")[1])
            tested += int(line.split()[1].split("=")[1])
        if not re.match(r"^    (best|order|fixed) h=", line):
            continue
        settings += 1
        data = dict(token.split("=") for row in rows[i:i+4] for token in row.split() if "=" in token)
        a = {key: Q(value) for key, value in data.items() if key != "k"}
        assert 0 <= a["fallback_hit"] <= a["reject"] <= 1
        assert 2*d*a["h"]+2*a["r"]+a["reject"]*a["fallback_fee"] == a["fees"]
        for bit in "01":
            assert a["b"+bit] == a["fees"]+2**(d+1)*a["err"+bit]
        if line.strip().startswith("best"):
            best[d, batches] = max(a["b0"], a["b1"])
    assert tested == 854 and settings == 12
    controls = {(int(row.split()[1][2:]), row.split()[2]): Q(row.split("worst=")[1])
                for row in rows if row.startswith("control ")}
    assert 16 < best[4, 6] < best[4, 5]
    assert best[8, 6] < controls[8, "paired"] < best[8, 5] < controls[8, "single"] < 256
    assert Q("156.82281") < best[8, 6] < Q("156.82283")
    assert Q("222.13656") < best[8, 5] < Q("222.13658")
    print("#130 twelve reported payment and risk breakdowns, four grid winners")


def wiring():
    for line in lines(132, "seal.sha256"):
        digest, name = line.split()
        assert hashlib.sha256(blob(132, name)).hexdigest() == digest
    bounds, replay = table(132, "bounds.json"), table(132, "replay.json")
    switch = Q(5199, 784)
    assert Q(bounds["Early"]["ordinary"]) < switch
    assert Q(bounds["Early"]["lower"])-Q(bounds["Early"]["ordinary"]) == Q(".009525781875")
    for prefix in ("Early", "Late"):
        floor = Q(bounds[prefix]["lower"])
        assert floor-switch == Q(bounds[prefix]["gap"]) > 0
        for variant in ("repeat", "joint"):
            t = replay[prefix][variant]
            loss = sum(map(Q, t["weighted_losses"]))
            bits = sum(map(Q, t["bits"]))
            assert loss == Q(t["loss"]) and bits == Q(t["total_bits"])
            assert bits/40 == Q(t["fee"]) and Q(t["registers"]) == Q(3, 4)
            assert loss+bits/40+Q(3, 4) == Q(t["bill"]) >= floor
            assert Q(t["bill"])-switch == Q(t["above_switch"])
        joint, repeat = (replay[prefix][name] for name in ("joint", "repeat"))
        assert joint["prefix_register_sha256"] == repeat["prefix_register_sha256"]
        assert Q(joint["bill"]) < Q(repeat["bill"])
    assert Q(5295198137, 800000000) < switch < Q(replay["Early"]["joint"]["bill"])
    print("#132 seal, four feasible bills and two bounds conditional on the start")


def recycling():
    digest = hashlib.sha256(blob(133, "policy.py")).hexdigest()
    assert digest == "2021a6f920babf89436b07fd6a59db5500ba4090291e8b5a462c66320dbdd46f"
    a = table(133, "accounts.json")
    parts = list(a["service"].values())+list(a["charges"].values())
    for i in (0, 1):
        assert abs(sum(pair[i] for pair in parts)-a["component_sum"][i]) < Q(2, 10**9)
    assert a["component_sum"][0] <= a["bill"][0] < a["bill"][1] <= a["component_sum"][1]
    assert a["initial_increase"][0] > 0 and a["purchases"] == 0
    assert a["saving_vs_no_bit"][0] > Q(".00060") and a["saving_vs_optimal"][1] < 0
    gaps = sorted((g, x, y) for x, y, g in table(133, "boundary.json")["lower_gaps"])
    assert gaps[0] == (0, 48, 48) and gaps[1][0] > Q(".00000022")
    # Rank the two amendment examples from the 16 physical codes.
    s = Q(1, 3)
    levels = (-1, -s, s, 1)
    for x, target in ((-Q(17, 25), (-s, -s)), (-Q(9, 10), (-1, s))):
        def rank(code):
            u, v = code
            loss = (u-x)**2+v*v
            if abs(u) != abs(v):
                after = (-s-x)**2+s*s if u < 0 else (s-x)**2+s*s
                loss += Q(".026155016925")+Q(15421, 82500)*(after-loss)
            return loss, code != (-1, s), code
        assert min(product(levels, repeat=2), key=rank) == target
    print("#133 repaired policy hash, two ties, episode totals and boundary margin")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check_messages()
    protection()
    feedback()
    wiring()
    recycling()

"""Verify the round 004 decision from the five pinned study trees. Python 3.12."""

import csv
import json
import re
import subprocess
from fractions import Fraction as Q
from pathlib import Path

PINS = {
    69: ("72917017780351f22100c9c565dad6abefd7047e", "67-formal"),
    70: ("937b35fefe872b851713666061a765750aa2639c", "68-synthetic"),
    71: ("1ad11c83527c910929c90d8532e81cff052e2739", "66-mechanism"),
    72: ("571c5fad1ec8b71712271bae760c1eed5886eb8c", "65-theory"),
    73: ("3e9db9a11221678b6eecc125b85d5a60e02e42c6", "64-discovery"),
}


def read(pr, name):
    head, study = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{study}/{name}"],
        cwd=Path(__file__).resolve().parent, text=True,
    )


def data(pr, name):
    return json.loads(read(pr, name), parse_float=Q)


def rows(pr, name):
    return list(csv.DictReader(read(pr, name).splitlines()))


def wires():
    bills = data(73, "bills.json")
    wide = data(73, "screen.json")
    cert = data(73, "certificate.json")
    wt = [Q(k, 32) for k in (7, 9, 9, 7)]
    totals = {}
    for key, policy in bills.items():
        costs = policy["by_ones"]
        totals[key] = Q(3, 16) + sum(w*Q(t["conditional"])
                                    for w, t in zip(wt, costs, strict=True))
        assert totals[key] == Q(policy["expected"]["total"])
        for t in costs:
            assert Q(t["conditional"]) == sum(Q(t[x]) for x in ("edit", "storage", "service"))
    assert totals["fixed_unlimited"] == totals["editable_unlimited"] == Q(68445, 14336)
    assert totals["fixed_plain"] - totals["editable_plain"] == Q(33, 64)
    for k in range(3):
        assert Q(wide["must_edit"][k]) > Q(bills["fixed_plain"]["by_ones"][k]["conditional"])

    # Equation (2). Charge the same local code for the two deadlines.
    blocks = {tuple(b["bits"]): b for b in cert["blocks"]}
    assert len(blocks) == 16
    bound = {}
    for entry in cert["masks"]:
        mask = entry["mask"]
        total = Q(5589, 1024) + Q(mask.bit_count(), 8)
        for a in (0, 2, 4):
            key = tuple((mask >> (j % 6)) & 1 for j in (a, a-1, a+2, a+1))
            total += Q(blocks[key]["joint"]) + Q(blocks[key]["last"])
        assert total == Q(entry["bound"])
        bound[mask] = total
    assert set(bound) == set(range(64))
    stay = min(bound.values())
    assert sorted(i for i in bound if bound[i] == stay) == [15, 51, 60]
    switch = Q(wide["must_edit"][3])
    assert Q(cert["summary"]["separate_full"]) < switch < stay
    assert switch == Q(bills["editable_plain"]["by_ones"][3]["conditional"])
    alt = Q(bills["fixed_alternating"]["by_ones"][3]["conditional"])
    lo, hi = wt[3]*(stay-switch), wt[3]*(alt-switch)
    assert [lo, hi] == list(map(Q, cert["summary"]["saving"]))
    other = Q(wide["editable"]["other_718"])
    assert other == Q(wide["fixed"]["other_718"])
    assert other - totals["editable_alternating"] > lo
    assert Q("0.00958") < lo < hi < Q("0.25502")

    # Extra charge per changed wire. Switch three for sufficiency, charge at
    # least two on any genuine permutation change for the converse.
    win_below = (stay-switch)/3
    named = (alt-switch)/2
    elsewhere = (totals["fixed_alternating"]-other)/(2*Q(3, 32))
    assert Q("0.0145996") < win_below < Q("0.0145997")
    assert 0 < elsewhere < named == Q(29247, 50176) < Q("0.583")
    assert wt[3]*(stay-switch-3*Q("0.014")) > Q("0.0003935")
    print(f"#73 saving [{float(lo):.9f}, {float(hi):.9f}], surcharge bounds {win_below}, {named}")


def delivery():
    seal = data(70, "seal.json")
    result = read(70, "results.txt").splitlines()
    bills = {}
    tol = Q(3, 10**12)
    for line in result:
        if not re.match(r"^0\.\d+ \|", line):
            continue
        parts = line.split(" | ")
        fee, policy = Q(parts[0]), parts[1]
        loss, uses, pay, op, access, total, x, z = map(Q, parts[3:11])
        assert abs(uses*fee-pay) < tol and abs(loss+pay-op) < tol
        assert access == (0 if policy == "One" else Q(1, 2))
        assert abs(op+access-total) < tol and abs(total-(x+z)/2) < tol
        bills[f"{policy}/{fee*10**8}"] = (total, uses, op)
    assert set(bills) == set(seal["policies"]) and len(bills) == 22
    one = bills["One/0"][0]
    live = bills["Live/15625000"][0]
    commit = bills["Commit/15625000"][0]
    select = bills["Select/15625000"][0]
    assert live < one < select < commit
    assert abs(commit-select-Q("0.037539281557")) < tol
    assert abs(commit-live-Q("0.358410698378")) < tol
    assert abs(live-bills["Select/15625000"][2]-Q("0.179128583178")) < tol
    assert len(seal["cuts"]) == 4
    for match, (low, high) in seal["cuts"].items():
        arm, rival = match.split("/")
        a, b = f"{arm}/{low}", f"{arm}/{high}"
        benchmark = {"Live": live, "One": one}[rival]
        assert high == low+1 and seal["policies"][a] == seal["policies"][b]
        assert bills[a][0]+tol < benchmark < bills[b][0]-tol
        tie = Q(low, 10**8) + (benchmark-bills[a][0])/bills[a][1]
        row, = [s.split(" | ") for s in result if s.startswith(match+" |")]
        assert abs(tie-Q(row[-1])) < tol
        assert Q(row[1]) == Q(low, 10**8) and Q(row[3]) == Q(high, 10**8)
        print(f"#70 {match} bracket {row[1]} to {row[3]}")


def capacity():
    limits = data(71, "limit.json")
    tol = Q(1, 10**14)
    assert Q(limits["spares"]) == Q(limits["outer"]["demand"]) == Q(3057, 27500)
    assert Q(limits["central"]["demand"]) == Q(548, 4125)
    for arm in ("late", "pool"):
        total = 0
        for group, weight in (("central", Q(1, 3)), ("outer", Q(2, 3))):
            t = limits[group][arm]
            assert abs(sum(t[k] for k in ["mse", "clues", "route", "capacity", "compute"])-t["total"]) < tol
            total += weight*t["total"]
        assert abs(total-limits[arm]) < tol
    gap = limits["pool"]-limits["late"]
    premium = limits["premium"]
    assert premium == Q(1, 1000) and abs(gap-limits["gap"]) < tol
    assert 0 < gap-tol and gap+tol < premium/500
    table = {int(r["n"]): r for r in rows(71, "batch.csv")}
    assert set(table) == set(range(1, 65)) | {512, 4096}
    for n, t in table.items():
        for group, cut in [("common", 30), ("disclosed", 30), ("independent", 24)]:
            a, b = Q(t[group+"_lower"]), Q(t[group+"_upper"])
            assert a <= b
            assert a-tol > premium if n < cut else b+tol < premium
    assert Q(table[29]["disclosed_lower"]) > Q("0.00102841")
    assert Q(table[30]["common_upper"]) < Q("0.00099482")
    print(f"#71 all 66 rows, limiting advance gap {float(gap):.15f}")


def sampling():
    bounds = {}
    for t in rows(72, "bounds.csv"):
        s, k = int(t["shifted"]), int(t["target"])
        lo, hi = Q(t["lower"]), Q(t["upper"])
        assert s+4*k == 8 and hi-lo == Q(1, 10**12)
        bounds[t["timing"], k] = (lo, hi)
    assert len(bounds) == 9
    for timing in ("late", "optional", "early"):
        assert all(bounds[timing, k+1][1] < bounds[timing, k][0] for k in (0, 1))
    for k in range(3):
        assert bounds["late", k][1] < bounds["optional", k][0]
        assert bounds["optional", k][1] < bounds["early", k][0]
    lo, hi = bounds["late", 2]
    assert (lo, hi) == (Q("6.194061699965"), Q("6.194061699966"))
    a, b = bounds["optional", 2]
    assert Q("0.20915120789") < a-hi < b-lo < Q("0.20915120790")
    counts = {(int(r["plus"]), int(r["minus"])): r["read"]
              for r in rows(72, "target.csv") if r["timing"] == "late"}
    assert len(counts) == 6 and all(
        readout == ("X" if pair in {(2, 0), (1, 0)} else "both")
        for pair, readout in counts.items()
    )
    print("#72 nine regret intervals and the two-target decision table agree")


def batches():
    sets = re.split("^d=", read(69, "results.txt"), flags=re.M)[1:]
    assert len(sets) == 6
    for case in sets:
        t = dict(pair.split("=") for pair in ("d="+case).split())
        d, m = int(t["d"]), int(t["M"])
        n = 2**d
        threshold = d+n*d+n*n*m
        assert int(t["rows"]) == 2*n*n and int(t["columns"]) == 2*threshold
        assert int(t["T"]) == threshold and t["sums"] == f"{threshold-m},{threshold+m}"
        assert (Q(t["guess"]), int(t["scan"]), int(t["three"])) == (Q(m, 2), n+d, 2*d+1)
        if m >= 2*n:
            assert int(t["two_lower"]) == n and int(t["two_upper"]) == min(n+d, m//2)
            assert Q(t["ratio_lower"]) == Q(n, 2*d+1) > 1
        else:
            assert Q(t["both_optimal"]) == Q(m, 2) <= 1
    print("#69 six finite cases including the two low-margin ties")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all assertions are active.")
    wires()
    delivery()
    capacity()
    sampling()
    batches()

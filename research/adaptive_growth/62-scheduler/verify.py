"""Cross-check the decision from the five published revisions. Python 3.12."""

import csv
import json
import re
import subprocess
from fractions import Fraction as Q
from pathlib import Path

PINS = {
    57: ("6d2db20338dfc73b2e717c5fcf24f911fd324eb5", "56-synthetic"),
    58: ("54a2137cd72c686e83ea8619ffb58562e7ec5eb1", "53-theory"),
    59: ("8412e16d180c14bcd2a00951caef6036345d20b6", "52-discovery"),
    60: ("8045cf1905f992ae6f46b2f060bf4593eebcdf5f", "55-formal"),
    61: ("dae8d355ba8b66a766440d5ec705c56f75ff17f6", "54-mechanism"),
}


def read(pr, name):
    head, study = PINS[pr]
    path = f"{head}:research/adaptive_growth/{study}/{name}"
    return subprocess.check_output(
        ["git", "cat-file", "blob", path], cwd=Path(__file__).resolve().parent, text=True
    )


def rows(pr, name):
    return list(csv.DictReader(read(pr, name).splitlines()))


def pool():
    initial = {int(t["n"]): t for t in rows(61, "initial.csv")}
    refined = {int(t["n"]): t for t in rows(61, "refined.csv")}
    premium, eps = Q(1, 1000), Q(1, 10**14)
    for n in range(1, 48):
        t = refined[n]
        low, high = Q(t["lower"]), Q(t["upper"])
        assert low == Q(initial[n]["lower"]) and low <= high
        assert 0 < low and (low - eps > premium if n < 24 else high + eps < premium)
        assert abs(Q(t["capacity"]) - Q(n + int(t["k"]), 5*n)) < eps
        bill = sum(Q(t[k]) for k in ("mse", "clues", "route", "compute", "capacity"))
        assert abs(bill - Q(t["total"])) < eps
        assert abs(bill - high - Q("1.709066206738")) < Q(1, 10**12)
    for n, k in [(23, 2), (24, 3)]:
        assert all(int(refined[n][key]) == k for key in ("k", "min_k", "max_k"))
    assert Q(initial[24]["copy_gap"]) > Q(initial[24]["upper"]) > premium
    assert initial[24]["decision"] == "open"
    # Millionths per installation, with a conservative allowance for the printed gaps.
    a, b = [(premium - Q(refined[24][key])) * 10**6 for key in ("upper", "lower")]
    assert Q("3.7464") < a - eps*10**6 < a + eps*10**6 < 4
    assert 4 < b - eps*10**6 < b + eps*10**6 < Q("6.8935")
    print(f"#61 sizes 1–47, optimal saving at 24 bracketed near {float(a):.6f}–{float(b):.6f} millionths")


def memory():
    def price(c, x):
        def benefit(p):
            return max(0, p*p*(18*x+6*x*x)/4 - 3*c, p*p*27*x/4 - 6*c)

        probs = [Q(1, 28), Q(1, 4), Q(3, 4), Q(27, 28)]
        fixed = Q(1293, 224) - sum(
            w*benefit(p) for w, p in zip((7, 9, 9, 7), probs)
        ) / Q(32)
        edit = Q(33, 14) - benefit(probs[3]) + benefit(probs[0])
        return fixed, fixed - Q(7, 32)*max(0, edit), edit

    scores = json.loads(read(59, "scores.json"))
    assert len(scores) == 20
    for row in scores:
        fixed, optional, _ = price(Q(row["c"]), Q(row["r"])**2)
        assert fixed == Q(row["fixed"]["total"])
        assert optional == Q(row["editable"]["total"])
        assert fixed - optional == Q(row["saving"])
    c, x = Q(1, 8), Q(3248, 6561)
    assert price(c, x) == (Q(3319, 672), Q(3319, 672), 0)
    assert price(c, x - Q(1, 10**6))[2] > 0 > price(c, x + Q(1, 10**6))[2]
    assert price(0, Q(44, 117))[2] == price(Q(421, 392), Q(1))[2] == 0
    print("#59 all 20 bills and three storage boundaries agree")


def controller():
    grid = {}
    one, tol = Q("30.545112331734"), Q(3, 10**12)
    for line in read(57, "grid.txt").splitlines():
        if not re.match(r"^\d+ \|", line):
            continue
        row = line.split(" | ")
        size, ports, tested, wins = map(int, row[:4])
        error, reads, use, bill, saving = map(Q, row[-5:])
        assert abs(use - reads*Q(5, 32)) < tol
        assert abs(error + use + Q(ports-1, 2) - bill) < tol
        assert abs(one - bill - saving) < tol
        grid[size, ports] = (tested, wins, error, bill)
    assert sum(v[0] for v in grid.values()) == 4454
    assert sum(v[1] for v in grid.values()) == 237
    assert grid[15, 2][:2] == (293, 0) and grid[17, 2][:2] == (365, 1)
    small, large = grid[17, 2], grid[49, 2]
    assert small[2] < large[2] and large[3] < small[3] < one
    assert abs(grid[17, 1][3] - small[3] - Q("0.192811354")) < Q(1, 10**9)
    grouped, raw = read(57, "exclusions.txt").split("Raw audit tuples")
    for section, k in [(grouped, 7), (raw, 5)]:
        found = re.findall(r"K=(\d+) .*excluded lower=([\d.]+)", section)
        assert [int(i) for i, _ in found] == list(range(3, k+1))
        assert all(Q(v) > one + tol for _, v in found)
    assert re.search(r"K=8 nodes=100000 .*node cap", grouped)
    print(f"#57 margins against unrestricted One {float(one-small[3]):.9f} and {float(one-large[3]):.9f}")


def drift():
    data = rows(58, "risks.csv")
    assert len(data) == 66
    groups = {}
    for t in data:
        d, n = Q(t["delta"]), int(t["n"])
        lo, hi, base, floor = (Q(t[k]) for k in ("lower", "upper", "no_audit", "disclosed"))
        assert 0 <= hi - lo < Q(1, 10**8)
        if not n or d >= Q(3, 8):
            assert lo <= base <= hi
        if d >= Q(3, 8):
            assert base == floor
        if d == Q(3, 8):
            assert base == Q(369, 32)
        if d == Q(1, 4) and n == 8:
            assert [round(float(v), 5) for v in (base, lo, hi, floor)] == [8.33681, 6.84333, 6.84333, 5.52089]
        groups.setdefault(d, {})[n] = (lo, hi)
    assert len(groups) == 11 and {Q(1, 4), Q(3, 8)} <= groups.keys()
    for d, values in groups.items():
        counts = sorted(values)
        assert counts == [0, 1, 2, 8, 32, 64]
        if d < Q(3, 8):
            assert all(values[a][0] > values[b][1] for a, b in zip(counts, counts[1:]))
    print("#58 all 66 regret intervals, strict ordering at sampled counts below 3/8")


def order():
    lines = read(60, "results.txt").splitlines()
    for d in range(3, 7):
        n = 2**d
        limit = d + 2*n*n
        lower = Q(n+1, 2)
        start = lines.index(f"d={d} M={2*n} rows={2*n} columns={2*limit} T={limit} sums={limit-2*n},{limit+2*n}")
        assert lines[start+1].split() == [
            "query", "policies", f"adaptive={d+1}", f"ordered={d+n}",
            f"cyclic={d+lower}", f"fair_guess={n}",
        ]
        assert lines[start+2].split() == [f"fixed_lower={lower}", f"ratio_lower={lower/(d+1)}"]
    assert [s.strip() for s in lines if "both_optimal" in s] == ["both_optimal=1/2", "both_optimal=1"]
    print("#60 four growing cases and both small-margin ties")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    pool()
    memory()
    controller()
    drift()
    order()

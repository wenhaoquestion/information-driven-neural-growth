"""Read pinned study blobs and recheck selected round 002 comparisons offline."""
import csv
import hashlib
import json
import re
import subprocess
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "336f8df40f92d8c2ca16779669dc7c3f05b2e1f9"
STUDIES = {
    45: ("081a93390bb8edd7f69c4be162c46e2c37a27126", 6564223850, "39-discovery"),
    46: ("52bd3853c583fc668e53848726e655b3958ffa7d", 6564387970, "42-formal"),
    47: ("84cd7329a07ec8058ffb4de0910887a37a408a6d", 6564487610, "43-synthetic"),
    48: ("617d0f6674f46f8549e1e8d0dad1f0245ccdd9c0", 6564288042, "41-mechanism"),
    49: ("e9a97cb26e1dd996af0085e235bce28e463324a8", 6564419476, "40-theory"),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=HERE)


def blob(pr, name):
    sha, _, path = STUDIES[pr]
    return git("cat-file", "blob", f"{sha}:research/adaptive_growth/{path}/{name}")


def references():
    index = (HERE / "EVIDENCE.md").read_text(encoding="utf-8")
    for pr, (sha, review, path) in STUDIES.items():
        assert git("merge-base", BASE, sha).decode().strip() == BASE
        assert f"/pull/{pr}#pullrequestreview-{review})" in index
        assert f"/commit/{sha})" in index
        prefix = f"/blob/{sha}/research/adaptive_growth/{path}/"
        names = set(re.findall(re.escape(prefix) + r"([^#)]+)", index))
        assert {"PROTOCOL.md", "README.md"} <= names
        for name in names:
            git("cat-file", "-e", f"{sha}:research/adaptive_growth/{path}/{name}")


def spares():
    layouts = json.loads(blob(45, "layouts.json"))
    scores = json.loads(blob(45, "scores.json"))
    assert hashlib.sha256(blob(45, "predictions.i8")).hexdigest() == scores["panel_sha256"]
    priors = layouts["inputs"]
    w = sum(Q(a) * Q(p)**2 for a, p in zip(priors["count_mass"], priors["posterior"], strict=True))
    assert w == Q(85, 224)
    full = Q(3, 16) + 18 * (Q(1, 2) - w)
    assert full == Q(33, 14)
    bills = []
    for row in layouts["rows"]:
        cells = [(full + common + w * private, n) for common, private, n in row["census"]]
        assert sum(n for _, n in cells) == row["labeled"]
        best = min(cost for cost, _ in cells)
        assert sum(n for cost, n in cells if cost == best) == row["optimal_count"]
        assert best == Q(row["optimum"]) == full + (9 - 3 * row["s"]) * w
        bills.append(best)
    assert sum(r["labeled"] for r in layouts["rows"]) == 3258720
    assert bills == list(map(Q, scores["fixed"])) and len(bills) == 4
    edit = Q(scores["editable"])
    assert bills[0] - edit == Q(33, 64) and bills[1] < edit
    ties = [(edit - cost) / i for i, cost in enumerate(bills[1:], 1)]
    assert ties == [Q(279, 448), Q(789, 896), Q(433, 448)]
    assert len({cost + i * Q(255, 224) for i, cost in enumerate(bills)}) == 1
    print("#45 per-spare ties against editing", *ties)


def selection():
    # A repeated position of a known type reveals nothing and still costs one.
    # Collapse duplicates only for the queries. All copies count in the sum.
    worlds = ("001", "011", "100", "101")
    rows = blob(46, "results.txt").decode().splitlines()
    for m in (1, 2, 3, 4):
        def solve(pool, order, adaptive):
            margins = [2 * m * w.count("1") - 3 * m for w in pool]
            stop = min(max(0, max(margins)), max(0, -min(margins)))
            choices = []
            for i in (order if adaptive else order[:1]):
                rest = tuple(k for k in order if k != i)
                groups = [tuple(w for w in pool if w[i] == bit) for bit in "01"]
                choices.append(1 + max(solve(g, rest, adaptive) for g in groups if g))
            return min([stop] + choices)

        a = solve(worlds, (0, 1, 2), True)
        f = min(solve(worlds, p, False) for p in permutations(range(3)))
        assert (a, f) == (min(m, 2), min(m, 3))
        row, = (s for s in rows if s.startswith(f"n={6*m} worlds=4 "))
        assert f"adaptive={a} " in row and f"fixed={f} " in row
    print("#46 adaptive and fixed with stopping checked at margins 1 through 4")


def near(value, expected, tolerance=Q("0.000000000002")):
    assert abs(value - Q(expected)) <= tolerance, (value, expected)


def feedback():
    data = blob(47, "results.txt").decode()
    short = next(s for s in data.splitlines() if s.startswith("c=5/32 One="))
    values = dict(t.split("=") for t in short.split())
    assert Q(values["One"]) - Q(values["Plan"]) == Q(103, 112640) < Q(1, 2)
    for price, penalty, margin, forced in [
        ("1/32", Q(23, 1024), "0.141562557740", "0.051126148786"),
        ("5/32", Q(1, 64), "0.065718078380", "0.207117256378"),
    ]:
        block = data.split(f"c={price} F=1/2\n")[1].split("\n\n")[0]
        avg, world_i, actions = {}, {}, {}
        for line in block.splitlines():
            words = line.split()
            if words[1] in ("avg", "I"):
                name = words[0]
                error, reads, charge, operating, paid = map(Q, words[2:])
                near(charge, Q(price) * reads)
                near(error + charge, operating)
                near(paid - operating, 0 if name == "One" else Q(1, 2))
                (avg if words[1] == "avg" else world_i)[name] = paid
            if words[0].startswith("force="):
                fields = dict(w.split("=") for w in words)
                actions[fields["force"]] = [Q(fields[k]) for k in ("now", "later", "total")]
        paid = avg.pop("Plan")
        near(min(avg.values()) - paid, margin)
        best = min((actions[k] for k in "XZ"), key=lambda a: a[2])
        now, later, total = actions["B"]
        assert now - best[0] == penalty
        near(best[1] - later - penalty, forced)
        near(best[2] - total, forced)
        if price == "5/32":
            assert world_i["One"] < world_i["Plan"]
        print("#47 price", price, "forced-action margin", forced, "installed margin", margin)


def ordering():
    table = json.loads(blob(48, "results.json"))
    plans = table["p28_at_0200"]
    bills = {code: Q(r["bill"]) for code, r in plans.items()}
    assert bills["1"] < bills["11"] and bills["2"] < bills["22"]
    assert min(bills, key=bills.get) == "21"
    positive = Q(28, 100) * Q(72, 100)
    assert 1 + 2 * positive == Q(plans["21"]["slots"])
    near(min(bills["1"], bills["2"]) - bills["21"], "0.01590824169949")
    gaps = []
    for price in ("0.021", "0.100", "0.200", "0.300"):
        policies = table["bills"][price]
        for policy in policies.values():
            near(sum(Q(policy[k]) for k in ("mse", "diagnostic", "routing", "compute", "capacity")),
                 policy["total"])
            near(Q(price) * Q(policy["slots"]), policy["capacity"])
        late, early = policies["Late"], policies["Early"]
        gaps.append(Q(early["total"]) - Q(late["total"]))
        if price == "0.021":
            assert late["total"] == policies["Skip"]["total"] and not Q(late["diagnostic"])
            assert Q(late["mse"]) > Q(policies["Two"]["mse"])
        if price == "0.300":
            assert late["total"] == policies["One"]["total"] and Q(late["diagnostic"]) > 0
        if price in ("0.100", "0.200"):
            assert (Q(late["slots"]) < Q(early["slots"])) == (price == "0.100")
    assert gaps == list(map(Q, ("0", "0.00899003437359", "0.00340356430080", "0")))
    print("#48 Early minus Late", *(float(g) for g in gaps))


def audits():
    rows = list(csv.DictReader(blob(49, "results.csv").decode().splitlines()))
    world, = (row for row in rows if row["design"] == "world")
    fresh = {int(row["n"]): row for row in rows if row["design"] == "fresh"}
    assert len(rows) == 25 and Q(world["purchase"]) == Q(6355, 6752)
    for n in range(5):
        row = fresh[n]
        assert (Q(row["purchase"]) < Q(world["purchase"])) == (n >= 2)
        if n < 4:
            assert Q(row["fit_lower"]) > Q(world["fit_upper"])
        else:
            assert Q(row["fit_upper"]) < Q(world["fit_lower"])
    text = blob(49, "disclosure.txt").decode()
    maxima = [Q(x) for x in re.findall(r"^\d+ max H (\S+)", text, re.M)]
    assert len(maxima) == 9 and max(maxima[:8]) < Q(7, 8) < maxima[8]

    # The two audits either share a single hidden source or redraw it.
    vote = {True: {"+": Q(7, 16), "-": Q(1, 16), "0": Q(1, 2)},
            False: {"+": Q(1, 16), "-": Q(7, 16), "0": Q(1, 2)}}

    def probability(p, pair, same):
        a, b = pair
        x, z = vote[True], vote[False]
        if same:
            return p * x[a] * x[b] + (1-p) * z[a] * z[b]
        return (p * x[a] + (1-p) * z[a]) * (p * x[b] + (1-p) * z[b])

    for weight, gap in [(Q(1), Q(-9, 512)), (Q(3, 2), Q(81, 8192))]:
        totals = []
        for same in (True, False):
            gains = {}
            for pair in product("0+-", repeat=2):
                low, high = (probability(p, pair, same) for p in (Q(5, 8), Q(7, 8)))
                gains["".join(pair)] = max(0, low - weight * high)
            if weight == Q(3, 2):
                assert {k for k in gains if gains[k]} == {"--", "0-", "-0"}
                assert gains["0-"] == gains["-0"] == Q(5, 256)
            totals.append(sum(gains.values()))
        if weight == Q(3, 2):
            assert totals == [Q(37, 512), Q(511, 8192)]
        assert totals[0] - totals[1] == gap
        assert f"weight {weight} one minus fresh {gap}" in text
    print("#49 crossings 2, 4, 8 and corrected two-audit totals", *totals)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions.")
    references()
    spares()
    selection()
    feedback()
    ordering()
    audits()

"""Read only released Git blobs. Run from this checkout with Python 3.12."""
import csv
from fractions import Fraction as Q
import io
import json
import math
from pathlib import Path
import re
import statistics
import subprocess


INDEX = Path(__file__).with_name("EVIDENCE.md").read_text()
PROJECT = "https://github.com/wenhaoquestion/information-driven-neural-growth"
BASE = "d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06"
# PR, reviewed commit, independent review, owned directory
SOURCES = {
    29: ("ef58e09a2c70eb513f6ed28891a4ea46c67fc217", 6533710885,
         "research/structural_adaptation_20261228/history"),
    31: ("630e5a0d989b712322900410da14a2d62f475d70", 6533952193,
         "research/adaptive_growth/24-discovery"),
    32: ("ec03a0461652f2966c262eada5438139e1af280f", 6534227111,
         "research/adaptive_growth/26-mechanism"),
    33: ("9911f18968a0dfb74ae21e0ed7dd69e4b936bcf3", 6534130194,
         "research/adaptive_growth/27-formal"),
    34: ("e058959c1532d66ac65755f40cbcdb77cb0b512b", 6534189792,
         "research/adaptive_growth/28-synthetic"),
    35: ("d3fdf728b40eed6d03b16d2e1455e19d2abb4934", 6534001693,
         "research/adaptive_growth/25-theory"),
}


def git(*args):
    return subprocess.check_output(["git", *args])


def read(pr, name):
    sha, _, folder = SOURCES[pr]
    return git("cat-file", "blob", f"{sha}:{folder}/{name}").decode()


def table(pr, name):
    return list(csv.DictReader(io.StringIO(read(pr, name))))


def links():
    assert f"{PROJECT}/commit/{BASE}" in INDEX
    for pr, (sha, review, folder) in SOURCES.items():
        assert f"{PROJECT}/pull/{pr})" in INDEX
        assert f"{PROJECT}/commit/{sha}" in INDEX
        assert f"{PROJECT}/pull/{pr}#pullrequestreview-{review}" in INDEX
        assert git("merge-base", BASE, sha).decode().strip() == BASE
        prefix = f"{PROJECT}/blob/{sha}/{folder}/"
        paths = set(re.findall(re.escape(prefix) + r"([^#)]+)", INDEX))
        assert {"README.md", "PROTOCOL.md"} <= paths
        for name in paths:
            git("cat-file", "-e", f"{sha}:{folder}/{name}")
    old = "70e8030e77b8bdefcb39a35473686a2184da3231"
    head, _, folder = SOURCES[32]
    assert git("diff", "--name-only", old, head).decode().splitlines() == [folder + "/README.md"]
    assert "pull/32#pullrequestreview-6534052703" in INDEX


def pairs(rows, law, key, bill, seeds, left, right, expected, wins):
    selected = [r for r in rows if r["law"] == law and r[key] in (left, right)]
    values = {(int(r["seed"]), r[key]): float(r[bill]) for r in selected}
    assert len(selected) == len(values) == 2 * len(seeds)
    diffs = [values[i, left] - values[i, right] for i in seeds]
    assert all(map(math.isfinite, diffs))
    mean = statistics.mean(diffs)
    spread = 3 * statistics.stdev(diffs) / math.sqrt(len(diffs))
    assert abs(mean - expected) < 5.1e-7 and sum(d > 1e-12 for d in diffs) == wins
    print(f"{law} {left} minus {right}: {mean:+.6f} [{mean-spread:+.6f}, {mean+spread:+.6f}]")
    return mean - spread, mean + spread


def histories():
    rows = table(29, "accounts.csv")
    assert len(rows) == 1440
    for left, right, mean, wins in [("A1", "W1", -.013030, 10), ("A0", "W1", -.001932, 20),
                                    ("W0", "W1", .030657, 42), ("A0", "A1", .011098, 35)]:
        lo, hi = pairs(rows, "drift", "arm", "bill", range(48), left, right, mean, wins)
        if left == "A1":
            assert hi < -1e-12
        elif right == "W1" and left == "A0":
            assert lo < 0 < hi
        else:
            assert lo > 1e-12
    pairs(rows, "rapid", "arm", "bill", range(48), "W0", "W1", .028633, 37)
    for arm, total in [("W0", 2168), ("W1", 1078)]:
        values = [int(r["wide"]) for r in rows if r["law"] == "rapid" and r["arm"] == arm]
        assert len(values) == 48 and sum(values) == total


def wiring():
    data = json.loads(read(31, "results.json"))
    p = data["primary"]
    assert (p["K"], p["q"], p["c"]) == (3, "1/4", 2)
    assert Q(p["fixed"]) - Q(p["editable"]) == Q(p["saving"]) == Q(33, 64)
    assert Q(p["switch_mass"]) * 3 * (Q(39, 14) - 2) == Q(33, 64)
    assert (Q(p["editable"]) - Q(p["union_at_zero"])) / 3 == Q(p["spare_tie"]) == Q(433, 448)
    savings = [Q(r["fixed"]) - Q(r["editable"]) for r in data["cases"]]
    assert (len(savings), sum(x > 0 for x in savings), savings.count(0)) == (84, 25, 59)


def sharing():
    rows = table(32, "evidence/paired.csv")
    assert len(rows) == 4096
    for rival, mean, wins in [("skip", .008334, 45), ("mirror", .010326, 64),
                              ("bayes_match", -.033358, 0), ("project_skip", -.046924, 0)]:
        pairs(rows, "nominal", "method", "price", range(1000, 1064), rival, "hard", mean, wins)
    for law, count in [("nominal", 7), ("null", 10), ("weak", 9), ("compressed", 10)]:
        cases = {(r["method"], int(r["seed"])): float(r["price"]) for r in rows if r["law"] == law}
        rivals = {m for m, _ in cases} - {"hard"}
        assert len(rivals) == 15 and len(cases) == 1024
        defeats = 0
        for m in rivals:
            d = [cases[m, i] - cases["hard", i] for i in range(1000, 1064)]
            defeats += (max(map(abs, d)) <= 1e-12 or
                        statistics.mean(d) + 3 * statistics.stdev(d) / 8 < -1e-12)
        assert defeats == count


def blocks():
    text = read(33, "examples.txt")
    rows = re.findall(r"cases=(\d+) strict_savings=(\d+) stop_ties=(\d+)", text)
    cases, savings, ties = (sum(map(int, col)) for col in zip(*rows))
    assert (cases, savings, ties) == (13881, 2427, 11454)
    assert cases == savings + ties
    extras = re.findall(r"^T=(\d+) .* optimum=(\d+)$", text, re.M)
    assert extras == [("4", "3"), ("1", "1")] and cases + len(extras) == 13883
    for label, size, optimal in (("product", 343, 3), ("coupled", 19, 2)):
        row, = [r for r in text.splitlines() if r.startswith(f"{label} worlds={size} ")]
        assert row.endswith(f"adaptive={optimal} best_fixed=3")


def feedback():
    rows = table(34, "grid.csv")
    assert len(rows) == 774
    means = {(r["rho"], r["prior"], int(r["b"])): r for r in rows if r["world"] == "mean"}
    balanced = [Q(r["add_minus_skip_fee"]) for (_, p, _), r in means.items() if p == "1/2"]
    assert (len(balanced), sum(x > 0 for x in balanced), balanced.count(0)) == (256, 253, 3)
    savings = [Q(means["3/4", "1/2", b]["one_minus_add"]) for b in range(1, 65)]
    assert all(x < 0 for x in savings[:17]) and all(x > 0 for x in savings[17:])
    assert [round(float(savings[i]), 6) for i in (0, 16, 17, 63)] == [-2.097590, -.090304, .047478, 6.5]
    for p, saving in [("5/8", Q(41, 16)), ("7/8", -Q(31, 16))]:
        assert Q(means["3/4", p, 64]["one_minus_add"]) == saving


def stopping():
    thresholds = table(35, "results/thresholds.csv")
    rows = table(35, "results/policies.csv")
    assert len(thresholds) == 216 and sum(Q(r["adaptive_price"]) > 0 for r in thresholds) == 13
    gains = [(Q(r["fixed"]), Q(r["adaptive"])) for r in rows]
    assert (len(gains), gains.count((0, 0)), sum(y > x for x, y in gains)) == (954, 933, 8)
    only, = [r for r in rows if Q(r["fixed"]) == 0 < Q(r["adaptive"])]
    assert [only[k] for k in ("d", "r", "m", "n", "price")] == ["1/2", "1", "8", "4", "1/1024"]
    assert Q(only["adaptive_count"]) == Q(93, 32)
    assert Q(only["adaptive"]) == Q(113, 29184) - Q(93, 32 * 1024) == Q(1931, 1867776)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization so assertions are active.")
    links()
    histories()
    wiring()
    sharing()
    blocks()
    feedback()
    stopping()
    print("Six pinned sources and selected published comparisons checked.")

"""Read sealed R24 field issues; group each issued contrast by class and served feature sets."""

from collections import Counter, defaultdict
import csv
from functools import cache
import gzip
import hashlib
from itertools import groupby
import json
from math import fsum, isclose, log, log1p
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parents[1]
EVAL = HERE / "evaluation"
OLD = HERE.parent / "round_23" / "evaluation"
MODES = ("direct", "global", "staged", "fixed_stump", "fixed_pair", "bank")
SITE = {
    "fremont": ("65db-xm6k", "fremont_bridge_sb", 4775),
    "thomas": ("t8i6-tipf", "pedestrian_northbound", 4125),
}
DELAY = {"delayed": 2, "prompt": 1}


def load(path):
    return json.loads(path.read_bytes())


def hashed(path, digest):
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digest, path


def same(a, b):
    assert isclose(a, b, abs_tol=2e-9, rel_tol=0), (a, b)


@cache
def audit(resource, day):
    return hashlib.sha256(f"R23-A|{resource}|{day}".encode()).digest()[0] < 64


def labels(path, field):
    with gzip.open(path, "rt", newline="") as f:
        out = {}
        for row in csv.DictReader(f):
            t = row["timestamp"]
            assert t not in out
            out[t] = int(row[field]) if row[field] else -1
        return out


def showaxes(features):
    return (
        "+".join(
            "hour≥" + str(j + 1) if j < 23 else ("weekday", "Saturday", "Sunday")[j - 23]
            for j in features
        )
        or "global"
    )


def topology(site, path):
    states = {}
    complete = {}
    pending_install = set()
    ranks = defaultdict(list)
    decisions = defaultdict(list)
    with gzip.open(path, "rt") as file:
        for line in file:
            row = json.loads(line)
            c = row["clock"]
            t = row["block"]
            if row["kind"] == "issue" and t >= 24:
                states[c, t] = {a: tuple(meta["state"][0]) for a, meta in row["arms"].items()}
                complete[c, t] = {a: meta["state"] for a, meta in row["arms"].items()}
                for a, meta in row["arms"].items():
                    r = meta["ranking"]
                    if r is None:
                        continue
                    assert (t - 24) % (DELAY[c] + 3) == 0
                    assert r["history_block_ids"] == list(range(t - DELAY[c] - 3, t - DELAY[c] + 1))
                    pool = [v for v in r["candidates"] if len(v["features"]) == 2]
                    valid = [v for v in pool if v["eligible"]]
                    assert len(valid) <= 69
                    for v in valid:
                        j, k = v["features"]
                        assert 0 <= j < 23 <= k < 26 and min(v["cell_counts"]) >= 8
                    ranks[c, a].append((t, len(pool), len(valid)))
            elif row["kind"] == "release":
                for a, meta in row["arms"].items():
                    r = meta["review"]
                    if r is None:
                        continue
                    orig = r["origin"]
                    eff = r["effective_issue_id"]
                    if eff is not None:
                        assert eff == orig + 3 + DELAY[c] and not r["terminal"]
                    if r["terminal"]:
                        assert eff is None
                    st = r["role_states"]
                    proposed = tuple(st["T"][0]) if "T" in st else None
                    if (
                        a == "direct"
                        and eff is not None
                        and r["decision_role"] == "T"
                        and len(proposed) == 2
                        and not st["I"][0]
                    ):
                        for i in range(orig, eff):
                            assert complete[c, i]["fixed_pair"] == st["T"]
                            pending_install.add((c, i))
                    if (
                        a == "direct"
                        and "S1" in st
                        and (
                            r["decision_role"] == "T"
                            or (site == "thomas" and c == "prompt" and orig == 28)
                        )
                    ):
                        print(
                            " pair gate",
                            site,
                            c,
                            orig,
                            showaxes(proposed),
                            [(k, round(v, 6)) for k, v in sorted(r["gains"].items())],
                        )
                    if site == "thomas" and c == "prompt" and orig == 28 and a == "direct":
                        staged = row["arms"]["staged"]["review"]
                        assert (
                            st["I"] == staged["role_states"]["I"]
                            and st["R"] == staged["role_states"]["R"]
                        )
                        assert (
                            st["S0"] == staged["role_states"]["T"] and staged["installed_role"] == "T"
                        )
                        assert r["vetoes"] == ["ts0"]
                        same(staged["gains"]["ti"], r["gains"]["ti"] - r["gains"]["ts0"])
                    decisions[c, a].append(
                        (orig, proposed, r["decision_role"], eff, tuple(r["vetoes"]), r["terminal"])
                    )
    assert len(states) == 48
    for (c, a), rows in decisions.items():
        for orig, proposed, role, eff, vetoes, terminal in rows:
            if eff is not None and role == "T":
                assert states[c, eff][a] == proposed
    return states, ranks, decisions, pending_install


def score_site(site):
    directory = EVAL / site
    resource, field, denom = SITE[site]
    # Both files are created after the operational issue ledger is sealed.
    rec = load(directory / "execution_receipt.json")
    reproduction = load(directory / "reproduction.json")
    assert reproduction["verified"] and (reproduction["status"], reproduction["site"]) == (
        "passed",
        site,
    )
    hashed(directory / "execution_receipt.json", reproduction["original_receipt_sha256"])
    hashed(directory / "results.json", reproduction["sha256"]["results.json"])
    result = load(directory / "results.json")
    assert (
        rec["site"],
        rec["status"],
        result["site"],
        result["resource_id"],
        result["field_ids"][0],
    ) == (site, "passed", site, resource, field)
    assert result["original_panel_sha256"] == rec["sha256"]["panels.csv.gz"]
    for name in ("panels.csv.gz", "issues.jsonl.gz", "work.json"):
        assert rec["sha256"][name] == reproduction["sha256"][name]
        hashed(directory / name, rec["sha256"][name])
    assessment = OLD / "source" / site / "assessment.csv.gz"
    hashed(assessment, result["source_sha256"]["assessment.csv.gz"])
    physical = labels(assessment, field)
    feed = EVAL / "source" / site / "feedback.csv.gz"
    hashed(feed, result["source_sha256"]["feedback.csv.gz"])
    feedback = labels(feed, field)
    assert physical.keys() == feedback.keys()
    states, ranks, decisions, pending_install = topology(site, directory / "issues.jsonl.gz")
    totals = defaultdict(lambda: defaultdict(Counter))
    grouped = defaultdict(lambda: defaultdict(Counter))
    rows_count = defaultdict(Counter)
    months = defaultdict(Counter)
    phases = defaultdict(Counter)
    seen = defaultdict(set)
    with gzip.open(directory / "panels.csv.gz", "rt", newline="") as file:
        for (c, t), iterator in groupby(
            csv.DictReader(file), lambda row: (row["clock"], int(row["block"]))
        ):
            rows = list(iterator)
            if t < 24:
                continue
            axes = states[c, t]
            matched = {k: axes[k] == axes["direct"] for k in ("staged", "fixed_pair")}
            for k, flag in matched.items():
                months[c, k][flag] += 1
            counted = Counter()
            current = defaultdict(lambda: defaultdict(list))
            changed = defaultdict(Counter)
            for row in rows:
                stamp = row["timestamp"]
                y = physical[stamp]
                held = audit(resource, stamp[:10])
                assert stamp not in seen[c]
                seen[c].add(stamp)
                assert feedback[stamp] == (-1 if held else y)
                if y < 0 or not held:
                    continue
                counted[y] += 1
                p = {a: float(row["m_" + a]) for a in MODES}
                for a, v in p.items():
                    assert 0 < v < 1
                    current[a][y].append(-log(v) if y else -log1p(-v))
                    changed[a][y] += int(v != p["direct"])
            rows_count[c].update(counted)
            for a in MODES:
                for y in (0, 1):
                    loss = fsum(current[a][y])
                    totals[c][a][y] += loss
                    if a in matched:
                        key = c, a, matched[a]
                        agg = grouped[key][y]
                        agg["rows"] += counted[y]
                        agg["changed"] += changed[a][y]
                        agg["gain"] += loss - fsum(current["direct"][y])
            phase = (
                "confirming"
                if (c, t) in pending_install
                else "committed"
                if len(axes["direct"]) == 2
                else "other"
            )
            item = phases[c, phase]
            item["months"] += 1
            item["held"] += sum(counted.values())
            for y in (0, 1):
                item[y] += fsum(current["fixed_pair"][y]) - fsum(current["direct"][y])
    work = load(directory / "work.json")
    prices = load(directory / "standalone_costs.json")
    hashed(directory / "execution_receipt.json", prices["execution_receipt_sha256"])
    for c, d in DELAY.items():
        results = result["scenarios"]["permanent"]["clocks"][c]["all"]
        assert len(seen[c]) == 17540 and sum(rows_count[c].values()) == denom
        direct = totals[c]["direct"]
        native = results["arms"]
        for a in MODES:
            scores = native[a]["a"]["withheld"]
            for y, k in enumerate(("quiet", "busy")):
                same(scores["by_class"][k]["nats"], totals[c][a][y])
                assert scores["by_class"][k]["n"] == rows_count[c][y]
            same(scores["observed_nats"], sum(totals[c][a].values()))
        print(site, c, "quiet/busy", dict(sorted(rows_count[c].items())))
        print(
            " direct total",
            round(sum(direct.values()), 6),
            "of",
            len(native),
            "arms; direct rank",
            native["direct"]["a"]["withheld"]["rank"],
        )
        for a in MODES[1:]:
            gains = [totals[c][a][y] - direct[y] for y in (0, 1)]
            vals = results["comparisons"]["direct_vs_" + a]["a"]["withheld"]
            for i, k in enumerate(("quiet", "busy")):
                same(gains[i], vals["by_class"][k]["nats"])
            same(sum(gains), vals["observed_nats"])
            print(" ", a, "quiet/busy/total", *(round(v, 6) for v in (*gains, sum(gains))))
        for a in ("staged", "fixed_pair"):
            split = []
            for flag in (True, False):
                grouping = grouped[c, a, flag]
                tally = [sum(m[k] for m in grouping.values()) for k in ("rows", "changed", "gain")]
                split.append((months[c, a][flag], *tally))
            same(fsum(x[3] for x in split), sum(totals[c][a].values()) - sum(direct.values()))
            print(
                " ",
                a,
                "matches direct axes / differs (months,held,changed,gain)",
                [(n, m, ch, round(v, 6)) for n, m, ch, v in split],
            )
        for name in ("confirming", "other", "committed"):
            item = phases[c, name]
            print(
                " fixed pair minus direct",
                name,
                "months/held/quiet/busy/total",
                item["months"],
                item["held"],
                *(round(v, 6) for v in (item[0], item[1], item[0] + item[1])),
            )
        same(
            sum(phases[c, k][y] for k in ("confirming", "other", "committed") for y in (0, 1)),
            sum(totals[c]["fixed_pair"].values()) - sum(direct.values()),
        )
        for a in ("direct", "staged", "fixed_pair"):
            route = [
                (t, showaxes(states[c, t][a]))
                for t in range(24, 48)
                if t == 24 or states[c, t][a] != states[c, t - 1][a]
            ]
            scans = ranks[c, a]
            ops = work["clocks"][c]["arms"][a]["scored"]
            if a == "fixed_pair":
                assert all(scanned == 325 for _, scanned, eligible in scans)
            print(
                " ",
                a,
                "served from absolute month",
                route,
                "pair scans / eligible",
                sum(x for _, x, y in scans),
                sum(y for _, x, y in scans),
                "all structural scans / eligible",
                ops["structural_candidates"],
                ops["eligible_candidates"],
            )
            if a != "fixed_pair":
                print("  gate (origin,proposed,role,effective,vetoes,terminal)", decisions[c, a])
        cost = []
        for a in ("direct", "staged", "fixed_pair", "bank"):
            cost_record = prices["clocks"][c][a]
            passes = cost_record["passes_ns"]
            assert len(passes) == 3
            for run in passes:
                for phase, ns in run["standalone"].items():
                    assert ns == run["bank"].get(phase, 0) + run.get("residual", {}).get(phase, 0)

            def per(component, phases):
                return median(
                    sum(v.get(component, {}).get(phase, 0) for phase in phases) for v in passes
                ) / (17540 * 1000)

            issuing = ("cut_issue", "scored_issue")
            releasing = ("scored_release", "terminal_release")
            for key, comp, phases_ in (
                ("median_scored_issue_us_per_hour", "standalone", issuing),
                ("incremental_issue_us_per_hour", "residual", issuing),
                ("median_scored_release_us_per_hour", "standalone", releasing),
            ):
                same(cost_record[key], per(comp, phases_))
            cost.append(
                tuple(
                    round(v, 3)
                    for v in (
                        per("standalone", issuing),
                        per("residual", issuing),
                        per("standalone", releasing),
                    )
                )
            )
        print(
            " priced issue/incremental issue/release microseconds per intended hour (direct/staged/fixed pair/bank)",
            cost,
        )
        if site == "thomas" and c == "prompt":
            assert results["comparisons"]["direct_vs_global"]["changed_a"] == 0
        ordered = sorted((v["a"]["withheld"]["observed_nats"], k) for k, v in native.items())
        print(" held ranking", [(k, round(v, 4)) for v, k in ordered])


if __name__ == "__main__":
    for s in SITE:
        score_site(s)

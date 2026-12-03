"""Read-only R18 two-predictor prefix certificate. Run with the repository Python."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
NAMES = ("reference", "proposal", "bayes")
COLUMNS = ("prior", "lane_adv", "slack", "mix_minus_best")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def score_path(panels, delay, cap, warm):
    lane_gain = np.zeros(delay)
    totals = np.zeros(3)
    n = 0
    nvalid = 0
    slack = 0.
    min_local = 0.
    max_error = 0.
    max_weight_error = 0.
    for t, (original, prob, y, valid, exposure) in enumerate(panels):
        assert original == t and prob.shape == (3, len(y)) and len(y) <= cap
        assert np.all(np.isfinite(prob)) and np.all((prob > 0) & (prob < 1))
        lane = t % delay
        weight = 1. / (1. + np.exp(-lane_gain[lane] / cap))
        max_weight_error = max(max_weight_error, abs(weight - exposure))
        assert max_weight_error < 5e-13
        predicted = (1. - weight) * prob[0] + weight * prob[1]
        np.testing.assert_allclose(prob[2], predicted, atol=5e-13, rtol=0)
        if t < warm:
            assert np.array_equal(prob[0], prob[1]) and np.array_equal(prob[0], prob[2])
            continue
        assert np.all((y[valid] == 1) | (y[valid] == 0))
        p = prob[:, valid]
        logs = np.where(y[valid] == 1, np.log(p), np.log1p(-p))
        totals -= logs.sum(axis=1)
        g, v = (logs[1:] - logs[0]).sum(axis=1)
        # Relative-to-reference Hölder panel bound using the actual issue weight.
        local = v - cap * np.log1p(exposure * np.expm1(g / cap))
        min_local = min(min_local, local)
        assert local >= -2e-10
        slack += local
        lane_gain[lane] += g
        prior = cap * np.sum(np.log(2.) - np.logaddexp(0., -abs(lane_gain) / cap))
        advantage = np.maximum(0., lane_gain).sum() - max(0., lane_gain.sum())
        actual = totals[2] - min(totals[:2])
        max_error = max(max_error, abs(actual - (prior - advantage - slack)))
        assert advantage >= -1e-11 and actual <= prior - advantage + 2e-8
        assert prior <= delay * cap * np.log(2.) + 1e-10 and max_error < 2e-8
        n += 1
        nvalid += int(valid.sum())
    assert n > 0
    return (np.array([prior, advantage, slack, actual]), n, nvalid, min_local,
            max_error, max_weight_error)


def fixture():
    # A reference winner on the even lane, a proposal winner on the odd lane,
    # an uneven panel, conflicting outcomes and a fully missing release.
    panels = []
    r = .75
    p = .25
    gain = [0., 0.]
    for t, labels in enumerate(([1, 1], [0, 0], [1, 0], [0], [-1], [0, 1])):
        y = np.array(labels)
        weight = 1 / (1 + np.exp(-gain[t % 2] / 2))
        probs = np.array([[x] * len(y) for x in (r, p, r + weight * (p - r))])
        panels.append((t, probs, y, y >= 0, weight))
        gain[t % 2] += (sum(y == 0) - sum(y == 1)) * np.log(3)
    result, n, rows, *_ = score_path(panels, 2, 2, 0)
    assert result[1] > 2 and result[2] > .3 and n == 6 and rows == 9
    print("fixture", dict(zip(COLUMNS, result.round(6).tolist())))


def controlled():
    base = ROUND / "prototype" / "results"
    meta = read_json(base / "controlled.json")
    assert digest(base / "controlled.json") == read_json(base / "runtime.json")["controlled_sha256"]
    pi = [meta["policies"].index(k) for k in NAMES]
    ix = meta["wrapper_policies"].index("bayes")
    results = defaultdict(list)
    for law in meta["laws"]:
        name = law + ".npz"
        assert digest(base / name) == meta["ledgers"][name]
        with np.load(base / name, allow_pickle=False) as archive:
            for seed in meta["seeds"]:
                prefix = f"seed_{seed}_"
                prob = archive[prefix + "probabilities"][:, pi]
                y, valid = (archive[prefix + k] for k in ("labels", "valid"))
                exposure = archive[prefix + "exposures"][:, ix]
                release = archive[prefix + "release_before_issue"]
                assert len(y) == meta["warm_blocks"] + meta["scored_blocks"]
                for di, delay in enumerate(meta["delays"]):
                    times = np.arange(len(y)) + delay
                    assert np.array_equal(release[di], np.where(times < len(y), times, -1))
                    panels = ((t, prob[di, :, t], yt, valid[t], exposure[di, t])
                              for t, yt in enumerate(y))
                    results[(law, delay)].append(score_path(panels, delay, meta["block_rows"], meta["warm_blocks"]))
    work = defaultdict(list)
    source = "replace.jsonl.gz"
    assert digest(base / source) == meta["event_ledgers"][source]
    issued_us = defaultdict(list)
    seeds = []
    with gzip.open(base / source, "rt") as stream:
        for line in stream:
            row = json.loads(line)
            seeds.append(row["seed"])
            assert row["law"] == "replace"
            for delay in meta["delays"]:
                policies = row["clocks"][str(delay)]["policies"]
                assert policies["bayes"]["shared_ingredients"] == list(NAMES[:2])
                arms = [policies[k]["work"] for k in NAMES]
                work[("replace", delay)].append(work_row(arms))
                ns = sum(row["timing"][str(delay)][k]["scored_issue_ns"] for k in NAMES)
                issued_us[delay].append(ns / (1000 * arms[2]["scored"]["issued_rows"]))
    for delay, values in issued_us.items():
        print("replace", delay, "mean attributed issue µs per scored row", round(np.mean(values), 6))
    assert sorted(seeds) == sorted(meta["seeds"])
    return results, work


def public():
    base = ROUND / "evaluation"
    files = read_json(base / "execution_receipt.json")["sha256"]
    for name in ("panels.csv.gz", "issues.jsonl.gz", "work.json"):
        assert digest(base / name) == files[name]
    panels = defaultdict(list)
    issues = {}
    clocks = {"delayed": 2, "prompt": 1}
    with gzip.open(base / "panels.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            key = (row["clock"], int(row["block"]))
            panels[key].append(tuple(float(row["p_" + name]) for name in NAMES)
                               + (int(row["y"]) if row["y"] else -1,))
    with gzip.open(base / "issues.jsonl.gz", "rt") as stream:
        for line in stream:
            row = json.loads(line)
            if row["kind"] == "issue":
                clock, t = row["clock"], row["block"]
                assert (clock, t) not in issues
                delay = clocks[clock]
                rec = row["wrappers"]["bayes"]
                assert rec["lane"] == t % delay and rec["row_count"] == len(panels[clock, t])
                if t >= delay:
                    assert row["due"] == row["mix_release"]["bayes"]["block_id"] == t - delay
                issues[clock, t] = rec["exposure"]
    assert set(issues) == set(panels)
    results, work = {}, {}
    ledger = read_json(base / "work.json")
    for clock, delay in clocks.items():
        blocks = []
        for _, t in sorted(key for key in panels if key[0] == clock):
            data = np.array(panels[(clock, t)]).T
            blocks.append((t, data[:3], data[3], data[3] >= 0, issues[clock, t]))
        assert len(blocks) == 56
        results[("public", delay)] = [score_path(blocks, delay, 1488, 48)]
        arms = ledger["clocks"][clock]["after_terminal"]["arms"]
        work[("public", delay)] = [work_row([arms[k] for k in NAMES])]
    # This derived resource table prices the standalone head and one calendar.
    with (base / "costs.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["arm"] == "bayes":
                assert row["required_native_components"] == "reference+proposal+bayes"
                assert row["simultaneous_forecast_heads"] == "2" and row["calendar_component_count"] == "1"
                print("public", clocks[row["clock"]], "issue/release µs per intended row",
                      round(float(row["combined_issue_us"]), 6), round(float(row["combined_release_us"]), 6))
    return results, work


WORK_COLS = ("issued/expert", "two-cut-derivs", "prop-search-fit-calls", "prop-search-derivs",
             "prop-shadow-rows", "blend-rows", "input-reads", "expert-scores", "updates",
             "terminal", "pending-written-bytes")


def work_row(arms):
    r, p, b = [a["scored"] for a in arms]
    assert r["issued_rows"] == p["issued_rows"] == b["issued_rows"] == b["blend_rows"]
    assert r["valid_rows"] + p["valid_rows"] == b["bayes_eligible_expert_rows"]
    assert r["issued_rows"] + p["issued_rows"] == b["input_probability_reads"]
    assert b["bayes_updates"] == b["release_blocks"] and r["fit_calls"] == 0
    assert all(a["cut_work"]["fit_calls"] == 1 for a in arms[:2])
    return [r["issued_rows"], sum(a["cut_work"]["fit_derivative_evaluations"] for a in arms[:2]),
            p["fit_calls"], p["fit_derivative_evaluations"], p["shadow_rows_issued"],
            b["blend_rows"], b["input_probability_reads"], b["bayes_eligible_expert_rows"],
            b["bayes_updates"], b["terminal_releases"], b["pending_bytes_written"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true", help="run the synthetic check alone")
    args = parser.parse_args()
    fixture()
    if args.fixture:
        return
    ctrl, ctrl_work = controlled()
    pub, pub_work = public()
    print("law/clock, paths, issue prefixes, valid rows, final mean:", *COLUMNS)
    for key, group in (ctrl | pub).items():
        print(*key, len(group), sum(row[1] for row in group), sum(row[2] for row in group),
              *np.mean([row[0] for row in group], axis=0).round(6))
    for name, groups in (("controlled", ctrl), ("public", pub)):
        rows = [r for group in groups.values() for r in group]
        print(name, "minimum panel slack (including zero), largest prefix identity/weight errors",
              min(r[3] for r in rows), max(r[4] for r in rows), max(r[5] for r in rows))
    print("mean work per path", *WORK_COLS)
    for key, rows in (ctrl_work | pub_work).items():
        print(*key, *np.mean(rows, axis=0).round(3))


if __name__ == "__main__":
    main()

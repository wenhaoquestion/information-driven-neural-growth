"""Recover each arm's target losses on each common continuation and subtract its frozen comparator."""

import argparse
import csv
from collections import defaultdict
from itertools import groupby
import gzip
import json
from pathlib import Path
import numpy as np

from frozen_persistence_controlled import (
    HERE,
    NEW,
    RAW,
    METRICS,
    sha,
    summarize,
    write_json,
)


def group_key(row):
    return (row["law"], int(row["seed"]), int(row["delay"]), row["order"])


def arm_prices(previous, gain, order):
    """Only the current switch differs; different orders exchange which path is new."""
    if order == "G_prefix":
        old_u = previous.copy()
        return old_u, old_u - gain
    assert order == "U_prefix"
    old_g = previous.copy()
    return old_g + gain, old_g


def fixture():
    previous = np.array(
        [[3.0, 2.0, 2.0, 1.0], [5.0, 3.0, 0.0, 2.0], [8.0, 2.0, 2.0, 3.0]]
    )
    delta = np.array([[0.1, 0.2, 0.3, 0.4], [0.2, 0.3, 0.2, 0.1], [0.1, 0.1, 0.2, 0.3]])
    for order in ("G_prefix", "U_prefix"):
        u, g = arm_prices(previous, delta, order)
        np.testing.assert_allclose(u - g, delta)
        chain = (g if order == "G_prefix" else u).copy()
        late_delta = np.array([[0.4, -0.1, 0.7, -0.2]])
        u2, g2 = arm_prices(chain[2:], late_delta, order)
        np.testing.assert_allclose(u2 - g2, late_delta)
        np.testing.assert_array_equal((u2 if order == "G_prefix" else g2), chain[2:])
        assert np.array_equal(previous[0], [3.0, 2.0, 2.0, 1.0])
    return "PASS"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", action="store_true")
    args = ap.parse_args()
    status = fixture()
    if args.fixture:
        print(status)
        return
    frozen_file = HERE / "frozen_persistence_controlled.json"
    fo = json.loads(frozen_file.read_bytes())
    assert fo["issues_sha256"] == sha(RAW)
    manifest_path = NEW / "controlled.json"
    mf = json.loads(manifest_path.read_bytes())
    assert (
        sha(manifest_path)
        == json.loads((NEW / "runtime.json").read_bytes())["controlled_sha256"]
    )
    assert mf["source_sha256"]["controlled.json"] == fo["r22_manifest"]
    assert all(
        mf["source_sha256"][name] == value
        for name, value in fo["source_hashes"].items()
        if name.endswith(".npz")
    )
    paths = [NEW / "controlled_horizons.csv.gz", NEW / "controlled_switches.csv.gz"]
    checks = {p.name: sha(p) for p in paths}
    for p in paths:
        assert checks[p.name] == mf["files"][p.name]["sha256"]
    with gzip.open(RAW, "rt") as f:
        cases = {group_key(r): r for r in map(json.loads, f)}
    switch_rows = defaultdict(dict)
    with gzip.open(paths[1], "rt", newline="") as f:
        for row in csv.DictReader(f):
            if int(row["changed"]):
                switch_rows[group_key(row)][int(row["switch_issue"])] = row
    all_expected = {(k, v["issue"]) for k, r in cases.items() for v in r["switches"]}
    assert all_expected == {(k, t) for k, ss in switch_rows.items() for t in ss}
    observed = set()
    peak = 0.0
    nrows = 0
    with gzip.open(paths[0], "rt", newline="") as f:
        for k, group in groupby(csv.DictReader(f), key=group_key):
            rec = cases[k]
            previous = np.array(rec["starting_hybrid_issue_losses"])
            expected = {v["issue"]: v for v in rec["switches"]}
            seen = []
            for t, rows in groupby(group, key=lambda r: int(r["switch_issue"])):
                assert t not in seen
                seen.append(t)
                v = expected[t]
                sw = switch_rows[k][t]
                block = list(rows)
                assert (v["origin"], v["grole"], v["urole"]) == (
                    int(sw["review_origin"]),
                    sw["g_role"],
                    sw["u_role"],
                )
                assert [v["g_tree"], v["u_tree"]] == [
                    json.loads(sw[n]) for n in ("guarded_tree", "unguarded_tree")
                ]
                assert [int(r["target_issue"]) for r in block] == list(range(t, 216))
                assert [int(r["held_n"]) for r in block] == rec["held"][t - 24 :]
                delta = np.array(
                    [[float(r[m + "_gain"]) for m in METRICS] for r in block]
                )
                actual_u, actual_g = arm_prices(previous[t - 24 :], delta, rec["order"])
                first_err = np.max(
                    np.abs(
                        [
                            actual_u[0] - np.array(v["frozen_u"][0]),
                            actual_g[0] - np.array(v["frozen_g"][0]),
                        ]
                    )
                )
                peak = max(peak, float(first_err))
                assert first_err < 1e-10
                assert np.allclose(actual_u - actual_g, delta, atol=1e-12, rtol=0)
                v["native_u"] = actual_u
                v["native_g"] = actual_g
                previous[t - 24 :] = (
                    actual_g if rec["order"] == "G_prefix" else actual_u
                )
                observed.add((k, t))
                nrows += len(block)
            assert seen == sorted(expected)
    assert observed == all_expected
    result = summarize(list(cases.values()), True)
    switch_set = {}
    for k, r in cases.items():
        local = []
        for v in r["switches"]:
            frozen = np.array(v["frozen_u"]) - np.array(v["frozen_g"])
            au = np.array(v["frozen_u"]) - v["native_u"]
            ag = np.array(v["frozen_g"]) - v["native_g"]
            native = v["native_u"] - v["native_g"]
            row = {key: v[key] for key in ("issue", "origin", "grole", "urole")}
            for label, x in [
                ("frozen", frozen),
                ("native", native),
                ("adapt_G", ag),
                ("adapt_U", au),
                ("adapt_G_minus_U", ag - au),
            ]:
                row[label] = [
                    x[sl].sum(axis=0).tolist()
                    for sl in (slice(0, 1), slice(0, 3), slice(3, None))
                ]
            local.append(row)
        switch_set["_".join(map(str, k))] = local
    obj = dict(
        fixture=status,
        source_sha256=checks,
        controlled_manifest_sha256=sha(manifest_path),
        frozen_summary_sha256=sha(frozen_file),
        code_sha256=sha(Path(__file__)),
        first_service_max_abs_error=peak,
        changed_switches=len(observed),
        target_issue_visits=nrows,
        summary=result,
        switch_windows="first, first three, later; losses quiet/busy/expected quiet/expected busy",
        switches=switch_set,
    )
    write_json(HERE / "frozen_persistence_controlled.join.json", obj)
    for k, s in result.items():
        print(
            k,
            {
                label: round(s["estimates"][label]["later"]["held"]["mean"], 3)
                for label in (
                    "frozen",
                    "native",
                    "adapt_g",
                    "adapt_u",
                    "adapt_difference",
                )
            },
            flush=True,
        )


if __name__ == "__main__":
    main()

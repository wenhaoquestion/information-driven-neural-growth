"""Price fixed original R22 actions and join to published R23 hybrid loss differences."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "round_22"
SOURCE = OLD / "prototype" / "results"
NEW = HERE.parent / "prototype" / "results"
sys.path.insert(0, str(OLD / "checks"))
from continuation_controlled import direct, sha, actions  # noqa: E402

STEMS = {"common_subgroup": (2, 1), "persistent": (2,), "stationary": (2,)}
PREFIX = {"G_prefix": "guarded", "U_prefix": "unguarded"}
LABELS = {"I": "incumbent", "P": "parent", "T": "nominee"}
METRICS = ("held_zero", "held_one", "expected_zero", "expected_one")
FIELDS = (
    "base_a",
    "feature_masks",
    "true_a",
    "label_states",
    "assessment_mask",
    "released_labels",
    "a_probabilities",
    "forecast_hash",
)
RAW = HERE / "frozen_persistence_controlled.issues.jsonl.gz"
SEEDS = range(92200, 92224)


def components(p, mask, y, theta):
    low = -np.log1p(-p)
    high = -np.log(p)
    return np.stack(
        (
            (low * ((y == 0) & mask)).sum(axis=1),
            (high * ((y == 1) & mask)).sum(axis=1),
            (low * (1 - theta) * mask).sum(axis=1),
            (high * theta * mask).sum(axis=1),
        ),
        axis=1,
    )


def write_json(p, obj):
    p.write_text(json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n")


def signed_prices(price):
    return np.r_[price[:2].sum(), price[2:].sum(), price]


def estimate(x):
    x = np.array(x)
    assert x.shape == (24,)
    m = float(np.mean(x))
    h = float(1.96 * x.std(ddof=1) / np.sqrt(len(x)))
    return dict(
        mean=m,
        interval=[m - h, m + h],
        positive=int((x > 1e-8).sum()),
        tie=int((abs(x) <= 1e-8).sum()),
        negative=int((x < -1e-8).sum()),
    )


def row_summary(key, items, denominator):
    estimates = {}
    for j, field in enumerate(
        ("held", "expected", "quiet", "busy", "expected_quiet", "expected_busy")
    ):
        x = [items[s][j] for s in SEEDS]
        estimates[field] = estimate(x)
        estimates[field]["nats_per_original_held_reading"] = float(sum(x) / denominator)
    return estimates


def summarize(records, effects):
    cohorts = defaultdict(list)
    for rec in records:
        cohorts[(rec["law"], rec["delay"], rec["order"])].append(rec)
    result = {}
    for k, group in cohorts.items():
        assert sorted(r["seed"] for r in group) == list(SEEDS)
        counts = Counter()
        rows = []
        types = defaultdict(
            lambda: defaultdict(lambda: defaultdict(lambda: np.zeros(6)))
        )
        for r in group:
            s = r["seed"]
            n = r["counts"]
            counts.update(n)
            agg = defaultdict(lambda: defaultdict(lambda: np.zeros(6)))
            distinct = set()
            for v in r["switches"]:
                pos = v["issue"] - 24
                ids = range(pos, 192)
                distinct.update(ids)
                counts["visited_held"] += sum(r["held"][pos:])
                counts["visited_hours"] += 64 * (192 - pos)
                counts["visited_issues"] += 192 - pos
                counts["near_held_visits"] += sum(r["held"][pos : pos + 3])
                counts["later_held_visits"] += sum(r["held"][pos + 3 :])
                raw_u = np.array(v["frozen_u"])
                raw_g = np.array(v["frozen_g"])
                parts = {"frozen": raw_u - raw_g}
                if effects:
                    actual_g = np.array(v["native_g"])
                    actual_u = np.array(v["native_u"])
                    parts.update(
                        native=actual_u - actual_g,
                        adapt_g=raw_g - actual_g,
                        adapt_u=raw_u - actual_u,
                    )
                    parts["adapt_difference"] = parts["adapt_g"] - parts["adapt_u"]
                    assert (
                        np.max(
                            np.abs(
                                parts["adapt_difference"]
                                - (parts["native"] - parts["frozen"])
                            )
                        )
                        < 1e-10
                    )
                for name, vals in parts.items():
                    for window, sl in [
                        ("first", slice(0, 1)),
                        ("near", slice(0, 3)),
                        ("later", slice(3, None)),
                        ("total", slice(None)),
                    ]:
                        score = signed_prices(vals[sl].sum(axis=0))
                        agg[name][window] += score
                        types[v["grole"]][name][window] += score
            counts["distinct_visited_issues"] += len(distinct)
            counts["distinct_visited_held"] += sum(r["held"][i] for i in distinct)
            counts["distinct_visited_hours"] += 64 * len(distinct)
            counts["seeds_zero_switches"] += not len(r["switches"])
            counts["changed_switches"] += len(r["switches"])
            rows.append(
                dict(
                    seed=s,
                    changed=len(r["switches"]),
                    held=n["held"],
                    effects={
                        key: {w: v.tolist() for w, v in windows.items()}
                        for key, windows in agg.items()
                    },
                )
            )
        denom = counts["held"]
        ens = {}
        for label in (
            ("frozen", "native", "adapt_g", "adapt_u", "adapt_difference")
            if effects
            else ("frozen",)
        ):
            ens[label] = {}
            for window in ("first", "near", "later", "total"):
                data = {
                    r["seed"]: r["effects"].get(label, {}).get(window, [0.0] * 6)
                    for r in rows
                }
                ens[label][window] = row_summary(k, data, denom)
        result["_".join(map(str, k))] = dict(
            counts=dict(counts),
            labels=[
                "held",
                "expected",
                "quiet",
                "busy",
                "expected_quiet",
                "expected_busy",
            ],
            estimates=ens,
            by_guarded_role={
                role: {
                    label: {w: vals.tolist() for w, vals in wv.items()}
                    for label, wv in labels.items()
                }
                for role, labels in types.items()
            },
            seeds=rows,
        )
    return result


def frozen():
    manifest = json.loads((SOURCE / "controlled.json").read_bytes())
    assert (
        sha(SOURCE / "controlled.json")
        == json.loads((SOURCE / "runtime.json").read_bytes())["controlled_sha256"]
    )
    assert manifest["seeds"] == list(SEEDS)
    grid = np.asarray(manifest["leaf_offsets"])
    hashes = {}
    records = []
    temp = RAW.with_suffix(".gz.partial")
    with (
        temp.open("wb") as target,
        gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as out,
    ):
        for law, delays in STEMS.items():
            stem = law + "_permanent"
            info = manifest["conditions"][stem]
            archive = SOURCE / info["archive"]
            events = SOURCE / info["events"]
            for p, field in ((archive, "ledgers"), (events, "event_ledgers")):
                hashes[p.name] = sha(p)
                assert hashes[p.name] == manifest[field][p.name]
            with (
                np.load(archive, allow_pickle=False) as z,
                gzip.open(events, "rt") as fp,
            ):
                for seed, hdr, line in zip(SEEDS, info["seeds"], fp, strict=True):
                    rec = json.loads(line)
                    assert (
                        rec["seed"] == seed
                        and rec["array_sha256"] == hdr["array_sha256"]
                    )
                    a = {k: z[f"seed_{seed}_{k}"] for k in FIELDS}
                    for k, v in a.items():
                        assert (
                            hashlib.sha256(
                                np.ascontiguousarray(v).view("u1")
                            ).hexdigest()
                            == hdr["array_sha256"][k]
                        )
                    mask = a["assessment_mask"].astype(bool)
                    y = a["label_states"] & 1
                    theta = a["true_a"]
                    m = a["base_a"]
                    x = a["feature_masks"]
                    assert np.array_equal(
                        mask[24:], a["released_labels"][24:, :, 0] < 0
                    )
                    for delay in delays:
                        ci = manifest["delays"].index(delay)
                        for order, mode in PREFIX.items():
                            arm = rec["clocks"][str(delay)]["policies"][mode]
                            mi = manifest["policies"].index(mode)
                            other = "unguarded" if mode == "guarded" else "guarded"
                            oi = manifest["policies"].index(other)
                            initial = components(
                                a["a_probabilities"][ci, oi], mask, y, theta
                            )[24:]
                            split = {
                                r["origin"]: r
                                for r in arm["reviews"]
                                if r["edit"] == "split"
                            }
                            switches = []
                            counts = Counter(
                                held=int(mask.sum()),
                                held_one=int((mask * y).sum()),
                                held_zero=int((mask * (1 - y)).sum()),
                                original_scored_hours=192 * 64,
                                ordinary_issues=192,
                            )
                            for match in arm["next_comparisons"]:
                                v = split[match["origin"]]
                                un, guard = actions(
                                    v["gain_ti"],
                                    v["gain_tp"],
                                    v["gain_pi"],
                                    v["reason"],
                                )
                                assert (un, guard) == tuple(
                                    v["dispositions"][m]
                                    for m in ("unguarded", "guarded")
                                )
                                counts[
                                    "terminal_closures"
                                    if v["terminal"]
                                    else "ordinary_closures"
                                ] += 1
                                if v["terminal"]:
                                    assert match["comparison_issue"] is None
                                    counts["terminal_changes"] += un != guard
                                    continue
                                if un == guard:
                                    continue
                                t = match["comparison_issue"]
                                assert (
                                    t
                                    == v["block_id"] + delay
                                    == v["release_before_issue"]
                                )
                                s = arm["service_comparisons"][
                                    match["service_comparisons_index"]
                                ]
                                assert (
                                    s["origin"] == v["origin"]
                                    and s["block_id"] == t
                                    and un == "T"
                                    and guard in ("P", "I")
                                )
                                role = guard if mode == "guarded" else un
                                assert np.array_equal(
                                    s[LABELS[role] + "_a_probabilities"],
                                    a["a_probabilities"][ci, mi, t],
                                )
                                digest = hashlib.sha256(
                                    b"forecast\0"
                                    + int(t).to_bytes(4, "little", signed=True)
                                    + np.asarray(
                                        s[LABELS[role] + "_probabilities"], dtype="<f8"
                                    ).tobytes()
                                    + np.asarray(
                                        s[LABELS[role] + "_a_probabilities"],
                                        dtype="<f8",
                                    ).tobytes()
                                ).digest()
                                assert digest == a["forecast_hash"][ci, mi, t].tobytes()
                                predictions = {}
                                for name in ("I", "P", "T"):
                                    tree = v[LABELS[name] + "_tree"]
                                    assert tree == s[LABELS[name] + "_tree"]
                                    start = direct(tree, x[t], m[t], grid)
                                    assert np.array_equal(
                                        start, s[LABELS[name] + "_a_probabilities"]
                                    )
                                    if name in (un, guard):
                                        p = np.stack(
                                            [
                                                start,
                                                *(
                                                    direct(tree, x[u], m[u], grid)
                                                    for u in range(t + 1, 216)
                                                ),
                                            ]
                                        )
                                        predictions[name] = components(
                                            p, mask[t:], y[t:], theta[t:]
                                        )
                                switches.append(
                                    dict(
                                        issue=t,
                                        origin=v["origin"],
                                        urole=un,
                                        grole=guard,
                                        u_tree=v[LABELS[un] + "_tree"],
                                        g_tree=v[LABELS[guard] + "_tree"],
                                        first_native_sha256=digest.hex(),
                                        frozen_u=predictions[un].tolist(),
                                        frozen_g=predictions[guard].tolist(),
                                    )
                                )
                            obj = dict(
                                law=law,
                                seed=seed,
                                delay=delay,
                                order=order,
                                counts=dict(counts),
                                held=mask[24:].sum(axis=1).tolist(),
                                starting_hybrid_issue_losses=initial.tolist(),
                                switches=switches,
                            )
                            out.write(
                                json.dumps(
                                    obj, separators=(",", ":"), allow_nan=False
                                ).encode()
                                + b"\n"
                            )
                            records.append(obj)
            print("Frozen", law, flush=True)
    temp.replace(RAW)
    summary = summarize(records, False)
    write_json(
        HERE / "frozen_persistence_controlled.json",
        dict(
            source_hashes=hashes,
            r22_manifest=sha(SOURCE / "controlled.json"),
            scorer_sha256=sha(Path(__file__)),
            issues_sha256=sha(RAW),
            summary=summary,
        ),
    )
    for k, s in summary.items():
        f = s["estimates"]["frozen"]
        print(
            k,
            s["counts"]["changed_switches"],
            round(f["near"]["held"]["mean"], 3),
            round(f["later"]["held"]["mean"], 3),
            round(f["later"]["expected"]["mean"], 3),
            flush=True,
        )


def main():
    p = argparse.ArgumentParser()
    p.parse_args()
    frozen()


if __name__ == "__main__":
    main()

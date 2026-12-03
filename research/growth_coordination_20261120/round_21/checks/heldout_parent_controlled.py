"""Compare original gated splits with the original historical refit on held-out A."""

from collections import Counter, defaultdict
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "prototype" / "results"
MODES = ("a_support", "legacy")
FIELDS = (
    "a_probabilities",
    "parent_a_probabilities",
    "shadow_a_probabilities",
    "split_service_parent_a_probabilities",
    "tree_ids",
    "shadow_tree_ids",
    "parent_tree_ids",
    "split_service_parent_tree_ids",
    "review_origins",
    "shadow_indices",
    "history_block_ids",
    "feature_masks",
    "released_labels",
    "label_states",
    "true_a",
    "assessment_mask",
)
ZERO = 1e-9


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def at_path(tree, path):
    for bit in path:
        assert tree[0] == 1 and bit in (0, 1)
        tree = tree[2 + bit]
    return tree


def without_leaf(tree, path):
    if not path:
        return None
    assert tree[0] == 1
    result = list(tree)
    result[2 + path[0]] = without_leaf(tree[2 + path[0]], path[1:])
    return result


def count_support(tree, path, predicate, features, visible):
    concern = np.ones(features.shape, dtype=bool)
    for bit in path:
        concern &= ((features >> tree[1]) & 1) == bit
        tree = tree[2 + bit]
    assert tree[0] == 0
    side = (features >> predicate) & 1
    known = visible[..., 0] >= 0
    discord = known & (visible[..., 1] >= 0) & (visible[..., 0] != visible[..., 1])
    return [
        [int(np.count_nonzero(concern & mask & (side == b))) for b in (0, 1)]
        for mask in (known, discord)
    ]


def improvement(left, right, outcomes, truth):
    assert len(left) == len(right) == len(outcomes) == len(truth)
    assert (
        np.isfinite(left)
        & np.isfinite(right)
        & (left > 0)
        & (left < 1)
        & (right > 0)
        & (right < 1)
    ).all()
    g1 = np.log(right) - np.log(left)
    g0 = np.log1p(-right) - np.log1p(-left)
    low = float(g0[outcomes == 0].sum())
    high = float(g1[outcomes == 1].sum())
    return dict(
        negative_class=low,
        positive_class=high,
        observed=low + high,
        expected=float((truth * g1 + (1 - truth) * g0).sum()),
    )


def price(inc, parent, child, outcomes, truth):
    result = {"branch": improvement(parent, child, outcomes, truth)}
    if inc is not None:
        result["recalibration"] = improvement(inc, parent, outcomes, truth)
        result["total"] = improvement(inc, child, outcomes, truth)
        for key in result["branch"]:
            assert (
                abs(
                    result["total"][key]
                    - result["recalibration"][key]
                    - result["branch"][key]
                )
                < 1e-10
            )
    return result


def prices(a, indices, mi, gi, ci, serve):
    audit = a["assessment_mask"][indices].astype(bool)
    y = (a["label_states"][indices] & 1)[audit]
    truth = a["true_a"][indices][audit]
    assert (a["released_labels"][indices][..., 0][audit] < 0).all()
    main = a["a_probabilities"][ci, mi, indices][audit]
    if serve:
        inc = None
        parent = a["split_service_parent_a_probabilities"][ci, gi, indices][audit]
        child = main
    else:
        inc = main
        parent = a["parent_a_probabilities"][ci, gi, indices][audit]
        child = a["shadow_a_probabilities"][ci, gi, indices][audit]
    return dict(
        blocks=len(indices),
        hours=int(audit.size),
        low=int(np.count_nonzero(y == 0)),
        high=int(np.count_nonzero(y == 1)),
        gains=price(inc, parent, child, y, truth),
    )


def extract(stem, rec, manifest, a, ci, mode):
    delay = manifest["delays"][ci]
    mi = manifest["policies"].index(mode)
    gi = manifest["search_policies"].index(mode)
    arm = rec["clocks"][str(delay)]["policies"][mode]
    catalog = rec["tree_catalog"]
    d = a["released_labels"]
    disc = ((d >= 0).all(axis=-1) & (d[..., 0] != d[..., 1])).sum(axis=1)
    history = a["history_block_ids"][ci]
    no_support = {i for i in range(24, 216) if not disc[history[i]].sum()}
    first_empty = min(no_support, default=216)
    ranks = {
        v["block_id"]: v
        for v in arm["rankings"]
        if v["edit"] == "split" and v["strict"]
    }
    progress = defaultdict(list)
    for p in arm["progress"]:
        progress[p["origin"]].append(p)
    children = {
        s["block_id"]: s
        for s in arm["service_comparisons"]
        if s["source"] == "confirmed"
    }
    reviews = []
    for v in arm["reviews"]:
        if v["edit"] != "split":
            continue
        o = v["origin"]
        r = ranks[o]
        h = r["history_block_ids"]
        path = v["path"]
        pred = v["predicate"]
        assert h == history[o].tolist() and len(h) == 4 and max(h) <= o - delay
        inc, parent, child = (
            v[k] for k in ("incumbent_tree", "parent_tree", "nominee_tree")
        )
        assert (
            r["incumbent_tree"] == inc
            and r["parent_tree"] == parent
            and r["winner_tree"] == child
        )
        assert r["path"] == path and r["predicate"] == pred
        assert (
            without_leaf(inc, path)
            == without_leaf(parent, path)
            == without_leaf(child, path)
        )
        assert at_path(inc, path)[0] == at_path(parent, path)[0] == 0 and at_path(
            child, path
        )[:2] == [1, pred]
        assert (
            r["parent_history_loss"] <= r["incumbent_loss"] + 1e-8
            and r["winner_loss"] <= r["parent_history_loss"] + 1e-8
        )
        a_counts, legacy_counts = count_support(
            inc, path, pred, a["feature_masks"][h], d[h]
        )
        legacy = min(legacy_counts) > 0
        assert min(a_counts) > 0 and (legacy or mode != "legacy")
        phase = (
            "history_empty"
            if o in no_support
            else "restored"
            if o > first_empty
            else "before_first_empty"
        )
        actual = progress[o]
        used = [p for p in actual if p["used"]]
        ids = [p["block_id"] for p in used]
        dropped = [p["block_id"] for p in actual if not p["used"]]
        assert ids == list(range(o, o + v["panels_used"])) and 1 <= len(ids) <= 4
        assert (
            dropped == v["discarded_issue_ids"]
            and ids + dropped == v["issued_issue_ids"]
        )
        for k, t in enumerate(ids, 1):
            assert (
                a["review_origins"][ci, gi, t] == o
                and a["shadow_indices"][ci, gi, t] == k
            )
            assert (
                catalog[a["tree_ids"][ci, mi, t]] == inc
                and catalog[a["parent_tree_ids"][ci, gi, t]] == parent
                and catalog[a["shadow_tree_ids"][ci, gi, t]] == child
            )
        known = d[ids, :, 0] >= 0
        visible_a = d[ids, :, 0][known]
        assert not np.any(known & a["assessment_mask"][ids])
        child_p = a["shadow_a_probabilities"][ci, gi, ids][known]
        check_error = 0.0
        for forecasts, archived in (
            (a["a_probabilities"][ci, mi, ids][known], v["cumulative_gain"]),
            (
                a["parent_a_probabilities"][ci, gi, ids][known],
                v["split_gain_over_parent"],
            ),
        ):
            check_gain = np.where(
                visible_a,
                np.log(child_p) - np.log(forecasts),
                np.log1p(-child_p) - np.log1p(-forecasts),
            ).sum()
            check_error = max(check_error, abs(float(check_gain) - archived))
        assert check_error < 1e-8
        assert v["terminal"] == (ids[-1] + delay >= 216)
        served = v["effective_issue_id"]
        assert v["installed"] == (v["reason"] == "upper" and not v["terminal"])
        service = None
        if served is not None:
            assert v["installed"] and served == ids[-1] + delay
            assert children[served]["origin"] == o
            assert (
                catalog[a["tree_ids"][ci, mi, served]] == child
                and catalog[a["split_service_parent_tree_ids"][ci, gi, served]]
                == parent
            )
            service = prices(a, [served], mi, gi, ci, True)
        reviews.append(
            dict(
                stem=stem,
                seed=rec["seed"],
                delay=delay,
                mode=mode,
                origin=o,
                predicate=pred,
                path=path,
                history=h,
                history_known_by_child=a_counts,
                history_discordant_by_child=legacy_counts,
                legacy_eligible=legacy,
                history_phase=phase,
                first_empty_history_issue=first_empty if first_empty < 216 else None,
                used=ids,
                discarded=dropped,
                reason=v["reason"],
                terminal=v["terminal"],
                effective=served,
                history_branch_gain=r["parent_history_loss"] - r["winner_loss"],
                history_recalibration_gain=r["incumbent_loss"]
                - r["parent_history_loss"],
                visible_gate_gain=v["cumulative_gain"],
                visible_gate_branch_gain=v["split_gain_over_parent"],
                visible_gate_readings=len(visible_a),
                visible_gate_reconstruction_error=check_error,
                confirmation=prices(a, ids, mi, gi, ci, False),
                first_service=service,
            )
        )
    assert set(ranks) == {v["origin"] for v in reviews}
    assert set(children) == {
        v["effective"] for v in reviews if v["effective"] is not None
    }
    return reviews


def summarize(reviews):
    counts = Counter(reviews=len(reviews))
    stages = {}
    for v in reviews:
        counts[v["reason"]] += 1
        counts["retired_panels"] += len(v["discarded"])
        counts["effective"] += v["effective"] is not None
        counts["terminal_qualifications"] += v["reason"] == "upper" and v["terminal"]
        counts["legacy_ineligible"] += not v["legacy_eligible"]
        counts[v["history_phase"]] += 1
    for when in ("confirmation", "first_service"):
        stats = Counter()
        scalar = defaultdict(list)
        for review in reviews:
            r = review[when]
            if r is None:
                continue
            for k in ("blocks", "hours", "low", "high"):
                stats[k] += r[k]
            if r["low"] + r["high"] == 0:
                stats["no_withheld_A"] += 1
                continue
            for target, v in r["gains"].items():
                for metric, value in v.items():
                    scalar[target + "_" + metric].append(value)
                for metric in ("observed", "expected"):
                    g = v[metric]
                    stats[
                        target
                        + "_"
                        + metric
                        + (
                            "_positive"
                            if g > ZERO
                            else "_negative"
                            if g < -ZERO
                            else "_tied"
                        )
                    ] += 1
        stages[when] = dict(
            counts=dict(stats), gains={k: math.fsum(v) for k, v in scalar.items()}
        )
    return dict(counts=dict(counts), **stages)


def seed_estimate(reviews, stage):
    """Average seed totals over all 24 original seeds, including zero opportunities."""
    values = np.zeros(24)
    for row in reviews:
        x = row[stage]
        if x is not None:
            values[row["seed"] - 92100] += x["gains"]["branch"]["observed"]
    mean = float(values.mean())
    half = float(1.96 * values.std(ddof=1) / math.sqrt(len(values)))
    return {
        "mean": mean,
        "interval": [mean - half, mean + half],
        "seed_totals": values.tolist(),
    }


def fixture():
    tree = [1, 0, [0, 5], [0, 3]]
    x = np.array([0, 2, 1, 3], np.uint16)
    visible = np.array([[0, 1], [1, 0], [1, -1], [0, 1]])
    assert count_support(tree, [1], 1, x, visible) == [[1, 1], [0, 1]]
    assert count_support(tree, [0], 1, x, visible) == [[1, 1], [1, 1]]
    y = np.array([0, 1])
    theta = np.array([0.8, 0.1])
    v = price(
        np.array([0.5, 0.5]), np.array([0.4, 0.4]), np.array([0.2, 0.7]), y, theta
    )
    assert (
        abs(v["branch"]["observed"] - math.log(0.8 * 0.7 / (0.6 * 0.4))) < 1e-14
        and v["branch"]["expected"] < 0
    )
    empty = price(None, np.array([]), np.array([]), np.array([]), np.array([]))
    assert empty["branch"]["observed"] == 0
    return "PASS"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", action="store_true")
    args = parser.parse_args()
    checked = fixture()
    if args.fixture:
        print("fixture", checked)
        return
    manifest_file = SOURCE / "controlled.json"
    manifest = json.loads(manifest_file.read_bytes())
    runtime = json.loads((SOURCE / "runtime.json").read_bytes())
    assert runtime["controlled_sha256"] == sha(manifest_file)
    assert manifest["seeds"] == list(range(92100, 92124)) and manifest["delays"] == [
        2,
        1,
    ]
    sums = {}
    groups = {}
    hashes = {}
    all_count = Counter()
    details = HERE / "heldout_parent_controlled.reviews.jsonl.gz"
    temporary = details.with_suffix(".gz.partial")
    stems = [
        "subgroup_permanent",
        *(s for s in sorted(manifest["conditions"]) if s != "subgroup_permanent"),
    ]
    assert len(stems) == 15
    with (
        temporary.open("wb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as output,
    ):
        for stem in stems:
            case = manifest["conditions"][stem]
            archive = SOURCE / case["archive"]
            events = SOURCE / case["events"]
            checks = {p.name: sha(p) for p in (archive, events)}
            assert (
                checks[archive.name] == manifest["ledgers"][archive.name]
                and checks[events.name] == manifest["event_ledgers"][events.name]
            )
            hashes.update(checks)
            streams = defaultdict(list)
            with (
                np.load(archive, allow_pickle=False) as z,
                gzip.open(events, "rt") as f,
            ):
                for seed, hdr, line in zip(
                    manifest["seeds"], case["seeds"], f, strict=True
                ):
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
                    for ci, delay in enumerate(manifest["delays"]):
                        for m in MODES:
                            reviews = extract(stem, rec, manifest, a, ci, m)
                            streams[delay, m].extend(reviews)
                            for v in reviews:
                                output.write(
                                    json.dumps(
                                        v, separators=(",", ":"), allow_nan=False
                                    ).encode()
                                    + b"\n"
                                )
            for (delay, m), vv in streams.items():
                k = f"{stem}_{delay}_{m}"
                sums[k] = summarize(vv)
                sums[k]["branch_per_seed"] = {
                    stage: seed_estimate(vv, stage)
                    for stage in ("confirmation", "first_service")
                }
                if stem == "subgroup_permanent" and delay == 2:
                    print(k, sums[k], flush=True)
                all_count.update(sums[k]["counts"])
                categories = defaultdict(list)
                for v in vv:
                    for group in (
                        "legacy_eligible=" + str(v["legacy_eligible"]),
                        v["history_phase"],
                        "effective=" + str(v["effective"] is not None),
                        v["reason"],
                    ):
                        categories[group].append(v)
                groups[k] = {g: summarize(rows) for g, rows in categories.items()}
            print(stem, sum(len(v) for v in streams.values()), flush=True)
    temporary.replace(details)
    obj = dict(
        scope="Held-out A outcomes on original split-versus-parent issues, a_support and legacy",
        fixture=checked,
        fields=FIELDS,
        source_hashes=hashes,
        manifest_sha256=sha(manifest_file),
        code_sha256=sha(Path(__file__)),
        detail_sha256=sha(details),
        all_counts=dict(all_count),
        by_condition=sums,
        strata=groups,
        sign_tolerance=ZERO,
    )
    (HERE / "heldout_parent_controlled.json").write_text(
        json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()

"""Evaluate the original R22 split triad during its next three issuable panels."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "prototype" / "results"
MODES = ("unguarded", "guarded")
ROLES = ("I", "P", "T")
LABELS = ("incumbent", "parent", "nominee")
FIELDS = (
    "base_a",
    "true_a",
    "feature_masks",
    "label_states",
    "assessment_mask",
    "released_labels",
    "release_before_issue",
    "history_block_ids",
    "fit_history_hash",
    "a_probabilities",
    "forecast_hash",
    "tree_ids",
)
ZERO = 1e-9


def sha(path):
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def bytes64(x):
    return np.asarray(x, dtype="<f8", order="C").tobytes()


def suffix(decisive, delay, blocks=216):
    start = decisive + delay
    return list(range(start, min(start + 3, blocks)))


def actions(gti, gtp, gpi, reason):
    if reason == "terminal_censored":
        return ("censored", "censored")
    split = gti >= math.log(20)
    fallback = "P" if gpi >= math.log(20) else "I"
    return (
        "T" if split else fallback,
        "T" if split and gtp >= math.log(10) else fallback,
    )


def indices(tree, x):
    if tree[0] == 0:
        return np.full(x.shape, tree[1], dtype=np.uint8)
    assert tree[0] == 1
    left = indices(tree[2], x)
    right = indices(tree[3], x)
    return np.where((x >> tree[1]) & 1, right, left)


def direct(tree, x, m, grid):
    k = indices(tree, x)
    b = grid[k]
    p = m.copy()
    active = b != 0
    v = m[active]
    num = v * np.exp(b[active])
    p[active] = num / ((1.0 - v) + num)
    return p


def legacy_history(tree, path, predicate, x, y):
    inside = np.ones(x.shape, bool)
    for b in path:
        inside &= ((x >> tree[1]) & 1) == b
        tree = tree[2 + b]
    assert tree[0] == 0
    disc = (y >= 0).all(axis=-1) & (y[..., 0] != y[..., 1])
    side = (x >> predicate) & 1
    return [int((inside & disc & (side == b)).sum()) for b in (0, 1)], bool(disc.any())


def loss(probs, y, theta):
    log0 = -np.log1p(-probs)
    log1 = -np.log(probs)
    return np.stack(
        (
            log0[:, y == 0].sum(axis=-1),
            log1[:, y == 1].sum(axis=-1),
            (theta * log1 + (1 - theta) * log0).sum(axis=-1),
        ),
        axis=1,
    )


def digest_vectors(p):
    return hashlib.sha256(bytes64(p)).hexdigest()


def registered_mask(seed):
    mask = np.zeros((216, 64), bool)
    for t in range(24, 216):
        mask[t] = [
            hashlib.sha256(f"R22-A|{seed}|{t}|{h}".encode()).digest()[0] < 64
            for h in range(64)
        ]
    return mask


def record_reviews(rec, manifest, a, ci, mode, grid):
    delay = manifest["delays"][ci]
    mi = manifest["policies"].index(mode)
    events = rec["clocks"][str(delay)]["policies"][mode]
    matches = {s["origin"]: s for s in events["next_comparisons"]}
    ranks = {r["block_id"]: r for r in events["rankings"]}
    produced = []
    for v in events["reviews"]:
        if v["edit"] != "split":
            continue
        origin = v["origin"]
        decisive = v["block_id"]
        actual = matches[origin]
        assert actual["origin"] == origin and actual["decisive_origin"] == decisive
        ids = suffix(decisive, delay)
        assert (not ids) == v["terminal"]
        assert v["reason"] != "terminal_censored" or not ids
        first = ids[0] if ids else None
        assert v["release_before_issue"] == actual["comparison_issue"] == first
        assert a["release_before_issue"][ci, decisive] == (
            first if first is not None else -1
        )
        un, guard = actions(v["gain_ti"], v["gain_tp"], v["gain_pi"], v["reason"])
        assert [un, guard] == [v["dispositions"][m] for m in MODES]
        actual_role = un if mode == "unguarded" else guard
        assert v["decision_role"] == actual["decision_role"] == actual_role
        tree_ids = [actual[n] for n in ("tree_id", "parent_tree_id", "nominee_tree_id")]
        trees = [rec["tree_catalog"][t] for t in tree_ids]
        assert trees == [v[n + "_tree"] for n in LABELS]
        h = a["history_block_ids"][ci, origin]
        assert len(h) == 4 and h[-1] == origin - delay
        fit_digest = a["fit_history_hash"][ci, origin].tobytes().hex()
        assert ranks[origin]["history_sha256"] == fit_digest
        by_child, any_disc = legacy_history(
            trees[0],
            v["path"],
            v["predicate"],
            a["feature_masks"][h],
            a["released_labels"][h],
        )
        panels = []
        if ids:
            sp = events["service_comparisons"][actual["service_comparisons_index"]]
            assert sp["origin"] == origin and sp["block_id"] == first
            role = ROLES.index(actual_role)
            assert (
                sp["source"]
                == {"I": "retained", "P": "fallback", "T": "confirmed"}[actual_role]
            )
            assert v["installed_role"] == (actual_role if actual_role != "I" else None)
            sparse = [np.asarray(sp[n + "_a_probabilities"]) for n in LABELS]
            assert np.array_equal(sparse[role], a["a_probabilities"][ci, mi, first])
            recorded_hash = hashlib.sha256(
                b"forecast\0"
                + int(first).to_bytes(4, "little", signed=True)
                + bytes64(sp[LABELS[role] + "_probabilities"])
                + bytes64(sparse[role])
            ).digest()
            assert recorded_hash == a["forecast_hash"][ci, mi, first].tobytes()
            p = np.stack(
                [
                    [
                        direct(tr, a["feature_masks"][t], a["base_a"][t], grid)
                        for t in ids
                    ]
                    for tr in trees
                ]
            )
            assert all(np.array_equal(p[j, 0], sparse[j]) for j in range(3))
            assert a["tree_ids"][ci, mi, first] == tree_ids[role]
            for k, t in enumerate(ids):
                audit = a["assessment_mask"][t].astype(bool)
                y = a["label_states"][t][audit] & 1
                theta = a["true_a"][t][audit]
                assert np.all(a["released_labels"][t, audit, 0] < 0)
                raw = p[:, k, :]
                panels.append(
                    dict(
                        issue=t,
                        low=int((y == 0).sum()),
                        high=int((y == 1).sum()),
                        loss=loss(raw[:, audit], y, theta).tolist(),
                        forecast_triad_sha256=digest_vectors(raw),
                        deployed_tree_changed=bool(
                            a["tree_ids"][ci, mi, t] != tree_ids[role]
                        ),
                    )
                )
        else:
            assert (
                actual["service_comparisons_index"] is None
                and v["installed_role"] is None
            )
            recorded_hash = None
        produced.append(
            dict(
                seed=rec["seed"],
                law=rec["law"],
                delay=delay,
                history=mode,
                origin=origin,
                decisive_origin=decisive,
                release_before_issue=first,
                closure=v["reason"],
                terminal=v["terminal"],
                actual_role=actual_role,
                unguarded=un,
                guarded=guard,
                tree_ids=tree_ids,
                legacy_child_discordance=by_child,
                legacy_history_nonempty=any_disc,
                fit_history=h.tolist(),
                fit_history_sha256=fit_digest,
                panels=panels,
                first_actual_forecast_sha256=recorded_hash.hex()
                if recorded_hash
                else None,
            )
        )
    assert len(produced) == len(matches)
    return produced


def add_criterion(v, group, slot, p):
    bucket = group[slot]
    bucket["panels"] += 1
    bucket["intended"] += 64
    bucket["low"] += p["low"]
    bucket["high"] += p["high"]
    bucket["later_deployed_tree_changed"] += p["deployed_tree_changed"]
    losses = np.asarray(p["loss"])
    for k, (ref, alt) in {
        "TP": (1, 2),
        "PI": (0, 1),
        "TI": (0, 2),
        "guard_gain": (ROLES.index(v["unguarded"]), ROLES.index(v["guarded"])),
    }.items():
        d = losses[ref] - losses[alt]
        for label, value in zip(("low", "high", "expected"), d, strict=True):
            bucket[k + "_" + label] += float(value)
        bucket[k + "_observed"] += float(d[0] + d[1])
    for label in MODES:
        r = ROLES.index(v[label])
        bucket[label + "_loss"] += float(losses[r, :2].sum())
        bucket[label + "_expected_loss"] += float(losses[r, 2])


def summary(rows):
    base = Counter()
    groups = defaultdict(Counter)
    seeds = defaultdict(Counter)
    unique = {}
    review_signs = Counter()
    for v in rows:
        ps = v["panels"]
        pair = v["unguarded"] + "_" + v["guarded"]
        base["reviews"] += 1
        base["exposure_" + str(len(ps))] += 1
        base["decision_" + pair] += 1
        base["closure_" + v["closure"]] += 1
        if not ps:
            base["terminal_" + pair] += 1
            continue
        base["supported_" + pair] += 1
        delta = 0.0
        roles = [ROLES.index(v[name]) for name in MODES]
        for i, p in enumerate(ps, 1):
            for which in (
                "total",
                "step_" + str(i),
                "target_pre120" if p["issue"] < 120 else "target_from120",
            ):
                add_criterion(v, groups, which, p)
            u = (v["seed"], p["issue"])
            hold = p["low"] + p["high"]
            assert unique.setdefault(u, hold) == hold
            dy = sum(p["loss"][roles[0]][:2]) - sum(p["loss"][roles[1]][:2])
            delta += dy
        if roles[0] != roles[1]:
            sign = (
                "positive" if delta > ZERO else "negative" if delta < -ZERO else "tied"
            )
            review_signs[sign] += 1
        seeds[v["seed"]]["sum"] += delta
    n = groups["total"]
    physical = dict(
        distinct_issues=len(unique),
        distinct_hours=len(unique) * 64,
        distinct_withheld=sum(unique.values()),
        duplicate_hour_visits=int(n["intended"]) - len(unique) * 64,
        duplicate_withheld_visits=int(n["low"] + n["high"]) - sum(unique.values()),
    )
    vals = np.array([seeds[k]["sum"] for k in range(92200, 92224)])
    avg = float(vals.mean())
    err = float(1.96 * vals.std(ddof=1) / np.sqrt(len(vals)))
    return dict(
        counts=dict(base),
        support=physical,
        by_target=groups,
        changed_review_signs=dict(review_signs),
        per_seed=dict(mean=avg, interval=[avg - err, avg + err], totals=vals.tolist()),
    )


def fixture():
    assert suffix(3, 2, 9) == [5, 6, 7] and suffix(6, 2, 9) == [8]
    assert suffix(7, 2, 9) == suffix(8, 2, 9) == [] and suffix(6, 1, 9) == [7, 8]
    assert actions(math.log(20), 0, math.log(20), "upper") == ("T", "P")
    assert actions(math.log(20), 1, 1, "upper") == ("T", "I") and actions(
        0, 0, 0, "terminal_censored"
    ) == ("censored", "censored")
    feats = np.array([0, 1, 3])
    m = np.array([0.4, 0.6, 0.4])
    g = np.array([-1.0, 0.0, 1.0])
    p = direct([1, 0, [0, 0], [1, 1, [0, 1], [0, 2]]], feats, m, g)
    assert np.allclose(
        p,
        [
            0.4 * math.exp(-1) / (0.6 + 0.4 * math.exp(-1)),
            0.6,
            0.4 * math.exp(1) / (0.6 + 0.4 * math.exp(1)),
        ],
    )
    sub = loss(np.array([p, m, m]), np.array([1, 0, 0]), np.array([0.7, 0.4, 0.5]))
    assert np.array_equal(sub[1], sub[2])
    fixture_ledger()
    return "PASS"


def fixture_ledger():
    grid = np.array([0.0, math.log(2)])
    tree = [[0, 0], [0, 1], [1, 0, [0, 0], [0, 1]]]
    features = np.tile(np.arange(64) % 2, (216, 1))
    mask = features == 0
    a = dict(
        base_a=np.full((216, 64), 0.5),
        feature_masks=features,
        true_a=np.full((216, 64), 0.5),
        label_states=np.zeros((216, 64), dtype="u1"),
        assessment_mask=mask,
        released_labels=np.stack(
            (np.where(mask, -1, 0), np.full_like(features, -1)), axis=-1
        ),
        release_before_issue=np.array([[t + 2 if t < 214 else -1 for t in range(216)]]),
        history_block_ids=np.array([[np.arange(t - 5, t - 1) for t in range(216)]]),
        a_probabilities=np.zeros((1, 1, 216, 64)),
        forecast_hash=np.zeros((1, 1, 216, 32), "u1"),
        fit_history_hash=np.zeros((1, 216, 32), "u1"),
        tree_ids=np.zeros((1, 1, 216), int),
    )
    arm = dict(reviews=[], service_comparisons=[], next_comparisons=[], rankings=[])
    for o, t, reason, un, guard in (
        (208, 210, "upper", "T", "P"),
        (212, 212, "upper", "T", "I"),
        (214, 215, "terminal_censored", "censored", "censored"),
    ):
        ids = suffix(t, 2)
        arm["rankings"].append(dict(block_id=o, history_sha256=bytes(32).hex()))
        first = ids[0] if ids else None
        installed = "P" if guard == "P" else None
        row = dict(
            origin=o,
            block_id=t,
            edit="split",
            path=[],
            predicate=0,
            reason=reason,
            terminal=not ids,
            release_before_issue=first,
            gain_ti=5 if ids else 0,
            gain_pi=4 if guard == "P" else 2 if ids else 0,
            gain_tp=1 if guard == "P" else 2 if ids else 0,
            dispositions={"guarded": guard, "unguarded": un},
            installed_role=installed,
            decision_role=guard,
        )
        row.update({n + "_tree": tr for n, tr in zip(LABELS, tree, strict=True)})
        arm["reviews"].append(row)
        sidx = None
        if ids:
            sidx = len(arm["service_comparisons"])
            s = dict(
                block_id=first, origin=o, source="fallback" if installed else "retained"
            )
            for name, p in zip(
                LABELS,
                (
                    np.full(64, 0.5),
                    np.full(64, 2 / 3),
                    np.where(np.arange(64) % 2, 2 / 3, 0.5),
                ),
                strict=True,
            ):
                s[name + "_a_probabilities"] = p
                s[name + "_probabilities"] = np.stack(
                    ((1 - p) / 2, p / 2, (1 - p) / 2, p / 2), axis=1
                )
            name = LABELS[ROLES.index(guard)]
            a["a_probabilities"][0, 0, first] = s[name + "_a_probabilities"]
            a["tree_ids"][0, 0, first] = ROLES.index(guard)
            digest = hashlib.sha256(
                b"forecast\0"
                + first.to_bytes(4, "little")
                + bytes64(s[name + "_probabilities"])
                + bytes64(s[name + "_a_probabilities"])
            ).digest()
            a["forecast_hash"][0, 0, first] = np.frombuffer(digest, dtype="u1")
            arm["service_comparisons"].append(s)
        arm["next_comparisons"].append(
            dict(
                origin=o,
                decisive_origin=t,
                comparison_issue=first,
                installed_role=installed,
                decision_role=guard,
                service_comparisons_index=sidx,
                tree_id=0,
                parent_tree_id=1,
                nominee_tree_id=2,
            )
        )
    rec = dict(
        seed=92200,
        law="fixture",
        tree_catalog=tree,
        clocks={"2": {"policies": {"guarded": arm}}},
    )
    mf = dict(delays=[2], policies=["guarded"])
    rows = record_reviews(rec, mf, a, 0, "guarded", grid)
    stats = summary(rows)
    assert [len(v["panels"]) for v in rows] == [3, 2, 0]
    assert stats["support"] == dict(
        distinct_issues=4,
        distinct_hours=256,
        distinct_withheld=128,
        duplicate_hour_visits=64,
        duplicate_withheld_visits=32,
    )
    a["forecast_hash"][0, 0, 212, 0] ^= 1
    try:
        record_reviews(rec, mf, a, 0, "guarded", grid)
    except AssertionError:
        pass
    else:
        raise AssertionError("altered original forecast commitment passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", action="store_true")
    opts = ap.parse_args()
    check = fixture()
    if opts.fixture:
        print(check)
        return
    mf = SOURCE / "controlled.json"
    manifest = json.loads(mf.read_bytes())
    assert json.loads((SOURCE / "runtime.json").read_bytes())[
        "controlled_sha256"
    ] == sha(mf)
    assert manifest["seeds"] == list(range(92200, 92224)) and manifest["delays"] == [
        2,
        1,
    ]
    grid = np.array(manifest["leaf_offsets"])
    sums = {}
    hashes = {}
    work = {}
    by_law = {}
    union_features = {}
    total_visits = 0
    details = HERE / "continuation_controlled.reviews.jsonl.gz"
    tmp = details.with_suffix(".gz.partial")
    stems = [
        "common_subgroup_permanent",
        *(
            s
            for s in sorted(manifest["conditions"])
            if s != "common_subgroup_permanent"
        ),
    ]
    assert len(stems) == 5
    masks = {seed: registered_mask(seed) for seed in manifest["seeds"]}
    with (
        tmp.open("wb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as out,
    ):
        for stem in stems:
            case = manifest["conditions"][stem]
            bank = SOURCE / case["archive"]
            events = SOURCE / case["events"]
            for p, source in ((bank, "ledgers"), (events, "event_ledgers")):
                hashes[p.name] = sha(p)
                assert hashes[p.name] == manifest[source][p.name]
            streams = defaultdict(list)
            law = case["law"]
            perlaw = {}
            with (
                np.load(bank, allow_pickle=False) as npz,
                gzip.open(events, "rt") as fp,
            ):
                for seed, h, line in zip(
                    manifest["seeds"], case["seeds"], fp, strict=True
                ):
                    rec = json.loads(line)
                    assert (
                        rec["seed"] == seed and rec["array_sha256"] == h["array_sha256"]
                    )
                    a = {k: npz[f"seed_{seed}_{k}"] for k in FIELDS}
                    for k, v in a.items():
                        assert (
                            hashlib.sha256(
                                np.ascontiguousarray(v).view("u1")
                            ).hexdigest()
                            == h["array_sha256"][k]
                        )
                    assert np.array_equal(masks[seed], a["assessment_mask"])
                    for ci, delay in enumerate(manifest["delays"]):
                        for m in MODES:
                            key = f"{law}_{delay}_{m}"
                            rows = record_reviews(rec, manifest, a, ci, m, grid)
                            streams[key].extend(rows)
                            w = rec["clocks"][str(delay)]["policies"][m]["work"]
                            wout = work.setdefault(key, Counter())
                            for phase in ("cut_work", "scored"):
                                for counter in (
                                    "warm_fit_builds",
                                    "rankings",
                                    "ranked_candidates",
                                    "comparison_loss_rows",
                                    "parent_comparison_loss_rows",
                                    "discarded_shadow_panels",
                                ):
                                    wout[phase + "_" + counter] += w[phase][counter]
                            for v in rows:
                                for p in v["panels"]:
                                    k = (seed, p["issue"])
                                    n = p["low"] + p["high"]
                                    perlaw[k] = n
                                    union_features[k] = n
                                    total_visits += 1
                                out.write(
                                    json.dumps(
                                        v, separators=(",", ":"), allow_nan=False
                                    ).encode()
                                    + b"\n"
                                )
            for key, vv in streams.items():
                subsets = defaultdict(list)
                for v in vv:
                    for tag in (
                        "all",
                        v["unguarded"] + "_" + v["guarded"],
                        "legacy_yes"
                        if min(v["legacy_child_discordance"])
                        else "legacy_no",
                        "legacy_history_nonempty"
                        if v["legacy_history_nonempty"]
                        else "legacy_history_empty",
                        "exposure_" + str(len(v["panels"])),
                        "origin_pre120" if v["origin"] < 120 else "origin_from120",
                    ):
                        subsets[tag].append(v)
                sums[key] = {tag: summary(rows) for tag, rows in subsets.items()}
                if key in ("common_subgroup_2_guarded", "common_subgroup_2_unguarded"):
                    g = sums[key]["all"]
                    print(
                        key,
                        g["counts"],
                        g["by_target"]["total"]["guard_gain_observed"],
                        g["by_target"]["total"]["guard_gain_expected"],
                        flush=True,
                    )
            by_law[law] = dict(
                unique_hours=len(perlaw) * 64, unique_withheld=sum(perlaw.values())
            )
            print(stem, "verified", flush=True)
    tmp.replace(details)
    output = dict(
        fixture=check,
        code_sha256=sha(Path(__file__)),
        manifest_sha256=sha(mf),
        source_hashes=hashes,
        details_sha256=sha(details),
        field_notes="Original I/P/T losses are [quiet,busy,expected] nats on known withheld A. Guard gain is unguarded loss minus guarded loss.",
        total_panels=total_visits,
        unique_physical_by_law=by_law,
        unique_seed_issue_hour_positions_across_laws=len(union_features) * 64,
        summaries=sums,
        native_costs=work,
    )
    (HERE / "continuation_controlled.json").write_text(
        json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()

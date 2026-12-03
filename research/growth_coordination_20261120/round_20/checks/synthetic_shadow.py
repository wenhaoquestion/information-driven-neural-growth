"""Price original hetero_random gated shadows on their actually consumed panels."""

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
STEM = "hetero_random"
NAMES = ("full", "observed", "complete_only")
STRATA = ("both", "north_0", "north_1", "south_0", "south_1")
PAIRS = ((0, 1), (0, 2), (1, 2))
BOUNDARY = math.log(10)
ZERO = 1e-12
FIELDS = (
    "probabilities",
    "shadow_probabilities",
    "review_origins",
    "shadow_indices",
    "true_probabilities",
    "label_states",
    "released_labels",
    "native_valid",
)


def digest(path):
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def row_scores(inc, nom, theta, state, released):
    """Last-axis results are latent, visible, complete-only, E[latent-visible | visible]."""
    assert inc.shape == nom.shape == theta.shape == (*state.shape, 4)
    assert np.all(inc > 0) and np.all(nom > 0) and np.all(theta > 0)
    assert np.max(np.abs(theta.sum(axis=-1) - 1)) < 1e-12
    latent = np.stack((state & 1, state >> 1), axis=-1)
    present = released >= 0
    assert np.array_equal(released[present], latent[present]) and np.all(
        present.any(axis=-1)
    )
    single = ~present.all(axis=-1)
    log_ratio = np.log(nom) - np.log(inc)
    full = np.take_along_axis(log_ratio, state[..., None], axis=-1)[..., 0]
    observed = full.copy()
    expected_missing = np.zeros_like(full)
    strata = np.zeros_like(state)
    for bit in (0, 1):
        for value in (0, 1):
            where = single & (released[..., bit] == value)
            legal = ((np.arange(4) >> bit) & 1) == value
            pi, pt, truth = (x[where][:, legal] for x in (inc, nom, theta))
            si, st = pi.sum(axis=1), pt.sum(axis=1)
            marginal_gain = np.log(st) - np.log(si)
            observed[where] = marginal_gain
            posterior = truth / truth.sum(axis=1, keepdims=True)
            conditional_gain = np.log(pt / st[:, None]) - np.log(pi / si[:, None])
            expected_missing[where] = (posterior * conditional_gain).sum(axis=1)
            assert np.allclose(
                conditional_gain,
                log_ratio[where][:, legal] - marginal_gain[:, None],
                atol=2e-14,
                rtol=0,
            )
            strata[where] = 1 + 2 * bit + value
    return np.stack(
        (full, observed, np.where(single, 0.0, full), expected_missing), axis=-1
    ), strata


def sign(v):
    return int(v > ZERO) - int(v < -ZERO)


def band(v):
    return "upper" if v >= BOUNDARY else "lower" if v <= -BOUNDARY else "inside"


def outcome(gains, last_block, delay, discarded, total_blocks):
    for k, gain in enumerate(gains, 1):
        reason = band(gain)
        if reason != "inside":
            before = last_block - len(gains) + k + delay
            return (k, reason, before if before < total_blocks else None)
    if len(gains) == 4:
        return (4, "horizon", None)
    if last_block + delay >= total_blocks and not discarded:
        return (len(gains), "terminal_censored", None)
    return (len(gains), "truncated_at_original_stop", None)


def summarize_strata(scores, strata):
    summary = {}
    for j, label in enumerate(STRATA):
        block = scores[strata == j]
        f, o, c, e = block.T
        residual = f - o
        summary[label] = dict(
            visits=len(f),
            full_gain=float(f.sum()),
            visible_gain=float(o.sum()),
            residual=float(residual.sum()),
            expected_residual=float(e.sum()),
            positive=int((residual > ZERO).sum()),
            negative=int((residual < -ZERO).sum()),
            tie=int((np.abs(residual) <= ZERO).sum()),
        )
    return summary


def analyze_path(arrays, manifest, record, seed, ci, mode):
    delay = manifest["delays"][ci]
    mi = manifest["policies"].index(mode)
    gi = manifest["search_policies"].index(mode)
    policy = record["clocks"][str(delay)]["policies"][mode]
    originals = policy["progress"]
    block_ids = [p["block_id"] for p in originals]
    stored_origins = arrays["review_origins"][ci, gi]
    assert block_ids == np.flatnonzero(stored_origins >= 0).tolist()
    used = [p for p in originals if p["used"]]
    idx = np.array([p["block_id"] for p in used], dtype=int)
    assert (
        len(idx)
        and np.all(idx >= 24)
        and all(p["discarded"] != p["used"] for p in originals)
    )
    assert arrays["native_valid"][idx].all()
    scores, strata = row_scores(
        arrays["probabilities"][ci, mi, idx],
        arrays["shadow_probabilities"][ci, gi, idx],
        arrays["true_probabilities"][idx],
        arrays["label_states"][idx],
        arrays["released_labels"][idx],
    )
    panels = scores.sum(axis=1)
    reviews = {r["origin"]: r for r in policy["reviews"]}
    by_origin = defaultdict(list)
    for i, p in enumerate(used):
        t = p["block_id"]
        assert t + delay == p["release_before_issue"] or (
            t + delay >= 216 and p["release_before_issue"] is None
        )
        assert p["terminal"] == (t + delay >= 216)
        assert (
            stored_origins[t] == p["origin"]
            and arrays["shadow_indices"][ci, gi, t] == p["shadow_index"]
        )
        assert p["complete_count"] == np.sum(strata[i] == 0)
        by_origin[p["origin"]].append(i)
    assert set(by_origin) == set(reviews)
    row_records = []
    counts = Counter(
        reviews=len(reviews),
        issued_panels=len(block_ids),
        used_panels=len(idx),
        discarded_panels=len(block_ids) - len(idx),
        used_hour_visits=idx.size * 64,
    )
    comparisons = defaultdict(Counter)
    max_error = 0.0
    orig_col = 2 if mode == "cc" else 1
    for origin, ii in by_origin.items():
        r = reviews[origin]
        ids = idx[ii].tolist()
        assert (
            len(ii) == r["panels_used"]
            and ids == list(range(origin, origin + len(ii)))
            and 1 <= len(ii) <= 4
        )
        assert [used[i]["shadow_index"] for i in ii] == list(range(1, len(ii) + 1))
        discarded = r["discarded_issue_ids"]
        assert r["issued_issue_ids"] == ids + discarded
        assert all(x in block_ids and x not in idx for x in discarded)
        values = panels[ii]
        cumulative = values.cumsum(axis=0)
        outcomes = [
            outcome(cumulative[:, j], ids[-1], delay, discarded, 216) for j in range(3)
        ]
        stage, reason, before = outcomes[orig_col]
        assert (stage, reason) == (r["panels_used"], r["reason"])
        assert r["installed"] == (reason == "upper" and before is not None)
        assert r["effective_issue_id"] == (before if r["installed"] else None)
        assert r["terminal"] == (ids[-1] + delay >= 216)
        counts["original_" + reason] += 1
        counts["original_effective_upper"] += int(r["installed"])
        counts["original_terminal_upper"] += int(reason == "upper" and r["terminal"])
        for n, i in enumerate(ii):
            max_error = max(
                max_error,
                abs(used[i]["gain"] - values[n, orig_col]),
                abs(used[i]["cumulative_gain"] - cumulative[n, orig_col]),
            )
        for a, b in PAIRS:
            k = NAMES[a] + "_vs_" + NAMES[b]
            stat = comparisons[k]
            both_open = True
            for v in cumulative:
                ba, bb = band(v[a]), band(v[b])
                stat["prefixes"] += 1
                stat["sign_difference"] += sign(v[a]) != sign(v[b])
                stat["strict_sign_reversal"] += sign(v[a]) * sign(v[b]) == -1
                stat["barrier_difference"] += ba != bb
                if both_open:
                    stat["both_open_prefixes"] += 1
                    stat["both_open_barrier_difference"] += ba != bb
                    both_open = ba == bb == "inside"
            ra, rb = outcomes[a][1], outcomes[b][1]
            stat["different_first_status_or_stage"] += (
                outcomes[a][:2] != outcomes[b][:2]
            )
            stat["opposite_first_barrier"] += {ra, rb} == {"upper", "lower"}
            stat["either_truncated"] += "truncated_at_original_stop" in (ra, rb)
            stat["either_terminal_censored"] += "terminal_censored" in (ra, rb)
        row_records.append(
            [
                origin,
                r["edit"],
                r["effective_issue_id"],
                discarded,
                ids,
                values.tolist(),
                outcomes,
            ]
        )
    assert max_error < 1e-8
    totals = dict(
        zip(
            (*NAMES, "expected_residual"), scores.sum(axis=(0, 1)).tolist(), strict=True
        )
    )
    totals["residual"] = totals["full"] - totals["observed"]
    totals["residual_minus_expected"] = totals["residual"] - totals["expected_residual"]
    return dict(
        seed=seed,
        delay=delay,
        mode=mode,
        counts=dict(counts),
        prefix_comparisons=comparisons,
        total_gains=totals,
        by_visible=summarize_strata(scores, strata),
        reviews=row_records,
        max_original_gain_error=max_error,
    ), set(idx.tolist())


def mean_ci(xs):
    x = np.array(xs, dtype=float)
    m = float(np.mean(x))
    h = float(1.96 * np.std(x, ddof=1) / np.sqrt(len(x)))
    return dict(
        mean=m,
        interval=[m - h, m + h],
        higher=int(np.sum(x > 1e-8)),
        tie=int(np.sum(np.abs(x) <= 1e-8)),
        lower=int(np.sum(x < -1e-8)),
    )


def combine(rows):
    counts = Counter()
    strata = defaultdict(Counter)
    paired = defaultdict(Counter)
    for r in rows:
        counts.update(r["counts"])
        for k, s in r["by_visible"].items():
            strata[k].update(s)
        for k, s in r["prefix_comparisons"].items():
            paired[k].update(s)
    return dict(
        counts=counts,
        by_visible=strata,
        prefix_comparisons=paired,
        per_seed={
            k: mean_ci([r["total_gains"][k] for r in rows])
            for k in rows[0]["total_gains"]
        },
    )


def fixture():
    p = np.array([[0.3, 0.2, 0.1, 0.4]] * 5)
    q = np.array([[0.3, 0.1, 0.2, 0.4]] * 5)
    law = np.array([[0.2, 0.4, 0.1, 0.3]] * 5)
    y = np.array([1, 1, 2, 0, 3])
    visible = np.array([[1, 0], [1, -1], [-1, 1], [0, -1], [-1, 1]])
    g, s = row_scores(p, q, law, y, visible)
    assert s.tolist() == [0, 2, 4, 1, 4]
    assert np.allclose(
        g[1],
        [
            math.log(0.5),
            math.log(0.5 / 0.6),
            0,
            4 / 7 * math.log((0.1 / 0.5) / (0.2 / 0.6))
            + 3 / 7 * math.log((0.4 / 0.5) / (0.4 / 0.6)),
        ],
    )
    assert (
        abs(
            g[2, 3]
            - (
                0.25 * math.log((0.2 / 0.6) / (0.1 / 0.5))
                + 0.75 * math.log((0.4 / 0.6) / (0.4 / 0.5))
            )
        )
        < 1e-12
    )
    assert g[0, 3] == 0
    assert outcome([0.0, -3.0], 212, 2, [], 216) == (2, "lower", 214)
    assert outcome([3.0], 215, 2, [], 216) == (1, "upper", None)
    assert outcome([0.0, 0.0], 215, 2, [], 216) == (2, "terminal_censored", None)
    assert outcome([0.0], 214, 2, [215], 216) == (1, "truncated_at_original_stop", None)
    assert outcome([0.0] * 4, 215, 2, [], 216) == (4, "horizon", None)
    return dict(
        distribution="five deterministic fixture rows, no registered outcomes",
        status="PASS",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", action="store_true")
    args = parser.parse_args()
    tested = fixture()
    if args.fixture:
        print(tested)
        return
    original = SOURCE / "controlled.json"
    manifest = json.loads(original.read_bytes())
    assert manifest["seeds"] == list(range(92000, 92024)) and manifest["delays"] == [
        2,
        1,
    ]
    case = manifest["conditions"][STEM]
    archive, events = SOURCE / case["archive"], SOURCE / case["events"]
    runtime = SOURCE / "runtime.json"
    hashes = {
        p.name: digest(p) for p in (runtime, original, archive, events, Path(__file__))
    }
    assert (
        json.loads(runtime.read_bytes())["controlled_sha256"] == hashes[original.name]
    )
    assert (
        hashes[archive.name] == manifest["ledgers"][archive.name]
        and hashes[events.name] == manifest["event_ledgers"][events.name]
    )
    rows = []
    unique = set()
    unique_hidden = 0
    with (
        np.load(archive, allow_pickle=False) as bank,
        gzip.open(events, "rt") as stream,
    ):
        for seed, header, line in zip(
            manifest["seeds"], case["seeds"], stream, strict=True
        ):
            rec = json.loads(line)
            assert (rec["seed"], rec["law"], rec["scenario"]) == (
                seed,
                "hetero",
                "random",
            )
            assert rec["array_sha256"] == header["array_sha256"]
            fields = {f: bank[f"seed_{seed}_{f}"] for f in FIELDS}
            for k, v in fields.items():
                assert (
                    hashlib.sha256(np.ascontiguousarray(v).view("u1")).hexdigest()
                    == header["array_sha256"][k]
                )
            seed_blocks = set()
            for ci in (0, 1):
                for mode in ("cc", "oo"):
                    row, blocks = analyze_path(fields, manifest, rec, seed, ci, mode)
                    rows.append(row)
                    seed_blocks.update(blocks)
            unique.update((seed, t) for t in seed_blocks)
            unique_hidden += int(
                (fields["released_labels"][sorted(seed_blocks)] < 0).any(axis=-1).sum()
            )
    summaries = {
        f"{delay}_{mode}": combine(
            [r for r in rows if (r["delay"], r["mode"]) == (delay, mode)]
        )
        for delay in (2, 1)
        for mode in ("cc", "oo")
    }
    result = dict(
        scope="Primary hetero_random, 24 seeds, archived consumed cc/oo comparison panels only",
        fields=FIELDS,
        source_hashes=hashes,
        fixture=tested,
        review_columns=[
            "origin",
            "edit",
            "actual_effective_issue",
            "discarded_issue_ids",
            "used_issue_ids",
            "panel_gain_rows[full,observed,complete_only,conditional_expected_omission]",
            "per_rule_first[stage,reason,release_before_issue_for_crossing] in full,observed,complete_only order",
        ],
        unique_seed_blocks=len(unique),
        unique_physical_hours=len(unique) * 64,
        unique_single_meter_hours=unique_hidden,
        summaries=summaries,
        max_original_gain_error=max(r["max_original_gain_error"] for r in rows),
        seed_paths=rows,
    )
    (HERE / "synthetic_shadow.json").write_text(
        json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n"
    )
    for k, v in summaries.items():
        print(
            k,
            v["counts"],
            {m: round(x["mean"], 3) for m, x in v["per_seed"].items()},
            flush=True,
        )


if __name__ == "__main__":
    main()

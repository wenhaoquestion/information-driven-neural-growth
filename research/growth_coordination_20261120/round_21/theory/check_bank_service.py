"""Trace the actual four-release bank under subgroup and parity drift."""

import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


OUT = Path(__file__).resolve().parents[1] / "prototype/results"
ARMS = ("a_support", "legacy", "root", "bank")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def experts(catalog):
    temp = [(0, e[1], e[1]) if e[0] == 0 else (e[1], e[2][1], e[3][1]) for e in catalog]
    return np.array(temp).T


def windows(d):
    start = 56 + d
    return {
        "stable": slice(24, 56),
        "blind": slice(56, start),
        **{f"{k}new": slice(start + k - 1, start + k) for k in (1, 2, 3, 4)},
        "early": slice(56, 72),
        "late": slice(72, 216),
        "deployed": slice(24, 216),
    }


def shifted(m, b):
    return m * np.exp(b) / (1 - m + m * np.exp(b))


def ce(p, y):
    y = np.asarray(y, dtype=float)
    return -(y * np.log(p) + (1 - y) * np.log1p(-p))


def recompute(m, bits, visible, hist, grid, layout, bank, weights):
    j, lo, hi = layout
    logs = []
    mx = 0
    for t in range(len(m)):
        case = shifted(m[t, :, None], grid)
        idx = np.where(((bits[t, :, None] >> j) & 1) != 0, hi, lo)
        p = case[np.arange(len(case))[:, None], idx]
        known = visible[t] >= 0
        logs.append(-ce(p[known], visible[t, known, None]).sum(axis=0))
        if t >= 24:
            for ci in range(2):
                w = weights[ci, t - 24]
                np.testing.assert_allclose(p @ w, bank[ci, t], rtol=0, atol=4e-14)
    logs = np.array(logs)
    prior = np.full(len(j), np.log(0.5 / (len(j) - 1)))
    prior[0] = np.log(0.5)
    for ci in range(2):
        for t in range(24, len(m)):
            used = hist[ci, t]
            assert len(used) == 4 and min(used) >= 0
            a = prior + logs[used].sum(axis=0)
            unnorm = np.exp(a - a.max())
            err = np.max(abs(unnorm / unnorm.sum() - weights[ci, t - 24]))
            mx = max(mx, err)
    assert mx < 2e-12
    return mx


def run():
    print(
        "trace columns: law delay window; exact_stump_weight X_family_weight base_weight "
        "exact_stump_share_of_busy_mass target_contrast; contrast realized_A_loss expected_A_loss for",
        *ARMS,
    )
    print(
        "cost columns: law delay arm candidate_score_rows bank_issue_rows bank_score_rows "
        "peak_state_array_bytes recorded_ms"
    )
    mfest = json.loads((OUT / "controlled.json").read_text())
    rt = json.loads((OUT / "runtime.json").read_text())
    assert rt["exit_code"] == 0 and sha(OUT / "controlled.json") == rt["controlled_sha256"]
    assert sha(OUT.parent / "freeze.json") == rt["freeze_sha256"] == mfest["freeze_sha256"]
    assert mfest["seeds"] == list(range(92100, 92124)) and mfest["delays"] == [2, 1]
    catalog = mfest["bank_entries"]
    layout = experts(catalog)
    assert len(catalog) == 1331
    grid = np.array(mfest["leaf_offsets"])
    armids = [mfest["policies"].index(v) for v in ARMS]
    for law in ("subgroup", "interaction"):
        data = mfest["conditions"][law + "_permanent"]
        arc, events = OUT / data["archive"], OUT / data["events"]
        assert (
            sha(arc) == mfest["ledgers"][arc.name]
            and sha(events) == mfest["event_ledgers"][events.name]
        )
        summaries = defaultdict(list)
        costs = defaultdict(list)
        with np.load(arc, allow_pickle=False) as a, gzip.open(events, "rt") as f:
            for s, line in zip(mfest["seeds"], f, strict=True):
                ev = json.loads(line)
                assert (s, law, "permanent") == (ev["seed"], ev["law"], ev["scenario"])

                def get(k):
                    return a[f"seed_{s}_{k}"]

                weights = get("bank_weights")
                assert np.max(abs(weights.sum(axis=-1) - 1)) < 1e-12
                hashes = get("bank_weight_hash")
                assert all(
                    hashlib.sha256(t.tobytes()).digest() == h.tobytes()
                    for c, hc in zip(weights, hashes)
                    for t, h in zip(c, hc)
                )
                bits, m, target = get("feature_masks"), get("base_a"), get("true_a")
                y, visible = get("labels")[..., 0], get("released_labels")[..., 0]
                hist = get("history_block_ids")
                x, z = (
                    2 * ((bits >> ev["coordinates"][v]) & 1).astype(int) - 1 for v in ("X", "Z")
                )
                named = catalog.index([1, ev["coordinates"]["X"], [0, 1], [0, 9]])
                family = np.array([e[0] == 1 and e[1] == ev["coordinates"]["X"] for e in catalog])
                assert family.sum() == 110 and grid[1] == -1 and grid[9] == 1
                fn = shifted(m, x)
                signal = x if law == "subgroup" else x * z
                np.testing.assert_allclose(
                    target[56:], shifted(m[56:], signal[56:]), rtol=0, atol=4e-15
                )
                probs = get("a_probabilities")[:, armids]
                if s == 92100:
                    err = recompute(m, bits, visible, hist, grid, layout, probs[:, 3], weights)
                    print("entire seed replay", law, s, "maximum weight difference", f"{err:.3g}")
                for ci, d in enumerate(mfest["delays"]):
                    for w, sel in windows(d).items():
                        h = hist[ci, sel]
                        if w.endswith("new"):
                            assert np.all((h >= 56).sum(axis=1) == int(w[0]))
                        if w in ("stable", "blind"):
                            assert (h < 56).all()
                        ss = slice(sel.start - 24, sel.stop - 24)
                        ws = weights[ci, ss]
                        pw = ws[:, named]
                        mw = ws[:, family].sum(axis=1)
                        p = probs[ci, :, sel, :]
                        base, grp = m[sel], signal[sel]

                        # Summarize changes from common m, using the actually issued hours.
                        def contrast(prob):
                            diff = prob - base
                            return diff[grp > 0].mean() - diff[grp < 0].mean()

                        mass = (pw[:, None] * fn[sel]).sum() / p[3].sum()
                        metrics = [
                            pw.mean(),
                            mw.mean(),
                            ws[:, 0].mean(),
                            mass,
                            contrast(target[sel]),
                        ]
                        for pred in p:
                            metrics.extend(
                                (
                                    contrast(pred),
                                    ce(pred, y[sel]).sum(axis=1).mean(),
                                    ce(pred, target[sel]).sum(axis=1).mean(),
                                )
                            )
                        summaries[d, w].append(metrics)
                    for name in ARMS:
                        rec = ev["clocks"][str(d)]["policies"][name]
                        work = rec["work"]
                        sc = work["scored"]
                        dt = ev["timing"][str(d)][name]
                        ms = (
                            sum(
                                dt[k]
                                for k in (
                                    "construct_ns",
                                    "warm_issue_ns",
                                    "warm_release_ns",
                                    "scored_issue_ns",
                                    "scored_release_ns",
                                    "terminal_release_ns",
                                )
                            )
                            / 1e6
                        )
                        rank = sc["candidate_score_rows"]
                        issued = sc["bank_expert_rows_issued"]
                        scored = sc["bank_expert_rows_scored"]
                        if name == "bank":
                            assert issued == 192 * 64 * 1331 and scored == 1331 * np.count_nonzero(
                                visible[24:] >= 0
                            )
                        costs[d, name].append(
                            (rank, issued, scored, work["peak_state_array_bytes"], ms)
                        )
        for (d, w), vals in summaries.items():
            mean = np.mean(vals, axis=0)
            assert min(mean[j] for j in (6, 7, 9, 10, 12, 13, 15, 16)) >= 0
            print("trace", law, d, w, *(f"{v:.8g}" for v in mean))
            if w in ("late", "deployed"):
                t = np.array(vals)
                better = np.count_nonzero(t[:, 16] < t[:, 7] - 1e-8)
                tied = np.count_nonzero(np.abs(t[:, 16] - t[:, 7]) <= 1e-8)
                print(
                    "bank expected loss lower/tie/higher vs growth",
                    law,
                    d,
                    w,
                    better,
                    tied,
                    24 - better - tied,
                )
        for (d, arm), vals in costs.items():
            print("cost", law, d, arm, *(f"{v:.2f}" for v in np.mean(vals, axis=0)))


if __name__ == "__main__":
    run()

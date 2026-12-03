"""Reprice the two registered stump banks from original visible feedback. Read-only."""

from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

PROTO = Path(__file__).resolve().parents[1] / "prototype"
OUT = PROTO / "results"
MODES = ("cc", "oo", "bank_cc", "bank_oo")


def sha(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def expert_catalog(manifest):
    entries = [[0, 5]] + [[0, i] for i in range(11) if i != 5]
    entries += [
        [1, predicate, [0, left], [0, right]]
        for predicate in range(12)
        for left in range(11)
        for right in range(11)
        if left != right
    ]
    assert entries == manifest["bank_entries"] and len(entries) == 1331
    return np.array([(0, e[1], e[1]) if e[0] == 0 else (e[1], e[2][1], e[3][1]) for e in entries]).T


def ingredients(q, bits, catalog, offsets):
    j, lo, hi = catalog
    idx = np.where((bits[:, None] >> j) & 1, hi, lo)
    d = q[:, 1] + q[:, 2]
    a = q[:, 1, None] * np.exp(offsets)
    b = q[:, 2, None]
    qs = np.tile(q[:, None, :], (1, 11, 1))
    qs[:, :, 1] = d[:, None] * a / (a + b)
    qs[:, :, 2] = d[:, None] * b / (a + b)
    qs[:, 5, :] = q
    return idx, qs


def bank_reconstruction(q, bits, released, history, weights, issued, manifest):
    catalog = expert_catalog(manifest)
    offsets = np.array(manifest["leaf_offsets"])
    prior = np.full(1331, 0.5 / 1330)
    prior[0] = 0.5
    by_block = np.empty((2, 216, 1331))
    max_weight_error = max_forecast_error = 0.0
    base_gaps, tvs = [], []
    for t, (base, mask, y) in enumerate(zip(q, bits, released, strict=True)):
        idx, qs = ingredients(base, mask, catalog, offsets)
        visible = y >= 0
        complete = visible.all(axis=1)
        state = np.array([[0, 0], [1, 0], [0, 1], [1, 1]])
        compatible = ((~visible[:, None, :]) | (y[:, None, :] == state[None, :, :])).all(axis=-1)
        mass = (qs * compatible[:, None, :]).sum(axis=2)
        relative = np.log(mass / mass[:, 5, None])
        relative[~visible.any(axis=1)] = 0.0
        expert_gains = np.take_along_axis(relative, idx, axis=1)
        by_block[0, t] = expert_gains[complete].sum(axis=0)
        by_block[1, t] = expert_gains.sum(axis=0)
        if t < 24:
            continue
        for ci, delay in enumerate(manifest["delays"]):
            h = np.arange(t - delay - 3, t - delay + 1)
            assert np.array_equal(history[ci, t], h)
            for bank in (0, 1):
                log_w = np.log(prior) + by_block[bank, h].sum(axis=0)
                w = np.exp(log_w - log_w.max())
                w /= w.sum()
                max_weight_error = max(
                    max_weight_error, np.abs(w - weights[ci, bank, t - 24]).max()
                )
                # Offset groups produce the same mean as the dense 1,331-forecast mixture.
                grouped = np.column_stack([np.sum((idx == k) * w, axis=1) for k in range(11)])
                mixture = (qs * grouped[:, :, None]).sum(axis=1)
                max_forecast_error = max(
                    max_forecast_error, np.abs(mixture - issued[ci, bank, t]).max()
                )
            base_gaps.append(abs(weights[ci, 0, t - 24, 0] - weights[ci, 1, t - 24, 0]))
            tvs.append(np.abs(weights[ci, 0, t - 24] - weights[ci, 1, t - 24]).sum() / 2)
    assert max_weight_error < 2e-12 and max_forecast_error < 2e-12
    return max_weight_error, max_forecast_error, max(base_gaps), max(tvs)


def tie_ranks():
    ranks = np.empty((192, 64, 2), dtype=int)
    for t in range(24, 216):
        keys = [
            (hashlib.sha256(f"R19-synthetic|{t}|{i}|{c}".encode()).digest(), i, s)
            for i in range(64)
            for s, c in enumerate("NS")
        ]
        for r, (_, i, s) in enumerate(sorted(keys)):
            ranks[t - 24, i, s] = r
    return ranks


def scores(q, truth, states, ranks):
    exclusive = q[:, :, 1:3]
    side = (exclusive[:, :, 1] > exclusive[:, :, 0]) | (
        (exclusive[:, :, 1] == exclusive[:, :, 0]) & (ranks[:, :, 1] < ranks[:, :, 0])
    )
    t, row = np.indices(side.shape)
    direction = side.astype(int)
    sel = np.lexsort((ranks[t, row, direction], -exclusive[t, row, direction]), axis=1)[:, :6]
    t = np.arange(len(sel))[:, None]
    win = 1 + direction[t, sel]
    return dict(
        hits=int(np.sum(states[t, sel] == win)),
        expected_hits=float(truth[t, sel, win].sum()),
        latent_loss=float(-np.log(np.take_along_axis(q, states[:, :, None], axis=2)).sum()),
        expected_loss=float(-(truth * np.log(q)).sum()),
    )


def check():
    manifest = json.loads((OUT / "controlled.json").read_bytes())
    runtime = json.loads((OUT / "runtime.json").read_bytes())
    assert (
        runtime["controlled_sha256"]
        == "373f258f8dca046137c8f9767daaa9058729b7c1af554a5b04fc728a1e4780cd"
    )
    assert runtime["controlled_sha256"] == sha(OUT / "controlled.json")
    assert runtime["freeze_sha256"] == manifest["freeze_sha256"] == sha(PROTO / "freeze.json")
    ranks, summary = tie_ranks(), defaultdict(list)
    for scenario in ("random", "complete"):
        stem = "hetero_" + scenario
        spec = manifest["conditions"][stem]
        archive, events = spec["archive"], spec["events"]
        assert sha(OUT / archive) == manifest["ledgers"][archive]
        assert sha(OUT / events) == manifest["event_ledgers"][events]
        with np.load(OUT / archive, allow_pickle=False) as data, gzip.open(OUT / events, "rt") as f:
            for sr, line in zip(spec["seeds"], f, strict=True):
                rec = json.loads(line)
                seed = sr["seed"]
                assert seed == rec["seed"] and sr["array_sha256"] == rec["array_sha256"]

                def read(k):
                    a = data[f"seed_{seed}_{k}"]
                    assert hashlib.sha256(a.tobytes(order="C")).hexdigest() == sr["array_sha256"][k]
                    return a

                q = read("probabilities")
                if scenario == "complete":
                    for left, right in (("cc", "oo"), ("bank_cc", "bank_oo")):
                        assert np.array_equal(
                            q[:, manifest["policies"].index(left)],
                            q[:, manifest["policies"].index(right)],
                        )
                if seed == manifest["seeds"][0]:
                    ib = [manifest["policies"].index(k) for k in ("bank_cc", "bank_oo")]
                    chk = bank_reconstruction(
                        read("bases"),
                        read("feature_masks"),
                        read("released_labels"),
                        read("history_block_ids"),
                        read("bank_weights"),
                        q[:, ib],
                        manifest,
                    )
                    print(
                        scenario,
                        seed,
                        "maximum weight, forecast, base-weight contrast, total variation:",
                        *chk,
                    )
                    if scenario == "complete":
                        assert chk[2] == chk[3] == 0.0
                truth, states = read("true_probabilities")[24:], read("label_states")[24:]
                for ci, delay in enumerate(manifest["delays"]):
                    for a in MODES:
                        m = manifest["policies"].index(a)
                        z = scores(q[ci, m, 24:], truth, states, ranks)
                        h = rec["clocks"][str(delay)]["policies"][a]["work"]
                        sc = h["scored"]
                        timing = rec["timing"][str(delay)][a]
                        z.update(
                            peak_state=h["peak_state_array_bytes"],
                            peak_workspace=h["peak_group_workspace_bytes"],
                            candidates=sc["ranked_candidates"],
                            dense_predictions=sc["bank_expert_rows_issued"],
                            singles=sc["bank_dense_single_expert_rows"],
                            bank_projection=sc["bank_probability_contraction_cells"],
                            issued_ms=timing["scored_issue_ns"] / 1e6,
                            release_ms=(timing["scored_release_ns"] + timing["terminal_release_ns"])
                            / 1e6,
                        )
                        summary[scenario, delay, a].append(z)
    for key, vals in summary.items():
        assert len(vals) == 24
        print(*key, {k: round(float(np.mean([z[k] for z in vals])), 5) for k in vals[0]})
    for scenario in ("random", "complete"):
        for delay in manifest["delays"]:
            for left, right in (("bank_cc", "cc"), ("bank_oo", "oo"), ("bank_oo", "bank_cc")):
                paired = list(
                    zip(
                        summary[scenario, delay, left], summary[scenario, delay, right], strict=True
                    )
                )
                diff = np.array([a["hits"] - b["hits"] for a, b in paired])
                print(
                    scenario,
                    delay,
                    left,
                    "minus",
                    right,
                    "hit gain, paired 95% half width",
                    diff.mean(),
                    1.96 * diff.std(ddof=1) / len(diff) ** 0.5,
                )
    print("controlled manifest", sha(OUT / "controlled.json"))


if __name__ == "__main__":
    check()

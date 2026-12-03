"""Price the fixed immediate pair against the direct gate and verify conditional audit-label noise."""

import csv
import gzip
import json
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.special import logit

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "prototype/results"
GRID = np.array([-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5])
RESIDUAL = ("global", "staged", "direct", "fixed_stump", "fixed_pair")
STRATA = (("interaction", 2), ("interaction", 1), ("main_effect", 2), ("stationary", 2))
WINDOW = {
    "full": (24, 216),
    "stable": (24, 56),
    "changed": (56, 216),
    "early_changed": (56, 72),
    "post_early": (72, 216),
}
SEEDS = tuple(range(92400, 92424))


def ids(mask, features):
    out = np.zeros_like(mask)
    for j in features:
        out = 2 * out + ((mask >> j) & 1)
    return out


def cell_oracle(table, groups, size):
    # table[i,g] is the known-law loss on row i at grid offset g.
    sums = np.zeros((size, len(GRID)))
    np.add.at(sums, groups, table)
    return np.min(sums, axis=1).sum()


def price(seed, archive, event, modes):
    def get(field):
        return archive[f"seed_{seed}_{field}"]

    bank = get("bank_a")
    true = get("true_a")
    mask = get("assessment_mask").astype(bool)
    features = get("feature_masks")
    state = get("residual_state_ids")[:, 24:]
    assert (state >= 0).all()
    table = event["residual_states"]
    issued = get("a_probabilities")
    np.testing.assert_array_equal(bank, issued[modes.index("bank")])
    y = get("labels")[24:, :, 0]
    assert np.array_equal(mask[24:], get("released_labels")[24:, :, 0] < 0)
    oracle = np.zeros((5, 192, 2))
    risk = np.zeros_like(oracle)
    correct = np.zeros((5, 192), dtype=bool)
    for j, t in enumerate(range(24, 216)):
        z = logit(bank[t])
        r = true[t]
        logits = z[:, None] + GRID
        risk_table = np.logaddexp(0, logits) - r[:, None] * logits
        cache = {}
        for m, arm in enumerate(RESIDUAL):
            f, coeff = table[state[m, j]]
            key = tuple(f)
            size = 1 << len(f)
            if key not in cache:
                groups = ids(features[t], f)
                cache[key] = (
                    groups,
                    cell_oracle(risk_table[mask[t]], groups[mask[t]], size),
                    cell_oracle(risk_table, groups, size),
                )
            groups, h_oracle, a_oracle = cache[key]
            correct[m, j] = key == (0, 1)
            oracle[m, j] = (h_oracle, a_oracle)
            loss = risk_table[np.arange(64), np.asarray(coeff)[groups]]
            p = issued[modes.index(arm), t]
            native = -r * np.log(p) - (1 - r) * np.log1p(-p)
            np.testing.assert_allclose(loss, native, rtol=0, atol=6e-15)
            risk[m, j] = (native[mask[t]].sum(), native.sum())
    regret = risk - oracle
    assert np.min(regret) > -1e-11
    slopes = logit(issued[modes.index("direct"), 24:]) - logit(issued[:, 24:])
    noise = ((y - true[24:]) * slopes * mask[24:]).sum(axis=2)
    variance = (true[24:] * (1 - true[24:]) * slopes**2 * mask[24:]).sum(axis=2)
    ranges_sq = (slopes**2 * mask[24:]).sum(axis=2)
    return oracle, regret, correct, noise, variance, ranges_sq


def read_reference():
    with (OUT / "seed_scores.csv").open(newline="") as inp:
        return {
            (
                r["law"],
                int(r["delay"]),
                int(r["seed"]),
                r["window"],
                r["policy"],
                r["frame"],
            ): (float(r["expected_a_loss"]), float(r["a_loss"]), int(r["n"]))
            for r in csv.DictReader(inp)
            if r["frame"] in ("held", "all") and r["window"] in WINDOW
        }


def main():
    manifest = json.loads((OUT / "controlled.json").read_bytes())
    reference = read_reference()
    records = {}
    for law, delay in STRATA:
        stem = f"{law}_d{delay}"
        store = []
        with (
            np.load(OUT / (stem + ".npz"), allow_pickle=False) as archive,
            gzip.open(OUT / (stem + ".jsonl.gz"), "rt") as events,
        ):
            for seed, line in zip(SEEDS, events, strict=True):
                event = json.loads(line)
                assert event["seed"] == seed
                store.append(price(seed, archive, event, manifest["policies"]))
        o, e, chosen, noise, variance, ranges_sq = (
            np.stack(data) for data in zip(*store)
        )
        rec = {}
        for window, (start, end) in WINDOW.items():
            sl = slice(start - 24, end - 24)
            cells = {}
            for m, arm in enumerate(RESIDUAL):
                hit = chosen[:, m, sl]
                values = dict(
                    ever_designated_pair=int(hit.any(axis=1).sum()),
                    panels_designated_pair_per_seed=float(hit.sum() / len(SEEDS)),
                )
                cells[arm] = values
                if arm not in ("direct", "fixed_pair"):
                    continue
                for idx, frame in enumerate(("held", "all")):
                    capacity = (o[:, m, sl, idx] - o[:, 2, sl, idx]).sum(axis=1)
                    fitting = (e[:, m, sl, idx] - e[:, 2, sl, idx]).sum(axis=1)
                    endpoint = np.array(
                        [
                            reference[law, delay, k, window, arm, frame][0]
                            - reference[law, delay, k, window, "direct", frame][0]
                            for k in SEEDS
                        ]
                    )
                    np.testing.assert_allclose(
                        capacity + fitting, endpoint, rtol=0, atol=1e-9
                    )
                    values[frame] = dict(
                        topology=mean(capacity),
                        offsets=mean(fitting),
                        achieved_expected_gain=mean(endpoint),
                        mean_arm_regret=mean(e[:, m, sl, idx].sum(axis=1)),
                    )
            metrics = {}
            for m, arm in enumerate(manifest["policies"]):
                ref = np.array(
                    [reference[law, delay, k, window, arm, "held"] for k in SEEDS]
                )
                direct = np.array(
                    [reference[law, delay, k, window, "direct", "held"] for k in SEEDS]
                )
                np.testing.assert_array_equal(ref[:, 2], direct[:, 2])
                expected = ref[:, 0] - direct[:, 0]
                observed = ref[:, 1] - direct[:, 1]
                eps = noise[:, m, sl].sum(axis=1)
                np.testing.assert_allclose(observed - expected, eps, rtol=0, atol=1e-9)
                n_seeds = len(SEEDS)
                sd = np.sqrt(variance[:, m, sl].sum()) / n_seeds
                margin = np.sqrt(np.log(40) * ranges_sq[:, m, sl].sum() / 2) / n_seeds
                metrics[arm] = dict(
                    expected=float(expected.mean()),
                    observed=float(observed.mean()),
                    conditional_label_noise=float(eps.mean()),
                    conditional_sd=float(sd),
                    conditional_95_hoeffding_halfwidth=float(margin),
                    total_held=int(direct[:, 2].sum()),
                )
            cells["held_comparisons"] = metrics
            rec[window] = cells
        records[stem] = rec
    print(json.dumps(records, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

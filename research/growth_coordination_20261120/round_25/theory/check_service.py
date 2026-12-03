"""Price achievable two-boundary gain on the actual bank, and read only issued controlled paths."""

import csv
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.special import logit, expit
from check_boundaries import GRID

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "prototype/results"
LAWS = (("band", 2), ("band", 1), ("threshold", 2), ("stationary", 2))
SEEDS = tuple(range(92500, 92524))
WINDOWS = dict(
    full=(24, 216),
    early_changed=(56, 72),
    changed=(56, 216),
    stable=(24, 56),
    post_early=(72, 216),
)
PRICE_KEYS = (
    "n",
    "robust_over_bank",
    "band_over_bank",
    "band_over_X",
    "band_over_Z",
    "band_over_per_issue_best_component",
    "nonpositive_or_tied_issues",
)


def oracle_series(bank, true, raw, mask):
    cell = ((raw & 1) + ((raw >> 1) & 1)).astype(int)
    x = (raw & 1).astype(int)
    z = ((raw >> 1) & 1).astype(int)
    assert ((z <= x) & (cell >= 0) & (cell <= 2)).all()
    for j, n in enumerate([16, 32, 16]):
        assert ((cell == j).sum(axis=1) == n).all()
    logits = logit(bank)[:, :, None] + GRID
    ell = np.logaddexp(0, logits) - true[:, :, None] * logits
    robust = np.where(
        cell == 1, np.flatnonzero(GRID == 0.5)[0], np.flatnonzero(GRID == -1)[0]
    )
    safe = np.take_along_axis(ell, robust[:, :, None], axis=2)[:, :, 0]
    out = []
    for use in (mask, np.ones_like(mask)):
        b0 = (ell[:, :, 5] * use).sum(axis=1)
        costs = np.stack(
            [(ell * ((cell == j) & use)[:, :, None]).sum(axis=1) for j in range(3)],
            axis=1,
        )
        best = costs.min(axis=2).sum(axis=1)
        left = costs[:, 0, :].min(axis=1) + costs[:, 1:, :].sum(axis=1).min(axis=1)
        right = costs[:, :2, :].sum(axis=1).min(axis=1) + costs[:, 2, :].min(axis=1)
        smaller = np.minimum(left, right) - best
        assert min(smaller) > -2e-14
        out.append(
            np.column_stack(
                (
                    use.sum(axis=1),
                    b0 - (safe * use).sum(axis=1),
                    b0 - best,
                    left - best,
                    right - best,
                    smaller,
                    smaller < 1e-12,
                )
            )
        )
    return np.stack(out, axis=1)


def price(seed, archive, event, manifest):
    def get(name):
        return archive[f"seed_{seed}_{name}"]

    mask = get("assessment_mask")
    bits = get("feature_masks")
    bank = get("bank_a")
    true = get("true_a")
    y = get("labels")[:, :, 0]
    ap = get("a_probabilities")
    modes = manifest["policies"]
    np.testing.assert_array_equal(bank, ap[modes.index("bank")])
    assert np.array_equal(mask[24:], get("released_labels")[24:, :, 0] < 0)
    state = get("residual_state_ids")
    cert = manifest["residual_policies"].index("domain_direct")
    path = []
    for t in range(24, 216):
        k = int(state[cert, t])
        assert k >= 0
        features, idx = event["residual_states"][k]
        groups = np.zeros(64, dtype=int)
        for j in features:
            groups = 2 * groups + ((bits[t] >> j) & 1)
        d = GRID[np.asarray(idx)[groups]]
        p = expit(logit(bank[t]) + d)
        np.testing.assert_allclose(
            p, ap[modes.index("domain_direct"), t], rtol=0, atol=3.5e-16
        )
        if features == [0, 1]:
            assert idx[1] == 5
            path.append(int(idx[0] != idx[2]) + int(idx[2] != idx[3]))
        else:
            path.append(-1)
    conditional = oracle_series(bank[24:], true[24:], bits[24:], mask[24:])
    lp0 = -np.log1p(-ap[:, 24:])
    lp1 = -np.log(ap[:, 24:])
    quiet = (lp0 * (1 - y[24:]) * mask[24:]).sum(axis=2)
    busy = (lp1 * y[24:] * mask[24:]).sum(axis=2)
    known = ((lp0 * (1 - true[24:]) + lp1 * true[24:]) * mask[24:]).sum(axis=2)
    return conditional, np.asarray(path), quiet, busy, known


def official():
    with (OUT / "seed_scores.csv").open() as src:
        return {
            (
                row["law"],
                int(row["delay"]),
                int(row["seed"]),
                row["window"],
                row["policy"],
            ): tuple(
                float(row[k]) for k in ("zero_loss", "one_loss", "expected_a_loss")
            )
            for row in csv.DictReader(src)
            if row["frame"] == "held"
        }


def price_stratum(law, lag, manifest, reference):
    stem = f"{law}_d{lag}"
    records = []
    with (
        np.load(OUT / f"{stem}.npz", allow_pickle=False) as src,
        gzip.open(OUT / f"{stem}.jsonl.gz", "rt") as events,
    ):
        for seed, line in zip(SEEDS, events, strict=True):
            data = json.loads(line)
            assert (data["seed"], data["law"], data["delay"]) == (seed, law, lag)
            records.append(price(seed, src, data, manifest))
    qs, paths, quiet, busy, risk = (np.stack(vs) for vs in zip(*records))
    idx = manifest["policies"].index("domain_direct")
    strict = manifest["policies"].index("direct")
    result = {}
    for name, (a, b) in WINDOWS.items():
        sl = slice(a - 24, b - 24)

        def aggregate(v):
            return v[:, :, sl].sum(axis=2)

        quiet_sum, busy_sum, risk_sum = map(aggregate, (quiet, busy, risk))
        comps = {}
        for j, arm in enumerate(manifest["policies"]):
            raw = np.column_stack((quiet_sum[:, j], busy_sum[:, j], risk_sum[:, j]))
            ref = [reference[law, lag, k, name, arm] for k in SEEDS]
            np.testing.assert_allclose(raw, ref, rtol=0, atol=1e-9)

            def stats(values):
                m = values.mean()
                hw = 1.96 * values.std(ddof=1) / np.sqrt(len(values))
                return dict(
                    mean=m,
                    ci=[m - hw, m + hw],
                    wins=int((values > 1e-8).sum()),
                    ties=int((abs(values) <= 1e-8).sum()),
                )

            g0 = quiet_sum[:, j] - quiet_sum[:, idx]
            g1 = busy_sum[:, j] - busy_sum[:, idx]
            d = dict(
                absolute=np.mean(quiet_sum[:, j] + busy_sum[:, j]),
                held=stats(g0 + g1),
                known=stats(risk_sum[:, j] - risk_sum[:, idx]),
                quiet=g0.mean(),
                busy=g1.mean(),
            )
            if arm == "direct":
                d["seed_gain"] = (g0 + g1).tolist()
            comps[arm] = d
        chosen = paths[:, sl]
        projection = {}
        for fr, frname in enumerate(("held", "all")):
            sums = qs[:, sl, fr, :].sum(axis=1)
            n = sums[:, 0].sum()
            projection[frname] = dict(
                total=int(n),
                per64={
                    k: 64 * v / n
                    for k, v in zip(PRICE_KEYS[1:-1], sums[:, 1:-1].sum(axis=0))
                },
                tied_component_issues=int(sums[:, -1].sum()),
                seed_fixed_per64=(64 * sums[:, 1] / sums[:, 0]).tolist(),
            )
        split = {}
        for typ in (-1, 0, 1, 2):
            pick = chosen == typ
            gap = (quiet[:, strict, sl] - quiet[:, idx, sl]) + (
                busy[:, strict, sl] - busy[:, idx, sl]
            )
            split[str(typ)] = dict(
                issues=int(pick.sum()),
                original_minus_aware=float((gap * pick).sum() / len(SEEDS)),
            )
        assert (
            abs(
                sum(s["original_minus_aware"] for s in split.values())
                - comps["direct"]["held"]["mean"]
            )
            < 1e-9
        )
        result[name] = dict(
            projections=projection,
            comparators=comps,
            service_by_active_boundaries=split,
            seeds_served_band=int((chosen >= 0).any(axis=1).sum()),
        )
    with (OUT / "seed_resources.csv").open() as input_file:
        rows = [
            row
            for row in csv.DictReader(input_file)
            if row["law"] == law and int(row["delay"]) == lag
        ]
    resource = {}
    for arm in ("bank", "direct", "domain_direct", "fixed_pair", "domain_pair", "band"):
        subset = [r for r in rows if r["policy"] == arm]
        assert {int(r["seed"]) for r in subset} == set(SEEDS) and len(subset) == len(
            SEEDS
        )

        def avg(k):
            return sum(int(r[k]) for r in subset) / len(SEEDS)

        assert all(
            int(r["standalone_call_ns"])
            == int(r["own_call_ns"]) + int(r["bank_charge_ns"])
            for r in subset
        )
        resource[arm] = dict(
            mean_structural_scans=avg("structural_candidates"),
            mean_eligible_scans=avg("eligible_candidates"),
            mean_distinct_shadow_rows=avg("distinct_shadow_score_rows"),
            own_call_ms=avg("own_call_ns") / 1e6,
            standalone_call_ms=avg("standalone_call_ns") / 1e6,
            max_own_peak_including_certificate=max(
                int(r["own_peak_with_certificate_bytes"]) for r in subset
            ),
        )
    result["resources"] = resource
    return result


def main():
    manifest = json.loads((OUT / "controlled.json").read_bytes())
    ref = official()
    print(
        json.dumps(
            {
                f"{law}_d{lag}": price_stratum(law, lag, manifest, ref)
                for law, lag in LAWS
            },
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()

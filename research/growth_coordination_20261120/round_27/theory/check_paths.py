"""Price fixed original binary loss endpoints, using no forecasting or optimization routine."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "prototype/results"
R26 = HERE.parents[1] / "round_26/prototype/results"
R25 = HERE.parents[1] / "round_25/prototype/results"
WINDOWS = dict(
    full=(24, 216),
    stable=(24, 56),
    changed=(56, 216),
    early_changed=(56, 72),
    post_early=(72, 216),
    late=(120, 216),
)


def sha(path):
    with path.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def stats(values):
    v = np.asarray(values)
    m = float(v.mean())
    delta = float(1.96 * v.std(ddof=1) / np.sqrt(len(v)))
    return dict(
        mean=m,
        interval=[m - delta, m + delta],
        wins=int((v > 1e-8).sum()),
        ties=int((np.abs(v) <= 1e-8).sum()),
        losses=int((v < -1e-8).sum()),
        seed_values=v.tolist(),
    )


def by_seed(
    raw, seed, native, costs, prior, prior_names, oracle, threshold, oracle_gap
):
    def read(member):
        return raw[f"seed_{seed}_{member}"]

    p = read("a_probabilities")
    q, g = p[native.index("bank")], p[native.index("domain_direct")]
    y, r, held = read("labels")[..., 0], read("true_a"), read("assessment_mask")
    assert np.array_equal(held, read("released_labels")[..., 0] < 0)
    oracle = np.reshape(oracle, (2, *q.shape))
    # Both endpoints are excesses against the same bank. Order is (0,1), then (menu,allocator).
    d0, d1 = costs[:, 0] - costs[:, 1]
    D = d1 - d0
    h = d0 + D * g
    truth = d0 + D * r
    observed = np.where(y, d1, d0)
    p_alloc = q * np.exp(-costs[1, 1])
    np.testing.assert_allclose(
        p_alloc, -np.expm1(np.log1p(-q) - costs[0, 1]), rtol=0, atol=3e-14
    )
    # KL(A || M) = scored paired log-loss gain at A's own probability.
    divergence = d0 + D * p_alloc
    assert np.all(np.abs(h + D * (r - g) - truth) < 3e-15)
    assert np.all(np.abs(truth + D * (y - r) - observed) < 3e-15)
    assert np.all(h.sum(-1) >= -threshold - 5e-12)
    remainder = (h - divergence).sum(-1)
    np.testing.assert_allclose(
        remainder, ((g - p_alloc) * D).sum(-1), rtol=0, atol=2e-13
    )
    # Curvature along the A-to-M segment is bounded above by sum(D^2)/4.
    curvature = np.sum(D**2, axis=-1) / 4
    step = np.ones_like(curvature)
    interior = (curvature > 0) & (threshold > 0)
    step[interior] = np.minimum(
        1, np.sqrt(2 * threshold[interior] / curvature[interior])
    )
    permissible = np.where(threshold == 0, 0, threshold / step + 0.5 * step * curvature)
    assert np.all(remainder >= -permissible - 5e-12)

    def loss(rate, prob):
        return -(1 - rate) * np.log1p(-prob) - rate * np.log(prob)

    observed_bank = loss(y, q)
    true_bank = loss(r, q)
    true_oracle_gain = (costs[0, 1] - oracle[0]) * (1 - r) + (
        costs[1, 1] - oracle[1]
    ) * r
    assert np.all(true_oracle_gain.sum(-1) >= -oracle_gap - 5e-12)
    for pair in (costs[:, 0], costs[:, 1], oracle):
        pk = pair.max(axis=0)
        assert np.all(
            np.sort(pk, axis=-1)[:, -6:].sum(-1) <= 6 * np.log1p(0.05) + 2e-13
        )
    out = {}
    for name, (lo, hi) in WINDOWS.items():
        sl = slice(lo, hi)
        take = held[sl]

        def on_held(x):
            return float(x[sl][take].sum())

        def on_issue(x):
            return float(x[sl].sum())

        obs_scores = {k: on_held(loss(y, p[i])) for i, k in enumerate(native)}
        known_scores = {k: on_held(loss(r, p[i])) for i, k in enumerate(native)}
        policies = [(arm, prior[:, index]) for index, arm in enumerate(prior_names)]
        policies.extend(
            [("menu", costs[:, 0]), ("allocator", costs[:, 1]), ("oracle", oracle)]
        )
        for k, e in policies:
            obs_scores[k] = on_held(observed_bank + np.where(y, e[1], e[0]))
            known_scores[k] = on_held(true_bank + e[0] * (1 - r) + e[1] * r)
        out[name] = dict(
            held_hours=int(take.sum()),
            obs_score=obs_scores,
            known_score=known_scores,
            primary_observed=on_held(observed),
            primary_known=on_held(truth),
            proxy_held=on_held(h),
            valuation_adjustment_held=on_held(D * (r - g)),
            outcome_adjustment_held=on_held(D * (y - r)),
            proxy_all=on_issue(h),
            kl_lower_all=on_issue(divergence),
            min_variational_remainder_per_issue=float(remainder[sl].min()),
            proxy_negative_held_issues=int(((h[sl] * take).sum(-1) < -1e-10).sum()),
            true_oracle_gain_held=on_held(true_oracle_gain),
            true_oracle_gain_all=on_issue(true_oracle_gain),
            true_oracle_negative_held_issues=int(
                ((true_oracle_gain[sl] * take).sum(-1) < -1e-10).sum()
            ),
            true_oracle_min_intended_issue=float(true_oracle_gain[sl].sum(-1).min()),
        )
    return out


def main():
    issue = json.loads((OUT / "issuance.json").read_bytes())
    assessment = json.loads((OUT / "assessment.json").read_bytes())
    assert assessment["issuance_sha256"] == sha(OUT / "issuance.json")
    assert issue["arms"] == ["menu", "allocator"] and issue["seeds"] == list(
        range(92500, 92524)
    )
    output = {}
    for stem, meta in issue["stems"].items():
        original = R25 / (stem + ".npz")
        archive = OUT / meta["file"]
        oracle = OUT / assessment["oracle"][stem]["file"]
        assert (
            sha(original) == meta["source_file_sha256"]
            and sha(archive) == meta["sha256"]
        )
        assert sha(oracle) == assessment["oracle"][stem]["sha256"]
        with np.load(archive) as z:
            costs = np.stack([z["excess_zero"], z["excess_one"]], axis=1)
            flags = z["diff_casewise_1e12"][:, 1]
            branch = z["path"][:, 1]
            menu = z["menu_choice"][:, 0]
            gap = z["gap_bound"][:, 1]
            alloc_changed = z["diff_menu_1e12"][:, 1]
            menu_exact = z["diff_menu_exact"][:, 1]
            case_exact = z["diff_casewise_exact"][:, 1]
        assert np.isfinite(gap).all() and (gap >= 0).all()
        with np.load(oracle) as z:
            opt = np.stack([z["excess_zero"], z["excess_one"]], axis=1)
            oracle_gap = z["gap_bound"][:, 0]
            assert np.isfinite(oracle_gap).all() and (oracle_gap >= 0).all()
        prior_file = R26 / (stem + "_issues.npz")
        assert sha(prior_file) == meta["prior_file_sha256"]
        with np.load(prior_file) as z:
            prior = np.stack([z["excess_zero"], z["excess_one"]], axis=1)
        with np.load(original) as raw:
            rows = [
                by_seed(
                    raw,
                    seed,
                    issue["native"],
                    costs[i],
                    prior[i],
                    issue["prior_arms"],
                    opt[i],
                    gap[i],
                    oracle_gap[i],
                )
                for i, seed in enumerate(issue["seeds"])
            ]
        windows = {}
        for name, (lo, hi) in WINDOWS.items():
            records = [v[name] for v in rows]
            sl = slice(lo, hi)
            cells = flags[:, sl]

            def tally(field):
                return {
                    str(k): int(v)
                    for k, v in sorted(Counter(field[:, sl].ravel()).items())
                }

            gain_names = [
                "primary_observed",
                "primary_known",
                "true_oracle_gain_held",
                "true_oracle_gain_all",
            ]
            agg = {k: stats([v[k] for v in records]) for k in gain_names}
            for key in ["obs_score", "known_score"]:
                agg[key] = {
                    k: float(np.mean([v[key][k] for v in records]))
                    for k in records[0][key]
                }
            ledger_keys = [
                "proxy_all",
                "proxy_held",
                "valuation_adjustment_held",
                "outcome_adjustment_held",
                "kl_lower_all",
            ]
            agg.update(
                {k: float(np.mean([v[k] for v in records])) for k in ledger_keys}
            )
            agg.update(
                held_hours=sum(v["held_hours"] for v in records),
                issues=int(cells.size),
                casewise_unchanged=int((cells == 0).sum()),
                casewise_exact_unchanged=int((case_exact[:, sl] == 0).sum()),
                menu_exact_unchanged=int((menu_exact[:, sl] == 0).sum()),
                menu_unchanged=int((alloc_changed[:, sl] == 0).sum()),
                paths=tally(branch),
                menu_choices=tally(menu),
                min_variational_remainder_per_issue=min(
                    v["min_variational_remainder_per_issue"] for v in records
                ),
                true_oracle_min_intended_issue=min(
                    v["true_oracle_min_intended_issue"] for v in records
                ),
                proxy_negative_held_issues=sum(
                    v["proxy_negative_held_issues"] for v in records
                ),
                true_oracle_negative_held_issues=sum(
                    v["true_oracle_negative_held_issues"] for v in records
                ),
            )
            assert (
                abs(
                    agg["proxy_held"]
                    + agg["valuation_adjustment_held"]
                    + agg["outcome_adjustment_held"]
                    - agg["primary_observed"]["mean"]
                )
                < 1e-10
            )
            assert (
                abs(
                    agg["known_score"]["allocator"]
                    - agg["known_score"]["oracle"]
                    - agg["true_oracle_gain_held"]["mean"]
                )
                < 1e-9
            )
            windows[name] = agg
        output[stem] = windows
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

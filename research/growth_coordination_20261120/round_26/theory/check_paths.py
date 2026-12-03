"""Price retained movement, log-score curvature and sparse subsets on immutable controlled issues."""

import hashlib
import json
from pathlib import Path

import numpy as np
from check_exposure import A, parts, raw_endpoints

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "prototype/results"
R25 = HERE.parents[1] / "round_25/prototype/results"
SEEDS = range(92500, 92524)
ARMS = ("uniform", "casewise", "common_hour", "common_subset")
WINDOWS = dict(full=(24, 216), stable=(24, 56), early_changed=(56, 72), later=(72, 216))
EPS = np.log1p(0.05)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def stats(v):
    v = np.asarray(v)
    m = float(v.mean())
    h = float(1.96 * v.std(ddof=1) / np.sqrt(len(v)))
    return dict(
        mean=m,
        lower=m - h,
        upper=m + h,
        wins=int((v > 1e-8).sum()),
        ties=int((abs(v) <= 1e-8).sum()),
    )


def aggregate_seed(raw, seed, modes, issue, seedno):
    ap = raw[f"seed_{seed}_a_probabilities"]
    q = ap[modes.index("bank")]
    g = ap[modes.index("domain_direct")]
    y = raw[f"seed_{seed}_labels"][:, :, 0]
    r = raw[f"seed_{seed}_true_a"]
    mask = raw[f"seed_{seed}_assessment_mask"]
    assert np.array_equal(mask[24:], raw[f"seed_{seed}_released_labels"][24:, :, 0] < 0)
    assert (q > 0).all() and (q < 1).all()
    assert (abs(np.log(g / q) - (np.log1p(-g) - np.log1p(-q))) < 1.5 + 1e-13).all()
    full = raw_endpoints(q, g)
    u = issue["effective_weights"][seedno]
    costs = np.stack([issue[k][seedno] for k in ("excess_zero", "excess_one")], axis=-1)
    np.testing.assert_allclose(
        -costs, np.log1p(u[:, :, :, None] * np.expm1(full)), rtol=0, atol=3e-14
    )
    assert (np.abs(u[:, q == g]) < 1e-13).all()
    cb = costs.max(axis=-1)
    k = 6
    worst = np.sort(cb, axis=-1)[:, :, ::-1]
    assert (worst[:3, :, 0] <= EPS + 3e-14).all()
    assert (worst[3, :, :k].sum(axis=-1) <= k * EPS + 3e-13).all()
    assert (cb[0] <= -np.log1p(-A * (1 - np.exp(-1.5))) + 3e-14).all()
    # Either possible label on every pair, with no substitution for a missing outcome.
    difference = costs[0] - costs[1]
    assert (difference >= -np.log1p(A) - 3e-14).all() and (
        difference <= 1.5 - np.log1p(A * np.expm1(1.5)) + 3e-14
    ).all()
    result = {}
    for name, (start, end) in WINDOWS.items():
        sl = slice(start, end)
        take = mask[sl]
        qsel = q[sl][take]
        gsel = g[sl][take]
        eligible = gsel != qsel
        chosen = full[sl][take]
        ux = u[:, sl][:, take]
        eps = costs[:, sl][:, take]
        prices = {}
        for frame, truth in (("observed", y[sl][take]), ("known", r[sl][take])):
            w = np.column_stack((1 - truth, truth))
            neutral = -(w * np.column_stack((np.log1p(-qsel), np.log(qsel)))).sum(
                axis=0
            )
            raw_terms = (w * chosen).sum(axis=0)
            by_arm = {
                mode: neutral - (w * raw_endpoints(qsel, ap[j, sl][take])).sum(axis=0)
                for j, mode in enumerate(modes)
            }
            for i, arm in enumerate(ARMS):
                by_arm[arm] = neutral + (w * eps[i]).sum(axis=0)

            def excess(i):
                return parts(
                    chosen[eligible],
                    w[eligible],
                    ux[i, eligible],
                    np.zeros(eligible.sum()),
                )

            pieces = {}
            for i, arm in enumerate(ARMS):
                terms = excess(i)
                assert abs(terms.sum() - (neutral - by_arm[arm]).sum()) < 1e-9
                pieces[arm] = terms
            prim = parts(
                chosen[eligible], w[eligible], ux[1, eligible], ux[0, eligible]
            )
            np.testing.assert_allclose(
                prim, pieces["casewise"] - pieces["uniform"], rtol=0, atol=2e-10
            )
            assert (
                abs(prim.sum() - np.sum(by_arm["uniform"] - by_arm["casewise"])) < 1e-9
            )
            assert np.sum(neutral - by_arm["uniform"]) >= A * raw_terms.sum() - 1e-9
            prices[frame] = (by_arm, prim, pieces)
        n = take.sum(axis=1)
        sharp = (cb[3, sl] * take).sum(axis=1)
        assert np.all(sharp <= np.maximum(k, n) * EPS + 1e-11)
        bound_from_size = np.take_along_axis(
            worst[3, sl].cumsum(axis=1), np.maximum(n - 1, 0)[:, None], axis=1
        )[:, 0]
        bound_from_size[n == 0] = 0
        assert np.all(sharp <= bound_from_size + 1e-12)
        assert np.all(sharp[n >= k] <= n[n >= k] * EPS + 1e-12)
        support = dict(
            n=int(take.sum()),
            raw_move=int(eligible.sum()),
            issues=int(len(n)),
            small=int((n < k).sum()),
            sparse_above_allowance=int(((n < k) & (sharp > n * EPS + 1e-13)).sum()),
            largest_subset_arm_intended_single_hour_excess=float(cb[3, sl].max()),
            any_row_over_cap_issues=int((cb[3, sl].max(axis=-1) > EPS + 1e-13).sum()),
            all_held_sum_worst=sharp.sum(),
            all_held_realized_subset_excess=(
                prices["observed"][0]["common_subset"] - prices["observed"][0]["bank"]
            ).sum(),
            full_case_on_moved=int((ux[1, eligible] == 1).sum()),
            subset_above_hourly=int(
                (
                    issue["common_weight"][seedno, 3, sl]
                    > issue["common_weight"][seedno, 2, sl] + 1e-12
                ).sum()
            ),
        )
        result[name] = (prices, support)
    return result


def stratum(stem, meta, modes):
    target = OUT / meta["file"]
    source = R25 / (stem + ".npz")
    assert sha(target) == meta["sha256"] and sha(source) == meta["source_file_sha256"]
    with np.load(target) as z:
        issue = {
            k: z[k]
            for k in ("effective_weights", "excess_zero", "excess_one", "common_weight")
        }
    with np.load(source) as z:
        rows = [
            aggregate_seed(z, seed, modes, issue, i) for i, seed in enumerate(SEEDS)
        ]
    result = {}
    for name in WINDOWS:
        recs = [row[name] for row in rows]
        byframe = {}
        for frame in ("observed", "known"):
            scored = [p[frame] for p, support in recs]
            case = np.stack([b["casewise"] for b, _, _ in scored])
            totals = {}
            comps = {}
            for mode in (*modes, *ARMS):
                v = np.stack([b[mode] for b, _, _ in scored])
                d = v - case
                totals[mode] = float(v.sum(axis=1).mean())
                comps[mode] = dict(
                    **stats(d.sum(axis=1)),
                    quiet=float(d[:, 0].mean()),
                    busy=float(d[:, 1].mean()),
                )
            sec = np.array(
                [(b["common_hour"] - b["common_subset"]).sum() for b, _, _ in scored]
            )
            terms = dict(
                zip(
                    ("mean_exposure", "covariance", "curvature"),
                    np.stack([p for _, p, _ in scored]).mean(axis=0),
                )
            )
            byframe[frame] = dict(
                loss=totals,
                over_case=comps,
                secondary=stats(sec),
                primary_terms=terms,
                secondary_seed_gains=sec.tolist(),
                primary_seed_gains=[
                    float((b["uniform"] - b["casewise"]).sum()) for b, _, _ in scored
                ],
                bank_gain_terms={
                    mode: np.stack([terms[mode] for _, _, terms in scored])
                    .mean(axis=0)
                    .tolist()
                    for mode in ARMS
                },
            )
        supports = [s for p, s in recs]
        tot = {}
        for k in supports[0]:
            vals = [r[k] for r in supports]
            tot[k] = (
                max(vals)
                if k == "largest_subset_arm_intended_single_hour_excess"
                else sum(vals)
            )
        result[name] = dict(**byframe, support=tot)
    return result


def main():
    manifest = json.loads((OUT / "issuance.json").read_bytes())
    assert manifest["arms"] == list(ARMS) and manifest["seeds"] == list(SEEDS)
    assert manifest["status"] == "ISSUED" and set(manifest["stems"]) == {
        "band_d2",
        "band_d1",
        "threshold_d2",
        "stationary_d2",
    }
    source = json.loads((R25 / "controlled.json").read_bytes())
    assert manifest["native"] == source["policies"]
    cohorts = {
        stem: stratum(stem, rec, manifest["native"])
        for stem, rec in manifest["stems"].items()
    }
    print(json.dumps(cohorts, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

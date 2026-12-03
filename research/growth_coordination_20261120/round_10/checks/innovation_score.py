"""Finite-label integration for already-issued forecasts. No simulator or policy imports."""

import hashlib
import json
import math
from pathlib import Path
import random
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
PROTOTYPE = HERE.parent / "prototype"
RELEASE = PROTOTYPE / "results"
PROTOCOL_SHA = "7eb7e57be6331fbf54c0ad2bd5f2b15222359558bbbcdddc49f4ad3930c05188"
LAWS = ("parity18", "parity075", "two_edges", "linear18", "stationary")
OTHERS = ("lex64", "permutation", "exact", "factor")
SEEDS = tuple(range(91000, 91024))
WIDTH, WARM, PRE, T = 12, 384, 2048, 12288
PERIODS = {"all": slice(None), "pre": slice(0, PRE), "post": slice(PRE, None)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def released():
    manifest = RELEASE / "controlled.json"
    paths = {law: RELEASE / f"{law}.npz" for law in LAWS}
    missing = [str(p.relative_to(PROTOTYPE)) for p in (manifest, *paths.values()) if not p.is_file()]
    if missing:
        raise SystemExit("Waiting for final release: " + ", ".join(missing))
    info = json.loads(manifest.read_bytes())
    assert tuple(info["seeds"]) == SEEDS
    assert sha(PROTOTYPE / "freeze.json") == info["freeze_sha256"]
    for path in paths.values():
        assert sha(path) == info["ledgers"][path.name], path.name
    return manifest, info, paths


def input_truth(law, seed, record, bases, masks, labels):
    assert bases.shape == masks.shape == labels.shape == (WARM + T,)
    assert np.all((masks >= 0) & (masks < 2**WIDTH))
    assert np.all((labels == 0) | (labels == 1))
    supports = tuple(1/(1+math.exp(-u)) for u in (-.4, .4))
    assert np.all((bases == supports[0]) | (bases == supports[1]))
    bits = ((masks[:, None] >> np.arange(WIDTH)) & 1).astype(np.uint8)
    binary = np.empty(len(labels), dtype=[("base", ">f8"), ("bits", "u1", (WIDTH,)), ("label", "u1")])
    binary["base"], binary["bits"], binary["label"] = bases, bits, labels
    assert digest(binary.tobytes()) == record["input_sha256"]
    assert digest(binary[:WARM].tobytes()) == record["warm_sha256"]
    prefix = digest(binary[:WARM+PRE].tobytes())
    all_covariates = digest(bits.tobytes() + bases.astype(">f8").tobytes())
    assert prefix == record["through_pre_sha256"] and all_covariates == record["features_base_sha256"]
    coords = list(range(WIDTH))
    random.Random(seed + 1_000_000).shuffle(coords)
    ids = dict(zip(("anchor", "A", "B", "C", "D"), coords[:5], strict=True))
    assert ids == record["coordinates"]
    z = 2*bits[WARM:].astype(np.int8) - 1
    eta = np.where(bases[WARM:] == supports[1], .4, -.4) + .65*z[:, ids["anchor"]]
    post = z[PRE:]
    a, b, c, d = (post[:, ids[k]] for k in ("A", "B", "C", "D"))
    if law == "linear18":
        eta[PRE:] += 1.8*a
    elif law in ("parity18", "parity075", "two_edges"):
        coefficient = {"parity18": 1.8, "parity075": .75, "two_edges": 1.2}[law]
        eta[PRE:] += coefficient*a*b
        if law == "two_edges":
            eta[PRE:] -= 1.2*c*d
    return 1/(1+np.exp(-eta)), (prefix, all_covariates)


def log_terms(p, logits):
    """Use original interior probabilities and only fall back on logits for rounded endpoints."""
    assert np.isfinite(p).all() and np.all((p >= 0) & (p <= 1))
    endpoints = (p == 0) | (p == 1)
    interior = ~endpoints
    one, zero = np.empty_like(p), np.empty_like(p)
    one[interior], zero[interior] = np.log(p[interior]), np.log1p(-p[interior])
    if np.any(endpoints):
        if logits is None or not np.isfinite(logits[endpoints]).all():
            raise ValueError("Issued endpoint requires a matching archived finite pre-label logit.")
        one[endpoints] = -np.logaddexp(0., -logits[endpoints])
        zero[endpoints] = -np.logaddexp(0., logits[endpoints])
    return (one, zero), int(endpoints.sum())


def decomposition(compressed, other, truth, y):
    c1, c0 = compressed
    o1, o0 = other
    observed = np.where(y, -c1, -c0) - np.where(y, -o1, -o0)
    when_one, when_zero = o1-c1, o0-c0
    conditional = truth*when_one + (1-truth)*when_zero
    slope = (o1-o0) - (c1-c0)
    innovation = (y-truth)*slope
    variance = truth*(1-truth)*slope**2
    discrepancy = float(np.max(np.abs(observed-conditional-innovation)))
    assert discrepancy < 1e-12
    direct_variance = truth*(when_one-conditional)**2 + (1-truth)*(when_zero-conditional)**2
    np.testing.assert_allclose(variance, direct_variance, atol=1e-13, rtol=1e-12)
    out = {}
    for period, span in PERIODS.items():
        out[period] = {k: math.fsum(x[span]) for k, x in (
            ("observed", observed), ("conditional", conditional), ("innovation", innovation), ("variance", variance))}
        s = out[period]
        assert abs(s["observed"] - s["conditional"] - s["innovation"]) < 1e-9
    for metric in out["all"]:
        assert math.isclose(out["all"][metric], out["pre"][metric]+out["post"][metric],
                            rel_tol=1e-12, abs_tol=1e-9)
    return out, discrepancy


def summaries(rows):
    stats = {}
    for other in OTHERS:
        stats[other] = {}
        for period in PERIODS:
            traces = [r["contrasts"][other][period] for r in rows]
            scores = {k: [x[k] for x in traces] for k in traces[0]}
            result = {f"mean_{k}": statistics.mean(values) for k, values in scores.items()}
            result["conditional_seed_se"] = statistics.stdev(scores["conditional"])/math.sqrt(len(rows))
            result["outcome_noise_scale_of_mean"] = math.sqrt(math.fsum(scores["variance"]))/len(rows)
            for kind in ("conditional", "observed"):
                ds = scores[kind]
                result[f"{kind}_wins_ties_losses"] = [
                    sum(v < -1e-8 for v in ds), sum(abs(v) <= 1e-8 for v in ds), sum(v > 1e-8 for v in ds)]
            stats[other][period] = result
    return stats


def write_report(output):
    lines = [
        "# Conditional forecast quality and realized label noise",
        "",
        "The observed log-loss difference on each seed is the sum of the conditional difference and the realized "
        "label residual. The conditional difference averages over the two outcomes of just this forecast under "
        "the registered generator. Both learners keep the histories they actually experienced.",
        "",
        "Entries are means in nats per 12,288-forecast stream across 24 seeds. Negative values favor compressed "
        "nomination. The seed SE measures variation in conditional differences across seed histories. The outcome-noise "
        "column is the square root of summed predictable residual variance divided by 24. [Protocol](innovation_protocol.md)",
        "",
        "| Law | Comparator | Observed | Conditional | Label residual | Conditional seed SE | Outcome-noise scale | Conditional wins / ties / losses |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    names = {"parity18": "One pair +1.8", "parity075": "One pair +0.75",
             "two_edges": "Two pairs +1.2, −1.2", "linear18": "Linear +1.8", "stationary": "Stationary"}
    for law in LAWS:
        for other in OTHERS:
            s = output["laws"][law]["summary"][other]["all"]
            wtl = " / ".join(str(n) for n in s["conditional_wins_ties_losses"])
            lines.append(f"| {names[law]} | {other} | {s['mean_observed']:+.3f} | {s['mean_conditional']:+.3f} | "
                         f"{s['mean_innovation']:+.3f} | {s['conditional_seed_se']:.3f} | "
                         f"{s['outcome_noise_scale_of_mean']:.3f} | {wtl} |")
    v = output["validation"]
    lines.extend(["", f"The probability and input checks covered {v['scored_visits']:,} deployment visits and "
                  f"{v['paired_forecast_comparisons']:,} paired forecasts. The largest per-visit discrepancy in the "
                  f"decomposition was {v['max_abs_point_identity_discrepancy']:.2g} nat. The largest discrepancy "
                  f"against a published seed-period loss contrast was {v['max_abs_registered_period_contrast_discrepancy']:.2g} "
                  f"nat. The compared forecasts contained {v['probability_endpoints']} rounded endpoints. "
                  "Pre- and post-onset totals, individual seed residuals and variances are included in the "
                  "[numerical results](innovation_results.json).", "",
                  "Earlier labels influenced subsequent forecasts and decisions, so part of their effect enters the "
                  "conditional differences on later visits. The residual describes only the new outcome at the time it was "
                  "observed. [Independent calculation](innovation_score.py)", ""])
    (HERE / "innovation_report.md").write_text("\n".join(lines))


def main():
    assert sha(HERE / "innovation_protocol.md") == PROTOCOL_SHA
    manifest, meta, paths = released()
    groups = meta["conditions"] if "conditions" in meta else meta["laws"]
    policies, search = meta["policies"], meta["search_policies"]
    output = {"protocol_sha256": PROTOCOL_SHA, "controlled_sha256": sha(manifest), "laws": {}}
    common = {}
    endpoints, max_error, report_error = 0, 0., 0.
    for law, path in paths.items():
        records = groups[law]["seeds"]
        assert [r["seed"] for r in records] == list(SEEDS)
        summaries_in = []
        with np.load(path, allow_pickle=False) as ledger:
            for seed, r in zip(SEEDS, records, strict=True):
                prefix = f"seed_{seed}_"
                bases, masks, labels, p, eta = (ledger[prefix + name] for name in
                    ("bases", "feature_masks", "labels", "probabilities", "parent_logits"))
                assert p.shape == (len(policies), T) and eta.shape == (len(search), T)
                truth, covariate_digests = input_truth(law, seed, r, bases, masks, labels)
                terms, prefix_digests = {}, []
                for arm in ("compressed", *OTHERS):
                    probs = p[policies.index(arm)]
                    assert digest(probs.astype(">f8").tobytes()) == r["policies"][arm]["forecast_sha256"]
                    prefix_digests.append(digest(probs[:PRE].astype(">f8").tobytes()))
                    terms[arm], count = log_terms(probs, eta[search.index(arm)] if arm in search else None)
                    endpoints += count
                receipt = (covariate_digests, prefix_digests, digest(truth[:PRE].astype(">f8").tobytes()))
                if seed in common:
                    assert common[seed] == receipt
                else:
                    common[seed] = receipt
                contrasts = {}
                for other in OTHERS:
                    s, e = decomposition(terms["compressed"], terms[other], truth, labels[WARM:])
                    max_error = max(max_error, e)
                    for period, vals in s.items():
                        compare = r["contrasts"][f"compressed_minus_{other}"]["loss"][period]
                        report_error = max(report_error, abs(vals["observed"] - compare))
                    contrasts[other] = s
                summaries_in.append({"seed": seed, "contrasts": contrasts})
        output["laws"][law] = {"ledger_sha256": sha(path), "seeds": summaries_in, "summary": summaries(summaries_in)}
    assert report_error < 1e-8 and set(common) == set(SEEDS)
    output["validation"] = dict(scored_visits=5*24*T, paired_forecast_comparisons=5*24*T*len(OTHERS),
        probability_endpoints=endpoints, max_abs_point_identity_discrepancy=max_error,
        max_abs_registered_period_contrast_discrepancy=report_error)
    (HERE / "innovation_results.json").write_text(json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n")
    write_report(output)


if __name__ == "__main__":
    main()

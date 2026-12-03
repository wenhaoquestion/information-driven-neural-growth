"""Verify the independent four-bit head against frozen R7 ledgers and summarize paired losses."""
import hashlib
import json
import math
from pathlib import Path
import statistics

import numpy as np

HERE = Path(__file__).resolve().parent
PROTO = HERE.parent / "prototype"
WARM, N = 384, 16384
REGIMES = ("lasting", "recurring", "stationary")


def input_hash(base, packed, labels):
    # Encode base binary64 big-endian, the sixteen original bit values in ID order and label.
    bits = (np.asarray(packed, dtype=np.uint16)[:, None] >> np.arange(16, dtype=np.uint16)) & 1
    output = np.empty((len(base), 25), dtype=np.uint8)
    output[:, :8] = np.asarray(base, dtype=">f8").view(np.uint8).reshape(-1, 8)
    output[:, 8:24] = bits
    output[:, 24] = labels
    return hashlib.sha256(output.tobytes()).hexdigest()


def stats(xs):
    mean = statistics.mean(xs)
    se = statistics.stdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else None
    return {"n": len(xs), "mean": mean, "mean_per_1000": 1000 * mean / N,
            "mc95": [mean - 1.96*se, mean + 1.96*se] if se is not None else None,
            "bank_wins_ties_losses": [sum(v < -1e-8 for v in xs), sum(abs(v) <= 1e-8 for v in xs),
                                      sum(v > 1e-8 for v in xs)]}


def losses(probabilities, labels):
    if not np.all((probabilities > 0) & (probabilities < 1)):
        raise AssertionError("issued probability outside the open unit interval")
    return np.where(labels, -np.log(probabilities), -np.log1p(-probabilities))


def independent_subset(q, packed, y):
    # Compute conditional information as the regularized weighted projection residual.
    from scipy.optimize import minimize
    z = 2.0 * ((packed[:, None] >> np.arange(16, dtype=np.uint16)) & 1) - 1
    x = np.ones((len(y), 1))
    offset = np.log(q / (1-q))
    selected = []
    for _ in range(4):
        def objective(w):
            eta = offset + x @ w
            p = 1 / (1 + np.exp(-eta))
            return np.sum(np.logaddexp(0, eta) - y*eta) + .5*(w @ w), x.T @ (p-y) + w
        solution = minimize(objective, np.zeros(x.shape[1]), jac=True, method="BFGS", tol=1e-9)
        assert np.max(np.abs(solution.jac)) < 1e-5
        p = 1 / (1 + np.exp(-offset - x @ solution.x))
        weight = p * (1-p)
        project = np.linalg.solve((x.T*weight) @ x + np.eye(x.shape[1]), (x.T*weight) @ z)
        info = 1 + np.sum(weight[:,None] * (z-x@project)**2, axis=0) + np.sum(project**2, axis=0)
        values = np.round(((y-p) @ z)**2 / info, 12)
        values[selected] = -np.inf
        j = int(np.argmax(values))
        selected.append(j)
        x = np.column_stack((x, z[:,j]))
    return selected


def independent_curve(qs, masks, ys, ids, issued):
    z = (2 * ((masks[:,None] >> np.asarray(ids, dtype=np.uint16)) & 1).astype(int) - 1).tolist()
    w = [0.] * 5
    acc = 1.
    largest = 0.
    for i, (q, signs, y) in enumerate(zip(qs.tolist(), z, ys.tolist(), strict=True)):
        x = (1, *signs)
        logit = math.log(q / (1-q)) + math.fsum(a*b for a,b in zip(w,x))
        p = 1 / (1 + math.exp(-logit))
        if i >= WARM:
            largest = max(largest, abs(p - issued[i-WARM]))
        grad = y - p
        acc += grad**2
        step = .2 * grad / math.sqrt(acc)
        w = [a + step*b for a,b in zip(w,x)]
    assert largest < 2e-13, largest
    return float(largest)


def main():
    local = json.loads((HERE / "additive_results.json").read_text())["seeds"]
    control = {d["seed"]: d for d in local}
    receipt = json.loads((PROTO / "results.json").read_text())
    modes = receipt["policies"]
    public_lock = PROTO / "freeze.json"
    assert hashlib.sha256(public_lock.read_bytes()).hexdigest() == receipt["freeze_sha256"]
    project = HERE.parents[3]
    for path, expected in json.loads(public_lock.read_text())["sha256"].items():
        assert hashlib.sha256((project / path).read_bytes()).hexdigest() == expected, path
    own_lock = json.loads((HERE / "additive_lock.json").read_text())
    for path, value in own_lock["sha256"].items():
        assert hashlib.sha256((HERE.parent / path).read_bytes()).hexdigest() == value, path
    output = {"official_freeze_sha256": receipt["freeze_sha256"], "regimes": {}, "paired_seed_losses": {}}
    largest_discrepancy = 0.
    for regime in REGIMES:
        path = PROTO / (regime + "_ledger.npz")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt["ledgers"][path.name]
        rows = receipt["conditions"][regime]["seeds"]
        assert [r["seed"] for r in rows] == list(range(90700, 90732))
        deltas = []
        means = {m: [] for m in ("additive", "dense_share", "square_share")}
        with np.load(path) as ledger:
            for row in rows:
                seed = row["seed"]
                ref = control[seed]
                metric = ref["conditions"][regime]
                pfx = "seed_" + str(seed) + "_"
                base, bits, labels = (ledger[pfx+k] for k in ("bases", "feature_masks", "labels"))
                assert input_hash(base, bits, labels) == metric["input_sha256"] == row["input_sha256"]
                assert input_hash(base[:WARM], bits[:WARM], labels[:WARM]) == ref["warm_sha256"] == row["warm_sha256"]
                assert [row["anchor"], *row["A_B_C_D"]] == ref["warm_A_B_C_D"]
                arm = row["policies"]["additive"]
                assert arm["initial_served"] == arm["final_served"] == ref["selected"]
                if regime == "lasting":
                    assert independent_subset(base[:WARM], bits[:WARM], labels[:WARM]) == ref["selected"]
                all_probs = ledger[pfx+"probabilities"]
                issued = all_probs[modes.index("additive")]
                digest = hashlib.sha256(issued.astype(">f8").tobytes()).hexdigest()
                assert digest == metric["forecast_sha256"] == arm["forecast_sha256"]
                largest_discrepancy = max(largest_discrepancy, independent_curve(base, bits, labels, ref["selected"], issued))
                y = labels[WARM:]
                reference_loss = losses(issued, y)
                cumulative = math.fsum(reference_loss)
                assert abs(cumulative - metric["loss_nats"]) < 1e-9
                means["additive"].append(cumulative)
                differences = {}
                for model in ("dense_share", "square_share"):
                    ll = losses(all_probs[modes.index(model)], y)
                    assert abs(math.fsum(ll)-row["policies"][model]["loss_nats"]) < 1e-8
                    differences[model] = math.fsum(ll - reference_loss)
                    means[model].append(math.fsum(ll))
                deltas.append({"seed": seed, "A_selected": ref["warm_A_B_C_D"][1] in ref["selected"],
                               "warm_anchor_selected": ref["warm_A_B_C_D"][0] in ref["selected"], **differences})
        output["regimes"][regime] = {"mean_total_losses": {m: statistics.mean(v) for m, v in means.items()},
                                      "bank_minus_additive": {m: stats([r[m] for r in deltas])
                                                               for m in ("dense_share", "square_share")}}
        if regime == "lasting":
            for flag in (False, True):
                group = [r for r in deltas if r["A_selected"] == flag]
                output["regimes"][regime]["A_initially_selected_" + str(flag).lower()] = {
                    m: stats([r[m] for r in group]) for m in ("dense_share", "square_share")}
        output["paired_seed_losses"][regime] = deltas
    output["all_seed_regimes"] = len(local) * len(REGIMES)
    output["verified_scored_probabilities"] = len(local) * len(REGIMES) * N
    output["independent_selection_warm_seeds_verified"] = len(local)
    output["independent_update_max_absolute_probability_discrepancy"] = largest_discrepancy
    output["warm_anchor_selected_count"] = sum(r["warm_A_B_C_D"][0] in r["selected"] for r in local)
    output["A_selected_count"] = sum(r["warm_A_B_C_D"][1] in r["selected"] for r in local)
    (HERE / "additive_verification.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k:v for k,v in output.items() if k != "paired_seed_losses"}, indent=2))


if __name__ == "__main__":
    main()

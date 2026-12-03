"""Verify the 64 paired records and summarize exact-population risks across seeds."""
import argparse
import csv
import json
from math import log, sqrt
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
CHECKS = (512, 4096, 32768)


def wilson(successes, n):
    z = 1.959963984540054
    p = successes / n
    center = (p + z**2 / (2*n)) / (1 + z**2/n)
    radius = z * sqrt(p*(1-p)/n + z**2/(4*n*n)) / (1+z**2/n)
    return [max(0, center-radius), min(1, center+radius)]


def paired(a, b):
    diffs = [x-y for x, y in zip(a, b, strict=True)]
    return {"mean_first_minus_second": mean(diffs), "mc_se_over_seeds": stdev(diffs)/sqrt(len(diffs)),
            "first_lower": sum(x < 0 for x in diffs), "equal": sum(x == 0 for x in diffs)}


def summarize(rows):
    n = len(rows)
    assert n == 32 and sorted(int(r["seed"]) for r in rows) == list(range(32))
    def values(column):
        return [float(row[column]) for row in rows]
    result = {}
    for key in rows[0]:
        if "risk" in key and rows[0][key]:
            result[key] = mean(values(key))
    for method in ("spectral", "random"):
        num = lambda suffix: values(f"{method}_{suffix}")
        gains = num("gain")
        result[method] = stats = {"improve": sum(g > 0 for g in gains), "mean_gain": mean(gains),
                                  "mean_audit_labels": mean(num("labels_used")), "checkpoints": {}}
        for n_label in CHECKS:
            approved = num(f"approved_{n_label}")
            positive = num(f"positive_mean_{n_label}")
            count = int(sum(approved))
            stats["checkpoints"][n_label] = {
                "cumulative_approved": count, "wilson_95": wilson(count, n),
                "approved_improving": sum(g > 0 and a == 1 for g, a in zip(gains, approved)),
                "approved_harmful": sum(g < 0 and a == 1 for g, a in zip(gains, approved)),
                "positive_at_checkpoint": int(sum(positive)),
                "positive_but_harmful": sum(g < 0 and a == 1 for g, a in zip(gains, positive))}
        for row in rows:
            first = next((c for c in CHECKS if float(row[f"{method}_log_e_{c}"]) >= log(20)), 0)
            assert first == int(row[f"{method}_first_approval"])
            assert all(int(row[f"{method}_approved_{c}"]) == int(0 < first <= c) for c in CHECKS)
            assert int(row[f"{method}_labels_used"]) == (first or CHECKS[-1])
            source = f"{method}_risk" if first else "parent_risk"
            assert float(row[source]) == float(row[f"{method}_gated_risk"])
        stats["parent_vs_fullsplit"] = paired(values("parent_risk"), values(f"{method}_risk"))
    result["paired"] = comps = {}
    for other in ("random_risk", "fixed_fit_risk", "fixed_all_risk"):
        if rows[0][other]:
            comps["spectral_gated_minus_" + other] = paired(values("spectral_gated_risk"), values(other))
    comps["spectral_minus_random"] = paired(values("spectral_risk"), values("random_risk"))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    with (args.out / "per_seed.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 64
    results = {world: summarize([r for r in rows if r["world"] == world]) for world in ("oracle", "capacity")}
    (args.out / "summary.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()

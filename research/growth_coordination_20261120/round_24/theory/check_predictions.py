"""Score every prospectively stated sign and record controls with the frozen endpoints."""

import csv
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
SEEDS = tuple(range(92400, 92424))
LAWS = (("interaction", 2), ("interaction", 1), ("main_effect", 2), ("stationary", 2))


def read_controlled():
    rows = {}
    with (ROUND / "prototype/results/seed_scores.csv").open(newline="") as src:
        for row in csv.DictReader(src):
            if row["frame"] == "held":
                key = (
                    row["law"],
                    int(row["delay"]),
                    row["window"],
                    row["policy"],
                    int(row["seed"]),
                )
                assert key not in rows
                rows[key] = row
    return rows


def compare(rows, law, lag, window, arm):
    comparator = [rows[law, lag, window, arm, k] for k in SEEDS]
    direct = [rows[law, lag, window, "direct", k] for k in SEEDS]
    assert all(int(a["n"]) == int(b["n"]) for a, b in zip(comparator, direct))
    n = sum(int(row["n"]) for row in direct)
    result = {}
    for key in ("a_loss", "expected_a_loss", "zero_loss", "one_loss"):
        gain = [float(a[key]) - float(b[key]) for a, b in zip(comparator, direct)]
        estimate = mean(gain)
        halfwidth = 1.96 * stdev(gain) / sqrt(len(gain))
        result[key] = dict(
            mean=estimate,
            lower=estimate - halfwidth,
            upper=estimate + halfwidth,
            wins=sum(g > 1e-8 for g in gain),
            ties=sum(abs(g) <= 1e-8 for g in gain),
            nats_per_held=sum(gain) / n,
        )
    assert (
        abs(
            result["a_loss"]["mean"]
            - result["zero_loss"]["mean"]
            - result["one_loss"]["mean"]
        )
        < 1e-10
    )
    return dict(
        total_held=n,
        mean_absolute_held_loss=mean(float(a["a_loss"]) for a in comparator),
        **result,
    )


def field_scores():
    out = {}
    for site, n in (("fremont", 4775), ("thomas", 4125)):
        src = json.loads((ROUND / "evaluation" / site / "results.json").read_bytes())
        for clock in ("delayed", "prompt"):
            arms = src["scenarios"]["permanent"]["clocks"][clock]["all"]["arms"]
            direct = arms["direct"]["a"]["withheld"]
            assert sum(c["n"] for c in direct["by_class"].values()) == n
            scores = {}
            for arm, data in arms.items():
                base = data["a"]["withheld"]
                score = base["observed_nats"] - direct["observed_nats"]
                scores[arm] = dict(
                    absolute=base["observed_nats"], gain=score, per_held=score / n
                )
            out[site + "_" + clock] = dict(n=n, arms=scores)
    return out


def main():
    lock = json.loads((HERE / "predictions_lock.json").read_bytes())
    assert (
        hashlib.sha256((HERE / lock["file"]).read_bytes()).hexdigest() == lock["sha256"]
    )
    assert (
        hashlib.sha256((ROUND / "BRIEF.md").read_bytes()).hexdigest()
        == lock["brief_sha256"]
    )
    service = json.loads((HERE / "service_results.json").read_bytes())
    rows = read_controlled()
    controlled = {}
    for law, lag in LAWS:
        stem = f"{law}_d{lag}"
        modes = service[stem]["full"]["held_comparisons"]
        group = {}
        for win in ("full", "stable", "early_changed", "post_early", "changed"):
            targets = modes if win == "full" else ("direct", "staged", "fixed_pair")
            group[win] = {arm: compare(rows, law, lag, win, arm) for arm in targets}
            for arm, rec in group[win].items():
                dep = service[stem][win]["held_comparisons"][arm]
                assert abs(rec["a_loss"]["mean"] - dep["observed"]) < 1e-10
                assert abs(rec["expected_a_loss"]["mean"] - dep["expected"]) < 1e-10
                assert rec["total_held"] == dep["total_held"]
        controlled[stem] = group
    field = field_scores()
    a = controlled["interaction_d2"]["full"]
    b = controlled["interaction_d2"]["early_changed"]
    counts = {
        arm: service["interaction_d2"]["changed"][arm]["ever_designated_pair"]
        for arm in ("staged", "direct")
    }
    normalized_field = field["fremont_delayed"]["arms"]["staged"]["per_held"]
    normalized_control = a["staged"]["a_loss"]["nats_per_held"]
    tests = {
        "1a_delayed_observed_staged_minus_direct_positive": a["staged"]["a_loss"][
            "mean"
        ]
        > 0,
        "1b_delayed_known_law_staged_minus_direct_positive": a["staged"][
            "expected_a_loss"
        ]["mean"]
        > 0,
        "2a_full_immediate_pair_minus_direct_positive": a["fixed_pair"]["a_loss"][
            "mean"
        ]
        > 0,
        "2b_early_immediate_pair_minus_direct_negative": b["fixed_pair"]["a_loss"][
            "mean"
        ]
        < 0,
        "3_direct_more_ever_postchange_designated_pair": counts["direct"]
        > counts["staged"],
        "4a_bare_bank_minus_direct_positive": a["bank"]["a_loss"]["mean"] > 0,
        "4b_global_minus_direct_positive": a["global"]["a_loss"]["mean"] > 0,
        "4c_stationary_staged_gain_below_interaction": controlled["stationary_d2"][
            "full"
        ]["staged"]["a_loss"]["mean"]
        < a["staged"]["a_loss"]["mean"],
        "4d_main_staged_gain_below_interaction": controlled["main_effect_d2"]["full"][
            "staged"
        ]["a_loss"]["mean"]
        < a["staged"]["a_loss"]["mean"],
        "5a_fremont_delayed_immediate_pair_minus_direct_positive": field[
            "fremont_delayed"
        ]["arms"]["fixed_pair"]["gain"]
        > 0,
        "5b_fremont_absolute_staged_gain_per_target_below_controlled": abs(
            normalized_field
        )
        < abs(normalized_control),
    }
    print(
        json.dumps(
            dict(
                prospective_sha256=lock["sha256"],
                tests=tests,
                controlled_postchange_designated_pair_seeds=counts,
                controlled=controlled,
                field=field,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()

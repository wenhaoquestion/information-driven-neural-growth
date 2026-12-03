"""Reconcile the signed predictions with controlled issue prices and published field score tables."""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def field_scores():
    results = {}
    for site in ("broadway", "fremont"):
        with (
            HERE.parent / "evaluation" / site / "domain_comparisons.csv"
        ).open() as src:
            for r in csv.DictReader(src):
                if (
                    r["level"] != "all"
                    or r["period"] != "full"
                    or r["candidate"] != "domain_direct"
                ):
                    continue
                key = f"{site}_{r['clock']}"
                group = results.setdefault(key, {})
                n = int(r["valid"])
                gain = float(r["observed_nats"]) if n else None
                if n:
                    assert (
                        abs(
                            float(r["comparator_raw_nats"])
                            - float(r["candidate_raw_nats"])
                            - gain
                        )
                        < 1e-6
                    )
                group[r["comparator"]] = dict(
                    n=n,
                    held_gain=gain,
                    gain_per_measured=gain / n if n else None,
                    full_completion=[float(r["lower_nats"]), float(r["upper_nats"])],
                    direct_hits_gain=float(r["a_observed_hit_gain"])
                    if r["a_observed_hit_gain"]
                    else None,
                )
        assert all(f"{site}_{clock}" in results for clock in ("delayed", "prompt"))
    return results


def main():
    lock = json.loads((HERE / "predictions_lock.json").read_bytes())
    assert (
        hashlib.sha256((HERE / lock["file"]).read_bytes()).hexdigest() == lock["sha256"]
    )
    assert (
        hashlib.sha256((HERE.parent / "BRIEF.md").read_bytes()).hexdigest()
        == lock["brief_sha256"]
    )
    sc = json.loads((HERE / "service_results.json").read_bytes())
    field = field_scores()
    full = sc["band_d2"]["full"]
    early = sc["band_d2"]["early_changed"]
    comp = full["comparators"]
    primary = comp["direct"]["held"]
    early_c = early["comparators"]
    norm = 24 * primary["mean"] / full["projections"]["held"]["total"]
    controls = [
        sc[x]["full"]["comparators"]["direct"]["held"]["mean"]
        for x in ("threshold_d2", "stationary_d2")
    ]
    by = field["broadway_delayed"]["direct"]
    fr = field["fremont_delayed"]["domain_fixed_pair"]
    observed = primary["mean"]
    informed = comp["domain_pair"]["held"]["mean"] - comp["band"]["held"]["mean"]
    checks = {
        "1a_delayed_positive_observed": observed > 0,
        "1b_delayed_positive_known_law": comp["direct"]["known"]["mean"] > 0,
        "1c_at_least_18_wins": primary["wins"] >= 18,
        "2_at_least_18_serve_designated_pair_early": early["seeds_served_band"] >= 18,
        "3a_immediate_aware_pair_minus_direct_full_positive": comp["domain_pair"][
            "held"
        ]["mean"]
        > 0,
        "3b_immediate_aware_pair_minus_direct_early_negative": early_c["domain_pair"][
            "held"
        ]["mean"]
        < 0,
        "4_informed_immediate_band_beats_aware_immediate_exhaustive": informed > 0,
        "5a_threshold_below_band": controls[0] < observed,
        "5b_stationary_below_band": controls[1] < observed,
        "5c_stationary_within_one_nat": abs(controls[1]) < 1,
        "6a_measured_broadway_nonpositive": by["held_gain"] <= 0 if by["n"] else None,
        "6b_broadway_smaller_absolute_per_target": abs(by["gain_per_measured"]) < norm
        if by["n"]
        else None,
        "7_historical_fremont_aware_direct_beats_immediate_pair": fr["held_gain"] > 0
        if fr["n"]
        else None,
    }
    print(
        json.dumps(
            dict(
                prospective_sha256=lock["sha256"],
                checks=checks,
                delayed_band_primary_per_held=norm,
                early_served_seed_count=early["seeds_served_band"],
                immediate_exhaustive_minus_informed_band=informed,
                threshold_stationary_means=controls,
                field=field,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()

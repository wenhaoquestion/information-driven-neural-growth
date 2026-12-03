"""Reconcile the prediction sheet with official scores and independently priced held rows."""

import csv
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCORER = HERE.parent / "prototype/results"
FIELD = HERE.parent / "evaluation"
SEEDS = tuple(range(92500, 92524))


def official_checks(data):
    checked = 0
    with gzip.open(SCORER / "seed_scores.csv.gz", "rt", newline="") as inp:
        store = {
            (r["law"], int(r["delay"]), int(r["seed"]), r["policy"], r["window"]): r
            for r in csv.DictReader(inp)
            if r["frame"] == "held"
        }
    for stem, windows in data.items():
        law, clock = stem.rsplit("_d", 1)
        clock = int(clock)
        for nm, row in windows.items():
            official_name = "post_early" if nm == "later" else nm
            for key, metric in (("observed", "a_loss"), ("known", "expected_a_loss")):
                full = row[key]
                for arm, expected in full["loss"].items():
                    absolute = sum(
                        float(store[law, clock, s, arm, official_name][metric])
                        for s in SEEDS
                    ) / len(SEEDS)
                    assert abs(absolute - expected) < 1e-8
                    checked += 1
                win = row[key]["primary_seed_gains"]
                for i, s in enumerate(SEEDS):
                    a, b = (
                        store[law, clock, s, k, official_name]
                        for k in ("uniform", "casewise")
                    )
                    assert abs(float(a[metric]) - float(b[metric]) - win[i]) < 1e-8
                    checked += 1
    return checked


def field():
    out = {}
    for site in ("broadway_2019", "broadway_2017", "fremont_2015"):
        meta = json.loads((FIELD / site / "results.json").read_bytes())
        with gzip.open(FIELD / site / "score_groups.json.gz", "rt") as inp:
            groups = json.load(inp)["scenarios"]["permanent"]["clocks"]
        for clock, summary in meta["clocks"].items():
            result = summary["primary"]
            sc = result["a"]["withheld"]
            native = int(summary["intended"])
            moved = int(result["changed_a"])
            n = int(sc["valid"])
            gain = float(sc["observed_nats"]) if n else None
            arms = groups[clock]["all"]["arms"]
            abscores = {
                arm: row["a"]["withheld"]["observed_nats"] for arm, row in arms.items()
            }
            if n:
                assert abs(abscores["uniform"] - abscores["casewise"] - gain) < 1e-8
            out[site + "_" + clock] = dict(
                n=n,
                missing=int(sc["missing"]),
                primary=gain,
                completion=[sc["lower_nats"], sc["upper_nats"]],
                intended=native,
                equal_uniform_case_fraction=(native - moved) / native,
                loss=abscores,
                hits=result["schedules"]["a"]["observed_hit_gain"],
            )
    return out


def costs():
    with gzip.open(SCORER / "resource_costs.csv.gz", "rt") as inp:
        rows = list(csv.DictReader(inp))
    out = {}
    for cohort in ("band_d2", "band_d1", "threshold_d2", "stationary_d2"):
        law, clock = cohort.rsplit("_d", 1)
        rset = [r for r in rows if r["law"] == law and r["delay"] == clock]
        group = {}
        for arm in ("uniform", "casewise", "common_hour", "common_subset"):
            ss = [r for r in rset if r["policy"] == arm]
            assert {int(r["seed"]) for r in ss} == set(SEEDS) and len(ss) == len(SEEDS)
            fields = (
                "original_bank_ns",
                "original_proposal_increment_ns",
                "transform_ns",
                "combined_standalone_ns",
            )
            assert all(
                int(r[fields[0]]) + int(r[fields[1]]) + int(r[fields[2]])
                == int(r[fields[3]])
                for r in ss
            )
            group[arm] = {
                key.replace("_ns", "_ms"): sum(int(r[key]) for r in ss) / len(ss) / 1e6
                for key in fields
            }
        out[cohort] = group
    return out


def main():
    lock = json.loads((HERE / "predictions_lock.json").read_bytes())
    assert (
        hashlib.sha256((HERE / lock["file"]).read_bytes()).hexdigest() == lock["sha256"]
    )
    assert (
        hashlib.sha256((HERE.parent / "BRIEF.md").read_bytes()).hexdigest()
        == lock["brief_sha256"]
    )
    paths = json.loads((HERE / "path_results.json").read_bytes())
    checks = official_checks(paths)
    sites = field()
    delayed = paths["band_d2"]["full"]
    d = delayed["observed"]
    e = delayed["known"]
    p = d["over_case"]["uniform"]
    pk = e["over_case"]["uniform"]
    raw = d["loss"]["bank"] - d["loss"]["domain_direct"]
    protected = d["loss"]["bank"] - d["loss"]["casewise"]
    fraction = protected / raw if raw else None
    ctrl = [
        paths[k]["full"]["observed"]["over_case"]["uniform"]["mean"]
        for k in ("threshold_d2", "stationary_d2")
    ]
    broad = sites["broadway_2019_delayed"]
    fremont = sites["fremont_2015_delayed"]
    fr = fremont["loss"]
    result = dict(
        observed_primary_positive=p["mean"] > 0,
        known_primary_positive=pk["mean"] > 0,
        primary_at_least_18_wins=p["wins"] >= 18,
        retained_observed_fraction_above_5pct_below_50pct=(0.05 < fraction < 0.5)
        if fraction is not None
        else None,
        growth_beats_bank=raw > 0,
        casewise_beats_bank=protected > 0,
        known_subset_beats_hourly=e["secondary"]["mean"] > 0,
        known_subset_increment_smaller_than_primary=e["secondary"]["mean"] < pk["mean"],
        threshold_smaller_in_absolute=abs(ctrl[0]) < abs(p["mean"]),
        stationary_smaller_in_absolute=abs(ctrl[1]) < abs(p["mean"]),
        fresh_delayed_nonpositive=broad["primary"] <= 0 if broad["n"] else None,
        fresh_at_least_90pct_uniform_equals_case=broad["equal_uniform_case_fraction"]
        >= 0.9,
        fremont_case_harms_less_than_growth=fr["casewise"] < fr["domain_direct"]
        if fremont["n"]
        else None,
        fremont_uniform_beats_case=fr["uniform"] < fr["casewise"]
        if fremont["n"]
        else None,
        past_broadway_delayed_zero=sites["broadway_2017_delayed"]["primary"] == 0,
        past_broadway_prompt_zero=sites["broadway_2017_prompt"]["primary"] == 0,
    )
    print(
        json.dumps(
            dict(
                prediction_digest=lock["sha256"],
                official_seed_and_absolute_comparisons=checks,
                controlled_timed_costs=costs(),
                tests=result,
                raw_gain=raw,
                case_gain=protected,
                fraction=fraction,
                control_mean_primaries=ctrl,
                field=sites,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()

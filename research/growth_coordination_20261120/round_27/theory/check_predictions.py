"""Compare pre-price predictions with original registered controlled and field readouts."""

import csv
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTO = HERE.parent / "prototype/results"
FIELD = HERE.parent / "evaluation"
SEEDS = range(92500, 92524)


def read(path):
    return json.loads(path.read_bytes())


def audit_scores(data):
    with gzip.open(PROTO / "seed_scores.csv.gz", "rt", newline="") as inp:
        table = {
            (
                row["law"],
                int(row["delay"]),
                int(row["seed"]),
                row["policy"],
                row["window"],
            ): row
            for row in csv.DictReader(inp)
            if row["frame"] == "held"
        }
    checked = 0
    for stem, windows in data.items():
        law, d = stem.rsplit("_d", 1)
        for window, records in windows.items():
            for frame, metric, prim in [
                ("obs_score", "a_loss", "primary_observed"),
                ("known_score", "expected_a_loss", "primary_known"),
            ]:
                estimates = records[frame]
                for arm, val in estimates.items():
                    avg = sum(
                        float(table[law, int(d), s, arm, window][metric]) for s in SEEDS
                    ) / len(SEEDS)
                    assert abs(val - avg) < 1e-8, (stem, window, arm, frame, val, avg)
                    checked += 1
                for idx, s in enumerate(SEEDS):
                    v = [
                        float(table[law, int(d), s, k, window][metric])
                        for k in ("menu", "allocator", "oracle")
                    ]
                    assert abs(v[0] - v[1] - records[prim]["seed_values"][idx]) < 1e-8
                    checked += 1
                    if frame == "known_score":
                        assert (
                            abs(
                                v[1]
                                - v[2]
                                - records["true_oracle_gain_held"]["seed_values"][idx]
                            )
                            < 1e-8
                        )
                        checked += 1
    return checked


def field():
    sites = {}
    for site in ["broadway_2019", "broadway_2017", "fremont_2015"]:
        folder = FIELD / site
        source = read(folder / "results.json")
        assert source["primary"] == "allocator_vs_menu"
        with gzip.open(folder / "score_groups.json.gz", "rt") as inp:
            groups = json.load(inp)["scenarios"]["permanent"]["clocks"]
        for clock, summary in source["clocks"].items():
            unit = groups[clock]
            primary = summary["primary"]
            sc = primary["a"]["withheld"]
            nonzero = [
                month
                for month, block in unit["months"].items()
                if block["comparisons"]["allocator_vs_menu"]["materially_changed_a"] > 0
            ]
            absolute = {
                k: rec["a"]["withheld"]["observed_nats"]
                for k, rec in unit["all"]["arms"].items()
            }
            assert (
                abs(absolute["menu"] - absolute["allocator"] - sc["observed_nats"])
                < 1e-8
            )
            sites[site + "_" + clock] = dict(
                measured=sc["valid"],
                missing=sc["missing"],
                observed=sc["observed_nats"],
                completion=[sc["lower_nats"], sc["upper_nats"]],
                months_changed_1e12=nonzero,
                changed_exact=primary["changed_a"],
                loss=absolute,
            )
    return sites


def costs():
    with gzip.open(PROTO / "resource_costs.csv.gz", "rt", newline="") as inp:
        rows = list(csv.DictReader(inp))
    out = {}
    for stem in ["band_d1", "band_d2", "threshold_d2", "stationary_d2"]:
        out[stem] = {}
        for arm in ["menu", "allocator"]:
            keep = [r for r in rows if r["stem"] == stem and r["policy"] == arm]
            assert len(keep) == 24 and {int(r["seed"]) for r in keep} == set(SEEDS)
            assert all(
                int(r["combined_standalone_wall_ns"])
                == sum(
                    int(r[k])
                    for k in [
                        "native_bank_ns",
                        "native_proposal_increment_ns",
                        "protected_increment_wall_ns",
                    ]
                )
                for r in keep
            )
            keys = [
                "scored_increment_wall_us_per_target",
                "scored_increment_cpu_us_per_target",
                "combined_all_phases_ns_per_scored_target",
            ]
            out[stem][arm] = {
                k: sum(float(r[k]) for r in keep) / len(keep) for k in keys
            }
    return out


def main():
    lock = read(HERE / "predictions_lock.json")
    for path, digest in [
        (HERE / lock["file"], lock["sha256"]),
        (HERE.parent / "BRIEF.md", lock["brief_sha256"]),
    ]:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    paths = read(HERE / "path_results.json")
    nchecked = audit_scores(paths)
    sites = field()
    d = paths["band_d2"]["full"]
    bd = sites["broadway_2019_delayed"]
    p1, p2 = d["primary_observed"], d["primary_known"]
    assert set(bd["months_changed_1e12"]) <= {
        "2020-09",
        "2020-10",
        "2020-11",
        "2020-12",
    }
    results = dict(
        band_observed_below_one=abs(p1["mean"]) < 1,
        band_known_below_one=abs(p2["mean"]) < 1,
        band_at_least_18_ties=p1["ties"] >= 18,
        band_casewise_95pct_whole_issues=d["casewise_unchanged"] >= 0.95 * d["issues"],
        oracle_better_on_held_in_expectation=d["true_oracle_gain_held"]["mean"] > 0,
        delayed_broadway_months_differ=bool(bd["months_changed_1e12"]),
        delayed_broadway_smaller_magnitude=abs(bd["observed"]) < 0.1575512,
        delayed_fremont_smaller_magnitude=abs(sites["fremont_2015_delayed"]["observed"])
        < 3.404280,
        **{
            f"earlier_broadway_{clock}_tie_and_bounds": v["observed"] == 0
            and v["completion"] == [0, 0]
            for clock in ("delayed", "prompt")
            if (v := sites["broadway_2017_" + clock])
        },
    )
    print(
        json.dumps(
            dict(
                prediction_sha256=lock["sha256"],
                checks=results,
                official_score_comparisons=nchecked,
                field=sites,
                costs=costs(),
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()

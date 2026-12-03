"""Cross-check original site scorer and switch summaries; reads six aggregate JSON files only."""

from hashlib import sha256
from math import fsum, isclose
from pathlib import Path
import json

EVAL = Path(__file__).resolve().parents[1] / "evaluation"
SITES = {
    "fremont": ("65db-xm6k", ("fremont_bridge_sb", "fremont_bridge_nb"), 2015),
    "thomas": ("t8i6-tipf", ("pedestrian_northbound", "pedestrian_southbound"), 2024),
}
ARM_ORDER = ("guarded", "unguarded", "root", "bank")
ORDERS = ("G_prefix", "U_prefix")
TOL = 1e-9
HASHES = {
    "fremont/results.json": "8030a050246e44e76adf99b5d4fc97810228937e4642dcd429ba4ffbee7881d6",
    "fremont/switches/delayed/summary.json": "d0e83d6b360bcdd5f577b7a80d226c71db1a26672d2c300d2dfcbc795ebed96b",
    "fremont/switches/prompt/summary.json": "eee5c11d4ca13e844cc5d209ad0f7f43cd6cb11667a6268ee336cb587b79ff0c",
    "thomas/results.json": "93250c0c8cb3fa01b726cedb7bd2653e8b5f2c82e1516e1d04405ceb33a60258",
    "thomas/switches/delayed/summary.json": "6a671022c72fd2f2bc3806bf281a7066d707c823b89e890e35bc50ed0124a6bb",
    "thomas/switches/prompt/summary.json": "cbf87fd9b314f04e4784714dc7dd5db0203149def9aad56aabb8b791f4f9d807",
}


def checked_input(name):
    data = (EVAL / name).read_bytes()
    assert sha256(data).hexdigest() == HASHES[name], name
    return json.loads(data)


def close(a, b):
    assert isclose(a, b, rel_tol=0, abs_tol=TOL), (a, b)


def component(entry, cls):
    return entry if cls is None else entry["by_class"][cls]


def check_switches(native, switch, clock):
    assert switch["clock"] == clock and switch["terminal_future_exposure"] == 0
    assert set(switch["orders"]) == set(ORDERS)
    deltas = {}
    for target, name in (("withheld", "held"), ("all", "all")):
        result = native["comparisons"]["guarded_vs_unguarded"]["a"][target]
        sums = {}
        order_values = {}
        for cls, suffix in (("busy", "_one"), ("quiet", "_zero"), (None, "")):
            key = name + suffix
            item = component(result, cls)
            sides = [component(native["arms"][arm]["a"][target], cls) for arm in ARM_ORDER[:2]]
            endpoint = item["additive_nats"]
            for order in ORDERS:
                data = switch["orders"][order]
                assert data["switch_count"] == 24
                entry = data["metrics"][key]
                close(entry["guarded_loss"], sides[0]["additive_nats"])
                close(entry["unguarded_loss"], sides[1]["additive_nats"])
                close(entry["unguarded_loss"] - entry["guarded_loss"], endpoint)
                close(entry["endpoint"], endpoint)
                close(fsum((entry["first3"], entry["later"])), endpoint)
                close(entry["sum"], endpoint)
                order_values[order, key] = (entry["first3"], entry["later"])
            if cls:
                assert switch["measurement_counts"][key] == item["n"]
            a, b = [order_values[order, key] for order in ORDERS]
            sums[key] = (a[0] - b[0], a[1] - b[1])
            close(fsum(sums[key]), 0)
        for horizon in range(2):
            for order in ORDERS:
                close(
                    order_values[order, name][horizon],
                    fsum(order_values[order, name + s][horizon] for s in ("_zero", "_one")),
                )
            close(sums[name][horizon], fsum(sums[name + s][horizon] for s in ("_zero", "_one")))
        deltas.update(sums)
    return deltas


def check_site(site):
    results = checked_input(f"{site}/results.json")
    resource, fields, start = SITES[site]
    assert (results["site"], results["resource_id"], tuple(results["field_ids"])) == (
        site,
        resource,
        fields,
    )
    assert set(results["scenarios"]) == {"permanent"}
    for clock, detail in results["scenarios"]["permanent"]["clocks"].items():
        months = [f"{y}-{m:02d}" for y in (start, start + 1) for m in range(1, 13)]
        assert list(detail["months"]) == months
        month_pairs = [v["comparisons"]["guarded_vs_unguarded"] for v in detail["months"].values()]
        assert all(p["a"]["withheld"]["valid"] > 0 for p in month_pairs)
        native = detail["all"]
        pair = native["comparisons"]["guarded_vs_unguarded"]
        held, every = (pair["a"][k] for k in ("withheld", "all"))
        all_arms = {arm: entry["a"]["withheld"] for arm, entry in native["arms"].items()}
        assert len(all_arms) == 9
        for a in all_arms.values():
            rank = 1 + sum(b["observed_nats"] < a["observed_nats"] for b in all_arms.values())
            assert rank == a["rank"]
        for a in (held, every):
            assert a["valid"] > 0 and a["intended"] == a["valid"] + a["missing"]
            close(a["observed_nats"], fsum(a["by_class"][k]["nats"] for k in ("quiet", "busy")))
            # Original pointwise bound aggregates the common-bit extrema.
            close(a["lower_nats"], a["upper_nats"])
            close(a["lower_nats"], a["observed_nats"])
        print(
            site,
            clock,
            "quiet/busy denominators and gains",
            [
                (v["n"], round(v["nats"], 6))
                for v in (held["by_class"]["quiet"], held["by_class"]["busy"])
            ],
            "U-G",
            round(held["observed_nats"], 6),
            "changed-A hours",
            pair["changed_a"],
        )
        print(
            "G/U/root/bank loss(rank)",
            [(round(all_arms[k]["observed_nats"], 6), all_arms[k]["rank"]) for k in ARM_ORDER],
            "withheld/all missing",
            held["missing"],
            every["missing"],
            "bounds",
            [(round(a["lower_nats"], 6), round(a["upper_nats"], 6)) for a in (held, every)],
        )
        s = checked_input(f"{site}/switches/{clock}/summary.json")
        assert s["site"] == site
        interaction = check_switches(native, s, clock)
        for order in ORDERS:
            one = s["orders"][order]
            v = one["metrics"]["held"]
            print(
                order,
                "switches/changed/changed forecasts/sign reversals",
                [
                    one[k]
                    for k in (
                        "switch_count",
                        "changed_switches",
                        "changed_forecast_visits",
                        "sign_reversals",
                    )
                ],
                "near/later",
                round(v["first3"], 6),
                round(v["later"], 6),
            )
        print(
            "G-prefix minus U-prefix near/later by held quiet/busy/either",
            [tuple(round(v, 6) for v in interaction[k]) for k in ("held_zero", "held_one", "held")],
        )
        if pair["changed_a"] == 0:
            for arm in ARM_ORDER[:2]:
                assert all_arms[arm]["observed_nats"] == all_arms["guarded"]["observed_nats"]
            assert held["observed_nats"] == 0
    assert set(results["scenarios"]["permanent"]["clocks"]) == {"prompt", "delayed"}


if __name__ == "__main__":
    for s in SITES:
        check_site(s)

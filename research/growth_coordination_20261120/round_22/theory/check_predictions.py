"""Score the sealed directional predictions using the two roles' saved assessment tables."""

import csv
import hashlib
import json
from math import isclose
from pathlib import Path

import numpy as np

from check_local_risk import SIDE, Z, expected_loss, expit, layout

HERE = Path(__file__).resolve().parent
SEEDS = tuple(range(92200, 92224))
LAWS = ("common_subgroup", "common", "persistent", "transient", "stationary")


def digest(path):
    with path.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def controlled(rows, law, window="full", delay=2):
    def column(arm, field):
        return np.array([float(rows[law, delay, window, arm, s][field]) for s in SEEDS])

    def gain(ref, cand, metric="held_a_loss"):
        return column(ref, metric) - column(cand, metric)

    u, g = "unguarded", "guarded"
    data = gain(u, g)
    held = column(g, "held_n")
    root_bank = gain("root", "bank").mean()
    busy = gain(u, g, "held_positive_loss").sum()
    quiet = gain(u, g, "held_negative_loss").sum()
    assert np.all(held == column(u, "held_n"))
    assert isclose(data.sum(), busy + quiet, abs_tol=1e-8)
    radius = 1.96 * data.std(ddof=1) / len(data) ** 0.5
    return dict(
        n=int(held.sum()),
        busy_n=int(column(g, "held_positive").sum()),
        avg=float(data.mean()),
        interval=[data.mean() - radius, data.mean() + radius],
        sum=float(data.sum()),
        busy=float(busy),
        quiet=float(quiet),
        per_valid=data.sum() / held.sum(),
        expected_avg=gain(u, g, "held_expected_a_loss").mean(),
        n_plus=int((data > 1e-8).sum()),
        n_tie=int((abs(data) <= 1e-8).sum()),
        n_minus=int((data < -1e-8).sum()),
        seed_gain=data.tolist(),
        root_minus_bank_avg=float(root_bank),
        root_minus_guarded_avg=gain("root", g).mean(),
        bank_minus_guarded_avg=gain("bank", g).mean(),
        guard_without_fallback=gain("unguarded_no_fallback", "guarded_no_fallback").mean(),
        fallback_with_guard=gain("guarded_no_fallback", g).mean(),
        fallback_without_guard=gain("unguarded_no_fallback", u).mean(),
    )


def public_data(path):
    clocks = json.loads(path.read_bytes())["scenarios"]["permanent"]["clocks"]
    result = {}
    for clock, obj in clocks.items():
        assert sorted(obj["years"]) == ["2017", "2018", "2019", "2020"]
        period = obj["all"]
        a = period["comparisons"]["guarded_vs_unguarded"]["north"]["withheld"]
        classes = a["by_class"]
        assert a["valid"] == classes["busy"]["n"] + classes["quiet"]["n"]
        assert (a["nats_per_valid"] is None) == (a["valid"] == 0)
        result[clock] = dict(
            n=a["valid"],
            intended=a["intended"],
            observed=a["observed_nats"],
            per_valid=a["nats_per_valid"],
            interval_completions=[a["lower_nats"], a["upper_nats"]],
            busy=classes["busy"]["nats"],
            quiet=classes["quiet"]["nats"],
        )
    return result


def main():
    lock = json.loads((HERE / "predictions_lock.json").read_bytes())
    assert digest(HERE / lock["file"]) == lock["sha256"]
    seeds_file = HERE.parent / "prototype/results/seed_scores.csv"
    public_file = HERE.parent / "evaluation/results.json"
    with seeds_file.open(newline="") as inp:
        rows = {}
        for r in csv.DictReader(inp):
            key = r["law"], int(r["delay"]), r["window"], r["policy"], int(r["seed"])
            assert r["scenario"] == "permanent" and key not in rows
            rows[key] = r
    assert len(rows) == 5 * 24 * 2 * 13 * 8
    full = {law: controlled(rows, law) for law in LAWS}
    phases = {
        window: controlled(rows, "common_subgroup", window)
        for window in ("stable", "phase_one", "phase_two")
    }
    primary = full["common_subgroup"]
    assert sum(v["n"] for v in phases.values()) == primary["n"]
    np.testing.assert_allclose(
        np.sum([v["seed_gain"] for v in phases.values()], axis=0), primary["seed_gain"], atol=2e-9
    )
    early, late = phases["phase_one"], phases["phase_two"]
    pub = public_data(public_file)
    p = pub["delayed"]
    direct = json.loads((HERE.parent / "checks/primary_controlled.json").read_bytes())[
        "comparisons"
    ]
    # Reports are joined by original seed. The lead priced native issue arrays independently.
    for law, summary in full.items():
        original = direct[f"{law}/delayed/unguarded/full"]["seeds"]
        assert tuple(item["seed"] for item in original) == SEEDS
        np.testing.assert_allclose(
            summary["seed_gain"], [item["gain"] for item in original], rtol=0, atol=5e-9
        )
    for window in ("phase_one", "phase_two"):
        original = direct[f"common_subgroup/delayed/unguarded/{window}"]["seeds"]
        np.testing.assert_allclose(
            phases[window]["seed_gain"], [item["gain"] for item in original], rtol=0, atol=5e-9
        )
    public_original = json.loads((HERE.parent / "checks/primary_public.json").read_bytes())
    assert p["n"] == public_original["observed_valid_readings"]
    assert p["observed"] == public_original["observed_audit_loss_gain"]
    np.testing.assert_allclose(p["interval_completions"], public_original["all_completions_gain"])
    truth = expit(Z + np.where(SIDE, 1.5, 0))
    risk = expected_loss(layout(0.5, 0.5, (0, 1.5)), truth)
    oracle_gap = (risk[0] - risk[2]) / 64 * late["n"] / 24
    verdicts = {
        "pure common positive": full["common"]["avg"] > 0,
        "persistent below pure common": full["persistent"]["avg"] < full["common"]["avg"],
        "primary positive": primary["avg"] > 0,
        "primary +1 phase positive": early["avg"] > 0,
        "primary later phase smaller per valid": late["per_valid"] < early["per_valid"],
        "primary magnitude below oracle X vs population grid-root capacity": abs(primary["avg"])
        < oracle_gap,
        "primary magnitude below deployed bank benefit over deployed root": abs(primary["avg"])
        < primary["root_minus_bank_avg"],
        "public magnitude per valid below primary": None
        if p["n"] == 0
        else abs(p["per_valid"]) < abs(primary["per_valid"]),
    }
    result = dict(
        prediction_sha256=lock["sha256"],
        input_sha256={
            str(x.relative_to(HERE.parent)): digest(x) for x in (seeds_file, public_file)
        },
        verdicts={k: bool(v) if v is not None else None for k, v in verdicts.items()},
        oracle_grid_gap_mean=oracle_gap,
        delayed=full,
        phases=phases,
        prompt_primary=controlled(rows, "common_subgroup", delay=1),
        public=pub,
    )
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

"""Replay row-specific exposure at the exact worst-case charge of each original scalar issue."""
import argparse
import csv
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np

from row_allocation import optimal_rows, row_charges


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
SCHEDULE_FILE = PROJECT / "round_17/evaluation/outcomes.py"
spec = importlib.util.spec_from_file_location("public_schedule", SCHEDULE_FILE)
schedule = importlib.util.module_from_spec(spec)
spec.loader.exec_module(schedule)


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def compare(rows, reference, proposal, scalar):
    limit = math.fsum(row_charges(reference, scalar))
    started = perf_counter()
    fitted, theta = optimal_rows(reference, proposal, limit)
    elapsed = perf_counter() - started
    charge = math.fsum(row_charges(reference, fitted))
    assert charge <= limit and limit - charge < 1e-8
    # L(row-specific) minus L(original scalar), at a shared binary outcome.
    d1 = np.log(scalar) - np.log(fitted)
    d0 = np.log1p(-scalar) - np.log1p(-fitted)
    expected_proposal = math.fsum(proposal*d1 + (1.-proposal)*d0)
    assert expected_proposal <= 1e-9
    stamps = tuple(r["timestamp"] for r in rows)
    directions = tuple(r["direction"] for r in rows)
    keys = schedule.tie_keys(stamps, directions)
    budget = len(stamps)//20
    launch = perf_counter()
    scalar_plan, fitted_plan = [set(schedule.select(v, stamps, directions, keys, budget))
                                for v in (scalar, fitted)]
    plan_seconds = perf_counter() - launch
    y = np.array([int(r["y"]) if r["y"] != "" else -1 for r in rows])
    valid = y >= 0
    known = math.fsum(np.where(y[valid] == 1, d1[valid], d0[valid]))
    only_first, only_second = fitted_plan - scalar_plan, scalar_plan - fitted_plan
    def cases(selected, value):
        return sum(int(y[i] == value) for i in selected)
    hit_delta = cases(only_first, 1) - cases(only_second, 1)
    return {"issued": len(rows), "settled": int(valid.sum()), "charge_limit": limit,
            "row_charge": charge, "threshold": theta, "reference_rows": int((fitted == reference).sum()),
            "scalar_reference_rows": int((scalar == reference).sum()), "different_rows": int((fitted != scalar).sum()),
            "known_nats": known, "lower_nats": known+math.fsum(np.minimum(d1, d0)[~valid]),
            "upper_nats": known+math.fsum(np.maximum(d1, d0)[~valid]),
            "expected_nats_under_proposal": expected_proposal,
            "expected_nats_under_reference": math.fsum(reference*d1 + (1.-reference)*d0),
            "shifts": budget, "changed_shifts": len(only_first), "scalar_hits": cases(scalar_plan, 1),
            "row_hits": cases(fitted_plan, 1), "lower_hit_delta": hit_delta-cases(only_second, -1),
            "upper_hit_delta": hit_delta+cases(only_first, -1), "solver_seconds": elapsed,
            "schedule_seconds": plan_seconds, "scalar_selections": sorted(scalar_plan),
            "row_selections": sorted(fitted_plan)}


def run(edition):
    old = edition == 17
    parent = PROJECT / f"round_{edition}"
    ledger = parent / "evaluation/panels.csv.gz"
    seal = parent / "evaluation/execution_receipt.json"
    checksum = digest(ledger)
    assert json.loads(seal.read_text())["sha256"]["panels.csv.gz"] == checksum
    inputs = {ledger.name: checksum, seal.name: digest(seal)}
    scalar_meta = {}
    if old:
        path = parent / "checks/protected_mix.json"
        inputs[path.name] = digest(path)
        for clock, span in json.loads(path.read_text())["clocks"].items():
            scalar_meta.update({(clock, m["month"]): m for m in span["months"]})
    months = {}
    with gzip.open(ledger, "rt") as stream:
        groups = itertools.groupby((r for r in csv.DictReader(stream) if r["phase"] == "scored"),
                                   key=lambda r: (r["clock"], r["month"]))
        for (clock, month), source in groups:
            rows = list(source)
            def vector(arm):
                return np.array([float(row["p_" + arm]) for row in rows])
            r = vector("fixed_fit" if old else "reference")
            p = vector("fit8" if old else "proposal")
            if old:
                registered = scalar_meta[clock, month]
                scalar = r + float.fromhex(registered["lambda_hex"])*(p-r)
                digest_m = hashlib.sha256(scalar.astype(">f8").tobytes()).hexdigest()
                assert digest_m == registered["probability_digest"]
            else:
                scalar = vector("protect05")
            months.setdefault(clock, {})[month] = compare(rows, r, p, scalar)
    totals = {clock: {k: math.fsum(m[k] for m in items.values()) for k in next(iter(items.values()))
                      if k not in ("scalar_selections", "row_selections", "threshold")}
              for clock, items in months.items()}
    result = {"edition": edition, "inputs": inputs, "totals": totals, "months": months}
    (HERE / f"row_allocation_public_r{edition}.json").write_text(json.dumps(result, indent=2) + "\n")
    for clock, t in totals.items():
        print(clock, {k: t[k] for k in ("known_nats","lower_nats","upper_nats","expected_nats_under_proposal",
                                        "expected_nats_under_reference","changed_shifts","row_hits","scalar_hits")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", type=int, choices=[17,18])
    run(parser.parse_args().edition)

"""Reconstruct the primary loss and worst admissible prefix from original forecasts."""
from collections import defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "evaluation"
SYNTHETIC = HERE.parent / "prototype/results/replace.npz"


def issue(reference, forecast, outcome, valid):
    cost_if_busy = np.log(reference) - np.log(forecast)
    cost_if_quiet = np.log1p(-reference) - np.log1p(-forecast)
    adverse = np.maximum(cost_if_busy, cost_if_quiet)
    known = np.where(outcome, cost_if_busy, cost_if_quiet)[valid].sum()
    return float(adverse.sum()), float(known), float(known + adverse[~valid].sum())


def verify_prefix(issues, delay, budget):
    peak = 0.
    settled = 0.
    for t in range(len(issues) + delay):
        if t >= delay:
            settled += issues[t-delay][2]
        # A release removes that prior block's reservation before issuing the new forecast.
        outstanding = issues[max(0,t-delay+1):min(t+1,len(issues))]
        peak = max(peak, settled + math.fsum(it[0] for it in outstanding))
    assert peak <= budget + 1e-9
    return {"observed_loss_difference": math.fsum(it[1] for it in issues),
            "greatest_prefix_liability": peak, "budget": budget}


def controlled():
    records = defaultdict(list)
    with np.load(SYNTHETIC) as ledger:
        for seed in range(91800,91824):
            prefix = f"seed_{seed}_"
            prs = ledger[prefix+"probabilities"]
            y = ledger[prefix+"labels"][24:]
            valid = ledger[prefix+"valid"][24:].astype(bool)
            assert valid.all()
            for c, d in enumerate((2,1)):
                panel = [issue(r,m,v,mask) for r,m,v,mask in
                         zip(prs[c,4,24:],prs[c,8,24:],y,valid,strict=True)]
                records[d].append(verify_prefix(panel,d,3.2))
    return {delay: {"mean_primary": np.mean([r["observed_loss_difference"] for r in rows]),
                    "seeds_with_gain": sum(r["observed_loss_difference"] < 0 for r in rows),
                    "seeds": rows} for delay,rows in records.items()}


def historical():
    cases = defaultdict(list)
    with gzip.open(PUBLIC / "panels.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            if row["phase"] == "scored":
                cases[row["clock"], int(row["block"])].append(
                    (float(row["p_reference"]), float(row["p_protect05"]), int(row["y"]), float(row["p_quarter"])))
    report = {}
    for clock, delay in (("delayed",2),("prompt",1)):
        result, quarters = [], []
        for (c, block), rows in sorted(cases.items()):
            if c == clock:
                r, m, y, q = np.array(rows).T
                valid = np.ones(y.size,dtype=bool)
                result.append(issue(r,m,y,valid))
                quarters.append(issue(q,m,y,valid)[1])
        assert len(result) == 8
        report[clock] = verify_prefix(result,delay,74.4)
        report[clock]["protected_minus_quarter"] = math.fsum(quarters)
    return report


if __name__ == "__main__":
    inputs = {}
    for path in (SYNTHETIC, PUBLIC / "panels.csv.gz"):
        with path.open("rb") as source:
            inputs[path.name] = hashlib.file_digest(source,"sha256").hexdigest()
    results = {"inputs_sha256": inputs, "replace": controlled(), "public": historical()}
    (HERE / "primary_issues.json").write_text(json.dumps(results,indent=2)+"\n")
    print({k:v["mean_primary"] for k,v in results["replace"].items()}, results["public"])

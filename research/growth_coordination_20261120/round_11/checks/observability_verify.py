"""Independent decimal-moment check of the pooled Brier decomposition."""

import argparse
import csv
import gzip
import hashlib
import json
from decimal import Decimal, getcontext
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
D = Decimal
getcontext().prec = 45


def verify_source(path, numerical, monthly):
    # Work directly with published decimal forecast text, grouped by interval.
    bands = [D("0.2"), D("0.4"), D("0.6"), D("0.8"), D(1)]
    counts = {}
    first_four = ("prompt", "delayed", "frozen_prompt", "frozen_delayed")
    with gzip.open(path, "rt", newline="") as raw:
        reader = csv.DictReader(raw)
        names = first_four if monthly else [c for c in reader.fieldnames if c.startswith("p_")]
        for c in names:
            counts[c] = [[0, 0, D(0), D(0), D(0)] for _ in bands]
        for row in reader:
            label = row["settled_y" if monthly else "y"]
            if not label:
                continue
            y = int(label)
            for c in names:
                p = D(row[c])
                k = next((i for i, edge in enumerate(bands[:-1]) if p < edge), 4)
                cell = counts[c][k]
                cell[0] += 1
                cell[1] += y
                cell[2] += p
                cell[3] += p*p
                cell[4] += p*y
    checked = {}
    for c, cells in counts.items():
        name = c if monthly else "hourly_" + c[2:]
        estimate = numerical["policies"][name]
        n = sum(s[0] for s in cells)
        freq = D(sum(s[1] for s in cells))/n
        brier = reliability = resolution = quantized_loss = D(0)
        for i, (m, sy, sp, sp2, spy) in enumerate(cells):
            if m != estimate["bins"][i]["count"]:
                raise ValueError((name, i, "bin population"))
            if m:
                brier += (sy - 2*spy + sp2)/n
                reliability += (sy-sp)**2/(m*n)
                resolution += (sy-m*freq)**2/(m*n)
                quantized_loss += (sy - 2*(sp/m)*sy + sp**2/m)/n
        independent = {"brier": brier, "resolution": resolution, "calibration_error": reliability,
                       "uncertainty": freq*(1-freq), "within_bin_remainder": brier-quantized_loss}
        worst = max(abs(float(v)-estimate[k]) for k,v in independent.items())
        if worst > 1e-12 or n != numerical["hours"]:
            raise ValueError((name, n, worst))
        checked[name] = worst
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true")
    parser.add_argument("--monthly-only", action="store_true")
    args = parser.parse_args()
    if args.fixture:
        base = "observability_fixture"
        hp = PROJECT / "round_09/evaluation/new_source/ledgers/seattle.csv.gz"
        mp = PROJECT / "round_10/checks/calendar_panels.csv.gz"
    else:
        base = "observability"
        hp = HERE.parent / "evaluation/ledgers/seattle.csv.gz"
        mp = HERE.parent / "evaluation/monthly/calendar_panels.csv.gz"
    suffix = "_monthly" if args.monthly_only else ("" if args.fixture else "_results")
    source = HERE / (base + suffix + ".json")
    j = json.loads(source.read_text())
    checked = verify_source(mp, j["periods"]["all"], True)
    if not args.monthly_only:
        checked.update(verify_source(hp, j["periods"]["all"], False))
    receipt = {"purpose": j["purpose"], "pass": True, "period": "full window",
               "source_receipt_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
               "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "checked_policy_count": len(checked), "max_absolute_error": max(checked.values())}
    dest = HERE / (base + ("_monthly" if args.monthly_only else "") + "_verification.json")
    dest.write_text(json.dumps(receipt, indent=2) + "\n")
    print(dest.name, len(checked), receipt["max_absolute_error"])


if __name__ == "__main__":
    main()

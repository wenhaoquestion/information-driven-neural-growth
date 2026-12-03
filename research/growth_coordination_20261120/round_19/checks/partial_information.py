"""Conditional-direction Fisher information at the pinned no-edit Elliott Bay quarter q."""
import argparse
import csv
import gzip
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
sys.dont_write_bytecode = True
sys.path.insert(0, str(EVAL))
from joint_calendar import Calendar, STATES, month_index, panel
from source.issue_grid import reconstruct

MASKS = ("both_measured", "north_measured_only", "south_measured_only", "neither_measured")
RECEIPT_MASKS = ("both_valid", "north_only", "south_only", "both_missing")
BASE_FIELDS = ("hours", "ideal_pair_info", "if_observe_north_only", "if_observe_south_only",
               "complete_case_info", "one_direction_recoverable_info")


def information(q):
    if not (np.all(q > 0) and np.allclose(q.sum(axis=1), 1, rtol=0, atol=4e-16)):
        raise ValueError("expected positive four-state probability vectors")
    d = q[:,1]+q[:,2]
    s = q[:,1]/d
    k = q[:,1]*q[:,2]/d
    north, south = q[:,1]+q[:,3], q[:,2]+q[:,3]
    info_n = k*k/(north*(1-north))
    info_s = k*k/(south*(1-south))
    assert np.all((0 < info_n) & (info_n < k) & (0 < info_s) & (info_s < k))
    # Enumerate complete scores. Collapse the score mass across states that yield
    # the same observed bit, divide by their mass, and take the second moment.
    scores = np.column_stack((np.zeros(len(q)), 1-s, -s, np.zeros(len(q))))
    weighted = q*scores
    np.testing.assert_allclose(np.sum(weighted*scores,axis=1), k, rtol=8e-14, atol=1e-16)
    for bit, model in (((0,1,0,1), info_n), ((0,0,1,1), info_s)):
        result = np.zeros(len(q))
        for observed in (0,1):
            group = np.array(bit) == observed
            prob = q[:,group].sum(axis=1)
            result += weighted[:,group].sum(axis=1)**2/prob
        np.testing.assert_allclose(result, model, rtol=8e-13, atol=1e-16)
    return k, info_n, info_s


def audit_month(q, y, coverage):
    k, north, south = information(q)
    missing = y < 0
    masks = (~missing[:,0] & ~missing[:,1], ~missing[:,0] & missing[:,1],
             missing[:,0] & ~missing[:,1], missing[:,0] & missing[:,1])
    entries = {}
    for i,(name,sel) in enumerate(zip(MASKS, masks, strict=True)):
        count = int(np.count_nonzero(sel))
        assert count == coverage[RECEIPT_MASKS[i]]
        ideal = math.fsum(k[sel])
        n, s = math.fsum(north[sel]), math.fsum(south[sel])
        entries[name] = (count, ideal, n, s, ideal if i==0 else 0, n if i==1 else s if i==2 else 0)
    return entries


def total_rows(months):
    bins = defaultdict(list)
    for clock,month,entries in months:
        period = "warm_2018-2022" if month[:4] < "2023" else "scored_2023-2025"
        for name, values in entries.items():
            for scope in (month[:4], period):
                for mask in (name, "all"):
                    bins[clock,scope,mask].append(values)
    result = []
    for (clock,scope,mask),entries in sorted(bins.items()):
        numbers = dict(zip(BASE_FIELDS, (math.fsum(parts) for parts in zip(*entries,strict=True)),strict=True))
        numbers["hours"] = int(numbers["hours"])
        ideal, full, partial = (numbers[k] for k in ("ideal_pair_info","complete_case_info","one_direction_recoverable_info"))
        deficit = ideal-full
        available = full+partial
        numbers.update(info_using_available_directions=available, unavailable_after_partial=ideal-available,
                       fraction_of_ideal_with_available=(available/ideal if ideal else None),
                       fraction_of_complete_case_gap_recovered=(partial/deficit if deficit else None))
        result.append(dict(clock=clock, period=scope, mask=mask, **numbers))
    return result


def archive_compare(q, stamps, clock, rows):
    if rows is None:
        return 0.
    numerical = np.empty_like(q)
    for i,t in enumerate(stamps):
        r = next(rows)
        assert r["timestamp"] == t.isoformat() and r["clock"] == clock
        numerical[i] = [float(r["p_base_"+state]) for state in STATES]
    err = float(np.max(np.abs(q-numerical)))
    assert err < 1e-12
    return err


def analyze(archive=None):
    rows, coverage, _ = reconstruct()
    assert coverage["raw_response_sha256"] == "e0b37c4b5409eed1ac5631b8bfa83b298a5c31d214fdbaac5cfe74607da5c760"
    assert coverage["sample_sha256"] == "520979e75c2f6cfba4ceb95276095d313eecfe1b006bf4d4c9f2b64f2419909e"
    first = month_index(2018,1)
    rows = iter(rows)
    blocks, targets = [], []
    for i in range(96):
        block = panel(first+i)
        raw = []
        for t in block.stamps:
            stamp, n, s, _, _ = next(rows)
            assert stamp.isoformat() == t.isoformat()
            raw.append((-1 if n is None else n, -1 if s is None else s))
        blocks.append(block)
        targets.append(np.asarray(raw,dtype=np.int8))
    assert next(rows,None) is None
    by_month = []
    max_err = 0.
    for clock,delay in (("delayed",2),("prompt",1)):
        calendar = Calendar("base")
        for i,b in enumerate(blocks):
            if i>=delay:
                calendar.release(i-delay,targets[i-delay])
            q = calendar.issue(i,b)
            m = b.stamps[0].isoformat()[:7]
            assert np.all(q>0)
            max_err = max(max_err, archive_compare(q,b.stamps,clock,archive))
            by_month.append((clock,m,audit_month(q,targets[i],coverage["months"][m]["hours"])))
    assert archive is None or next(archive,None) is None
    return total_rows(by_month), coverage, max_err


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-panels", action="store_true",
                        help="Also compare against the original complete hash-verified forecast ledger, when published.")
    args = parser.parse_args()
    receipt_hash = None
    if args.check_panels:
        p = EVAL/"panels.csv.gz"
        expected = json.loads((EVAL/"execution_receipt.json").read_text())["sha256"][p.name]
        receipt_hash = hashlib.sha256(p.read_bytes()).hexdigest()
        assert expected==receipt_hash
        with gzip.open(p,"rt") as f:
            rows,coverage,err = analyze(csv.DictReader(f))
    else:
        rows,coverage,err = analyze()
    out = Path(__file__).with_suffix(".csv")
    with out.open("w", newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    totals = [r for r in rows if r["period"]=="scored_2023-2025"]
    data = dict(scope="No-edit model Fisher information at zero offset with the archived mask held fixed.",
                raw_sample_sha256=coverage["sample_sha256"], raw_edition_sha256=coverage["raw_response_sha256"],
                calendar_sha256=hashlib.sha256((EVAL/"joint_calendar.py").read_bytes()).hexdigest(),
                calendar_reconstructed=True, original_panel_sha256=receipt_hash,
                max_original_panel_difference=(err if args.check_panels else None),
                checked_clock_hours=2*sum(v["hours"]["intended_hours"] for v in coverage["months"].values()),
                csv_sha256=hashlib.sha256(out.read_bytes()).hexdigest(), scored=totals)
    Path(__file__).with_suffix(".json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    for r in totals:
        print(*(r[k] for k in ("clock","mask","hours","ideal_pair_info","complete_case_info","one_direction_recoverable_info")))


if __name__ == "__main__":
    main()

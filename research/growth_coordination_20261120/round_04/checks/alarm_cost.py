"""Paired high-demand alarm cost across the full normalized error-cost range."""
import argparse
import csv
import gzip
import itertools
import json
import math
from pathlib import Path

ROUND = Path(__file__).resolve().parents[1]


def score_pair(labels, candidate, reference):
    """Integrate conditional action costs exactly between adjacent model forecasts."""
    points = sorted((p, y, sign) for preds, sign in ((candidate, 1), (reference, -1))
                    for p, y in zip(preds, labels))
    fp = fn = 0  # paired differences in the two types of error
    area = 0.
    widths = dict(candidate_lower=0., candidate_higher=0., tie=0.)
    lo = 0.

    def segment(lo, hi, fp, fn):
        # D(t) = fn + (fp - fn) * t is linear on this interval.
        low_value, high_value = (fn + (fp - fn) * t for t in (lo, hi))
        ends = [lo, hi]
        if low_value * high_value < 0:
            ends.insert(1, -fn / (fp - fn))
        for a, b in zip(ends, ends[1:]):
            midpoint = fn + (fp - fn) * (a + b) / 2
            key = "candidate_lower" if midpoint < 0 else "candidate_higher" if midpoint > 0 else "tie"
            widths[key] += b - a
        return (hi - lo) * (low_value + high_value) / 2

    for hi, tied in itertools.groupby(points, key=lambda row:row[0]):
        area += segment(lo, hi, fp, fn)
        for _, y, sign in tied:
            if y:
                fn += sign
            else:
                fp -= sign
        lo = hi
    area += segment(lo, 1., fp, fn)
    assert fp == fn == 0
    brier = math.fsum((p-y)**2 - (q-y)**2 for y,p,q in zip(labels, candidate, reference))
    assert abs(2*area-brier) < 1e-7 and abs(sum(widths.values())-1) < 1e-10
    examples = {}
    for t in (.2, .5, .8):
        outcomes = []
        for predictions in (candidate, reference):
            false_alarm = sum(y == 0 and p >= t for y, p in zip(labels, predictions))
            miss = sum(y == 1 and p < t for y, p in zip(labels, predictions))
            outcomes.append(dict(false_alarms=false_alarm, misses=miss,
                                 cost=t*false_alarm+(1-t)*miss))
        examples[str(t)] = dict(candidate=outcomes[0], reference=outcomes[1],
                                cost_difference=outcomes[0]["cost"]-outcomes[1]["cost"],
                                changed_actions=sum((p>=t)!=(q>=t) for p,q in zip(candidate,reference)))
    return dict(n=len(labels), cumulative_brier_difference=brier, integrated_cost_difference=area,
                fraction_of_threshold_range=widths, illustrative_thresholds=examples)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("reference", help="forecast column name")
    parser.add_argument("candidates", nargs="+", help="forecast column names")
    args = parser.parse_args()
    with gzip.open(args.ledger, "rt") as f:
        rows = list(csv.DictReader(f))
    labels = [int(r["target"]) for r in rows]
    reference = [float(r[args.reference]) for r in rows]
    output = {arm:score_pair(labels, [float(r[arm]) for r in rows], reference)
              for arm in args.candidates}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

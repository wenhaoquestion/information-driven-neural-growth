"""Extract observed binary decisions from the published pre-label forecast ledgers."""
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {"i94": "I-94 traffic", "beijing": "Beijing PM2.5", "jc": "Jersey City trips", "air": "Italian CO"}


def compare(data, stream, result):
    path = data / "ledgers" / (stream + ".csv.gz")
    with path.open("rb") as file:
        assert hashlib.file_digest(file, "sha256").hexdigest() == result["ledger_sha256"]
    count = 0
    best = result["previous_controls"]["best_arm"]
    arms = ("main", "fixed4", "full", best)
    changes = {arm: [0, 0] for arm in arms}
    first_change = None
    with gzip.open(path, "rt", newline="") as file:
        for row in csv.DictReader(file):
            count += 1
            grow = float(row["p_grow"])
            y = int(row["y"])
            for arm in arms:
                other = float(row["p_" + arm])
                if (grow >= .5) != (other >= .5):
                    correct = (grow >= .5) == y
                    changes[arm][int(not correct)] += 1
                    if arm == "main" and first_change is None:
                        first_change = (row["timestamp"], int(row["route"]), int(row["local_visit"]), y, other, grow)
    assert count == result["n"]
    actions = result["actions_at_half"]
    def errors(arm):
        return actions[arm]["false_alarms"] + actions[arm]["misses"]
    for arm, (saved, added) in changes.items():
        assert added - saved == errors("grow") - errors(arm)
    return changes, first_change


def main():
    data = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    streams = json.loads((data / "results.json").read_bytes())["streams"]
    report = ["# What changed at a 50% alert threshold?", "",
              "An alert predicts the archive event at an issued probability of at least 0.5. A corrected decision is a case where only growth was correct. An added error is a case where only the comparator was correct. The net counts give false alarms and misses equal weight. A common threshold makes the decisions comparable within each archive. Domain-specific costs could produce a different ordering.", "",
              "| Archive | Comparison with growth | Corrected decisions | Added errors | Net extra errors |",
              "|---|---|---:|---:|---:|"]
    examples = []
    label = {"main": "Main", "fixed4": "Supervised fixed four", "full": "All 990 pairs",
             "prior_additive4": "Prior four-bit additive", "prior_dense_common_clock": "Prior dense common-clock",
             "prior_full_share": "Prior full bank with sharing"}
    for stream, name in NAMES.items():
        changes, first = compare(data, stream, streams[stream])
        for comp, (saved, added) in changes.items():
            report.append(f"| {name} | {label[comp]} | {saved:,} | {added:,} | {added-saved:+,} |")
        if first:
            stamp, route, visit, y, old, grow = first
            examples.append(f"| {name} | {stamp.replace('T', ' ')} | {route} | {visit:,} | {old:.6f} | {grow:.6f} | {y} |")
        else:
            examples.append(f"| {name} | No decision differed | — | — | — | — | — |")
    report.extend(["", "## First changed alert relative to the fitted main head", "",
                   "These are the earliest disagreements in chronological order. A small change in probability can precede the first changed alert. The two heads each continued training on every observed label.", "",
                   "| Archive | Source timestamp | Route | Route visit | Main probability | Growth probability | Observed event |",
                   "|---|---|---:|---:|---:|---:|---:|", *examples, "",
                   "The primary outcome remains cumulative log loss over every issued forecast. [Registered outcomes](PROTOCOL.md) · [Threshold selection](registration/OUTPUT_NOTES.md) · [Archive results](RESULTS.md)", ""])
    (data / "DECISIONS.md").write_text("\n".join(report))


if __name__ == "__main__":
    main()

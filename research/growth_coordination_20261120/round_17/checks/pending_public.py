"""Use original Seattle forecast vectors to score subsequent shadows against immediate refitting."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "evaluation"
COMPARISONS = (("immediate", "shadow_fit8"), ("shadow_fit8", "fit8"), ("immediate", "fit8"))


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def main():
    receipt = json.loads((PUBLIC / "execution_receipt.json").read_text())
    inputs = {name: digest(PUBLIC / name) for name in ("panels.csv.gz", "issues.jsonl.gz")}
    for name, checksum in inputs.items():
        assert receipt["sha256"][name] == checksum
    opened, settled = {}, {}
    counts = defaultdict(Counter)
    with gzip.open(PUBLIC / "issues.jsonl.gz", "rt") as reader:
        for line in reader:
            record = json.loads(line)
            clock = record["clock"]
            if record["phase"] == "scored" and record["kind"] == "issue":
                meta = record["arms"]["fit8"]
                assert meta["anchor_id"] == record["arms"]["immediate"]["anchor_id"]
                index = meta["shadow_index"]
                category = ("opening" if index == 1 else "subsequent" if index
                            else "cap_wait" if meta["pending_review_block"] is not None else "no_nominee")
                counts[clock][category] += 1
                if category == "subsequent":
                    opened[clock, record["block"]] = dict(month=record["month"], origin=meta["review_origin"],
                                                           shadow_index=index)
            release = record["release"]
            if release and release.get("fit8") and release["fit8"]["progress"]:
                progress = release["fit8"]["progress"]
                key = clock, progress["block_id"]
                assert key not in settled
                settled[key] = progress
    groups = defaultdict(lambda: defaultdict(list))
    with gzip.open(PUBLIC / "panels.csv.gz", "rt") as reader:
        for key, rows in itertools.groupby(csv.DictReader(reader), lambda r: (r["clock"], int(r["block"]))):
            if key not in opened:
                continue
            meta = opened[key]
            progress = settled[key]
            assert (meta["origin"], meta["shadow_index"]) == (progress["origin"], progress["shadow_index"])
            use = "used" if progress["used"] else "discarded"
            meta.update(disposition=use, comparisons={})
            collected = defaultdict(list)
            for row in rows:
                def probability(name):
                    return float(row[name] if name.startswith("shadow_") else row["p_" + name])
                assert float(row["shadow_inc_fit8"]) == probability("fit8")
                for a, b in COMPARISONS:
                    pa, pb = probability(a), probability(b)
                    deltas = (math.log1p(-pb) - math.log1p(-pa), math.log(pb) - math.log(pa))
                    y = row["y"]
                    known = deltas[int(y)] if y else 0.
                    collected[a + "_minus_" + b].append((1, bool(y), pa != pb, known,
                                                         known if y else min(deltas), known if y else max(deltas)))
            for comparison, differences in collected.items():
                fields = ("rows", "settled", "different", "known_nats", "lower", "upper")
                result = dict(zip(fields, map(math.fsum, zip(*differences)), strict=True))
                meta["comparisons"][comparison] = result
                for label in (use, "all"):
                    groups[key[0], label][comparison].append(result)
    summary = {clock: {"counts": dict(counts[clock]), "comparisons": {}} for clock in counts}
    for (clock, label), comparisons in groups.items():
        summary[clock]["comparisons"][label] = {
            comp: {field: math.fsum(row[field] for row in values) for field in values[0]}
            for comp, values in comparisons.items()}
    assert all(sum(c.values()) == 24 for c in counts.values())
    result = {"input_sha256": inputs, "summary": summary,
              "issues": [dict(clock=k[0], block=k[1], **v) for k, v in opened.items()]}
    (HERE / "pending_public.json").write_text(json.dumps(result, indent=2) + "\n")
    for clock, item in summary.items():
        print(clock, item["counts"], item["comparisons"].get("all", {}).get("immediate_minus_shadow_fit8"))


if __name__ == "__main__":
    main()

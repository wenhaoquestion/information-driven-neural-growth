"""Check function aliases on the accepted 2025 calendar cells, using only label availability."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path

from public_identifiability import CELLS, PAIRS, TRIPLES, dictionary


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "evaluation/source/direction_reasons.csv.gz"


def audit():
    cell_id = {c: i for i, c in enumerate(CELLS)}
    cells = defaultdict(Counter)
    counts = Counter()
    with gzip.open(SOURCE, "rt") as stream:
        for row in csv.DictReader(stream):
            stamp = datetime.fromisoformat(row["timestamp"])
            month = stamp.strftime("%Y-%m")
            assert month.startswith("2025-")
            counts[month] += 1
            if row["reason"] == "accepted":
                day = min(2, max(0, stamp.weekday() - 4))
                key = stamp.hour, day, int(row["direction"] == "south")
                cells[month][cell_id[key]] += 1
    pairs = list(dictionary(PAIRS).values())
    triples = list(dictionary(TRIPLES).values())
    out = {}
    for month in sorted(counts):
        mask = sum(1 << k for k in cells[month])
        def signature(function):
            return function[0], function[1] & mask
        pair_shapes = {signature(f) for f in pairs}
        assert mask
        out[month] = {"valid": cells[month].total(), "missing": counts[month]-cells[month].total(),
                      "cells_covered": mask.bit_count(),
                      "distinct_triples": len({signature(f) for f in triples}),
                      "triple_entries_equal_to_any_pair": sum(signature(f) in pair_shapes for f in triples)}
    with SOURCE.open("rb") as source:
        source_digest = hashlib.file_digest(source, "sha256").hexdigest()
    return {"direction_reasons_gzip_sha256": source_digest, "months": out}


if __name__ == "__main__":
    result = audit()
    (HERE / "public_support.json").write_text(json.dumps(result, indent=2) + "\n")
    print([(m, r["cells_covered"], r["distinct_triples"], r["triple_entries_equal_to_any_pair"])
           for m, r in result["months"].items()])

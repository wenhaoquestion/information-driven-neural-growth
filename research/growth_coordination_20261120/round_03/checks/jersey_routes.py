"""Apply the round-two local/global decomposition to each Jersey City backbone."""
import csv
import gzip
import json
import sys
from pathlib import Path

ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUND.parent / "round_02/checks"))
from attribution import decompose


def rows(mode):
    with gzip.open(ROUND / "evaluation/predictions.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            yield (int(row["target"]), row["cut_leaf"], float(row[f"p_{mode}_hard"]),
                   float(row["p_frozen"]), float(row[f"p_{mode}_local"]),
                   float(row[f"p_{mode}_global"]))


if __name__ == "__main__":
    results = {mode: decompose(rows(mode)) for mode in ("lifetime", "reset_once", "epoch")}
    print(json.dumps(results, indent=2))

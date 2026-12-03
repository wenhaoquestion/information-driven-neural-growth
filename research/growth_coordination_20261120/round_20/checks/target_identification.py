"""Check the existence of one common all-tie completion on the fresh public edition."""
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "evaluation" / "source"


def readings(path):
    with gzip.open(path, "rt") as stream:
        yield from csv.DictReader(stream)


def main():
    n = Counter()
    for full, masked in zip(readings(SOURCE / "assessment.csv.gz"),
                            readings(SOURCE / "feedback_masked.csv.gz"), strict=True):
        assert full["timestamp"] == masked["timestamp"]
        if full["timestamp"][:4] != "2026":
            continue
        n["intended_hours"] += 1
        assert full["south"] == masked["south"] == ""
        north = full["north"]
        assert north in ("0", "1", "")
        day = full["timestamp"][:10]
        keep = hashlib.sha256(f"R20-public-outage|{day}".encode()).digest()[0] < 160
        assert masked["north"] == (north if keep else "")
        n["known_north"] += bool(north)
        n["withheld_known_north"] += bool(north) and not keep
        n["visible_north"] += bool(masked["north"])
        n["naturally_complete"] += bool(north and full["south"])
        # This witness respects every observed bit and defeats every exclusive schedule.
        witness = (north or "0", north or "0")
        assert all(observed == "" or observed == bit
                   for observed, bit in zip((north, full["south"]), witness, strict=True))
        assert witness not in (("1", "0"), ("0", "1"))
    assert n == {"intended_hours": 5831, "known_north": 5590, "withheld_known_north": 2351,
                 "visible_north": 3239, "naturally_complete": 0}
    (HERE / "target_identification.json").write_text(json.dumps(dict(n), indent=2) + "\n")


if __name__ == "__main__":
    main()

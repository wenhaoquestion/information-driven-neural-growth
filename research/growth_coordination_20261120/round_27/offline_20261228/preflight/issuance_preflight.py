"""Verify only the Round 27 paused issuance receipt and its four opaque archives."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

# Pinned independently of the supplied directory, from prototype/PAUSE_CHECKPOINT.md.
MANIFEST_SHA256 = "3b6d30269e0a9cb09642b691c9c0acb1cbf9bb613658984c16575ab81c2fb60a"
STRATA = (("band", 2), ("band", 1), ("threshold", 2), ("stationary", 2))
SEEDS = list(range(92500, 92524))


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key in issuance.json")
    return obj


def archive_plan(raw):
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError("issuance.json SHA-256 differs from the pause checkpoint")
    receipt = json.loads(raw, object_pairs_hook=unique_keys)
    if not isinstance(receipt, dict) or receipt.get("status") != "ISSUED":
        raise ValueError("expected ISSUED status")
    if receipt.get("seeds") != SEEDS:
        raise ValueError("unexpected seed sequence")
    if receipt.get("cohort") != [dict(law=law, delay=d) for law, d in STRATA]:
        raise ValueError("unexpected cohort")

    stems = receipt.get("stems")
    if not isinstance(stems, dict) or set(stems) != {f"{law}_d{d}" for law, d in STRATA}:
        raise ValueError("expected the four registered strata")

    # Check the entire map before opening any archive. Construct every name locally.
    plan = {}
    for law, delay in STRATA:
        stem = f"{law}_d{delay}"
        name = f"{stem}_issues.npz"
        entry = stems[stem]
        if (not isinstance(entry, dict) or entry.get("law") != law
                or entry.get("delay") != delay or entry.get("file") != name):
            raise ValueError(f"unexpected registration for {stem}")
        digest = entry.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError(f"invalid SHA-256 for {name}")
        if digest in plan.values():
            raise ValueError(f"duplicate archive digest for {name}")
        plan[name] = digest
    return plan


def regular_file(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or non-regular file: {path.name}")
    return path.open("rb")


def verify(results):
    with regular_file(results / "issuance.json") as manifest:
        plan = archive_plan(manifest.read())
    for name, expected in plan.items():
        with regular_file(results / name) as archive:
            actual = hashlib.file_digest(archive, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {name}")
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="Round 27 prototype/results directory")
    args = parser.parse_args()
    try:
        plan = verify(args.results)
    except (ValueError, OSError) as exc:
        print(f"Preflight failed: {exc}", file=sys.stderr)
        return 1
    print(f"{MANIFEST_SHA256}  issuance.json")
    for name, digest in plan.items():
        print(f"{digest}  {name}")
    print(f"Verified {len(plan)} archives. Receipt declares {len(SEEDS) * len(plan)} streams.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

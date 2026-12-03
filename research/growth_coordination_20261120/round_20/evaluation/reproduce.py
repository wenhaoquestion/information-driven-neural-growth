"""Rebuild one clean public issue path per scenario and compare independent-run artifacts."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from make_report import audit, choices, export

HERE = Path(__file__).resolve().parent
OUTCOME_FILES = ("results.json", "schedule.csv.gz", "schedule_ties.csv.gz", "bounds_witness.csv.gz")
EXPORT_FILES = (
    "availability_directions.csv", "availability_patterns.csv", "coarsened_scores.csv",
    "coarsened_strata.csv", "coverage.csv", "directional_marginals.csv", "directional_shift_contrasts.csv",
    "score_contrasts.csv", "scores.csv", "shift_attribution.csv", "shift_choices.csv.gz",
    "shift_contrasts.csv", "shift_coverage.csv", "telemetry.csv", "FINDINGS.md",
)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def compare(directory):
    original = read(HERE / "execution_receipt.json")
    repeated = read(directory / "execution_receipt.json")
    for field in ("status", "deterministic", "implementation_lock_sha256", "protocol_lock_sha256",
                  "scenario_receipts", "forecast_fingerprints"):
        if original[field] != repeated[field]:
            raise ValueError(f"Execution receipt mismatch for {field}")

    results = read(directory / "results.json")
    audit(directory, results)
    export(directory, results)
    choices(directory, results)
    subprocess.run([sys.executable, "-B", str(HERE / "public_summary.py"), "--directory", str(directory)], check=True)
    service_files = read(HERE / "service_analysis_lock.json")["outputs"]
    names = [*original["deterministic"], *OUTCOME_FILES, *service_files, *EXPORT_FILES]
    same = {}
    for name in names:
        source, replica = sha(HERE / name), sha(directory / name)
        if source != replica:
            raise ValueError(f"Different original and replay hashes for {name}")
        same[name] = source
    return dict(verified=True, processed_utc=datetime.now(timezone.utc).isoformat(),
                scope="Fresh isolated issue pass for both scenarios and clocks, offline assessment and service audit. "
                      "Includes deterministic work, bounds, selections, original issue arrays and loss tables. "
                      "Timing and traced memory measurements describe each particular run.",
                original_execution_receipt_sha256=sha(HERE / "execution_receipt.json"),
                service_analysis_lock_sha256=sha(HERE / "service_analysis_lock.json"),
                second_execution_receipt=repeated, byte_identical_sha256=same)


def run(directory):
    for program, args in (("execute.py", ["--output-dir", str(directory)]),
                          ("outcomes.py", ["--directory", str(directory)]),
                          ("mechanism.py", ["--directory", str(directory), "--source", str(HERE / "source")])):
        subprocess.run([sys.executable, "-B", str(HERE / program), *args], check=True)
    return compare(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-existing", type=Path, help="Use a fresh run with issued, outcome and mechanism ledgers.")
    parser.add_argument("--receipt", type=Path, help="Write a new receipt to this path.")
    args = parser.parse_args()
    if args.compare_existing:
        if args.compare_existing.resolve() == HERE:
            parser.error("Choose a separate clean replay directory.")
        replay = compare(args.compare_existing.resolve())
    else:
        with tempfile.TemporaryDirectory() as temp:
            replay = run(Path(temp))
    if args.receipt:
        with args.receipt.open("x") as output:
            json.dump(replay, output, indent=2)
            output.write("\n")
    print(f"Verified {len(replay['byte_identical_sha256'])} byte-identical artifacts.")

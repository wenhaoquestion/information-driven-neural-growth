"""Re-run the isolated deployment on both clocks and compare the deterministic archives against the originals."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from make_report import check, export, memberships

HERE = Path(__file__).resolve().parent
SCORES = ("results.json", "schedule.csv.gz", "schedule_ties.csv.gz", "bounds_witness.csv.gz")
TABLES = ("north_scores.csv", "joint_scores.csv", "north_gains.csv", "joint_gains.csv",
          "shift_coverage.csv", "shift_gains.csv", "schedule_attribution.csv", "directional_shift_gains.csv",
          "coverage.csv", "availability.csv", "shift_choices.csv.gz",
          "factorial_north_gains.csv", "factorial_joint_gains.csv", "factorial_shift_gains.csv")


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compare(replica):
    original = read(HERE / "execution_receipt.json")
    repeated = read(replica / "execution_receipt.json")
    for key in ("status", "deterministic", "forecast_fingerprints", "scenario_receipts",
                "implementation_lock_sha256", "protocol_lock_sha256"):
        if original[key] != repeated[key]:
            raise ValueError("Execution receipt differs at " + key)
    scores = read(replica / "results.json")
    check(replica, scores)
    export(replica, scores)
    memberships(replica, scores)
    service = read(HERE / "service_analysis_lock.json")["outputs"]
    preserved = {}
    for name in [*original["deterministic"], *SCORES, *service, *TABLES]:
        left, right = digest(HERE / name), digest(replica / name)
        if left != right:
            raise ValueError("Byte mismatch in " + name)
        preserved[name] = left
    return dict(verified=True, processed_utc=datetime.now(timezone.utc).isoformat(),
                scope="Fresh isolated workers on the shared tape and both clocks. Original probabilities, assignments, "
                      "class-specific scores, sharp bounds, source-free commitments, service and deterministic "
                      "work compared by full-file SHA-256. Elapsed time and traced allocation are run-specific.",
                original_execution_receipt_sha256=digest(HERE / "execution_receipt.json"),
                service_analysis_lock_sha256=digest(HERE / "service_analysis_lock.json"),
                second_execution_receipt=repeated, byte_identical_sha256=preserved)


def run(replica):
    for program, args in (("execute.py", ["--output-dir", str(replica)]),
                          ("outcomes.py", ["--directory", str(replica)]),
                          ("mechanism.py", ["--directory", str(replica), "--source", str(HERE / "source")])):
        subprocess.run([sys.executable, "-B", str(HERE / program), *args], check=True)
    return compare(replica)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare-existing", type=Path, help="Use a completed independent replay directory.")
    cli.add_argument("--receipt", type=Path, help="Write a new receipt to this path.")
    args = cli.parse_args()
    if args.compare_existing:
        directory = args.compare_existing.resolve()
        if directory == HERE:
            cli.error("Expected a separate clean reproduction directory.")
        rec = compare(directory)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            rec = run(Path(tmp))
    if args.receipt:
        with args.receipt.open("x") as out:
            json.dump(rec, out, indent=2)
            out.write("\n")
    print(f"Verified {len(rec['byte_identical_sha256'])} byte-identical artifacts.")

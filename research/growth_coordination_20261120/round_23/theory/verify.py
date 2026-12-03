"""Verify the theory files and repeat the six finite/archival experiments and prediction audit."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def sha(file):
    with file.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def main():
    receipt = json.loads((HERE / "verification.json").read_bytes())
    for path, want in receipt["inputs_sha256"].items():
        if sha(HERE / path) != want:
            raise ValueError(f"Changed input: {path}")
    for check in receipt["checks"]:
        completed = subprocess.run(
            [sys.executable, "-B", str(HERE / check["script"]), *check["args"]],
            capture_output=True, check=True, timeout=240,
        )
        if hashlib.sha256(completed.stdout).hexdigest() != check["stdout_sha256"]:
            raise ValueError(f"Changed output: {check['script']}")
        print(f"PASS {check['script']}")
    print(f"Verified {len(receipt['checks'])} checks and {len(receipt['inputs_sha256'])} file fingerprints.")


if __name__ == "__main__":
    main()

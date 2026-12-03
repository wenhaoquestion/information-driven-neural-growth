"""Check the Round 22 theory receipt and repeat all six commands in fresh processes."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def digest(file):
    with file.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def verify():
    receipt = json.loads((HERE / "verification.json").read_bytes())
    for name, checksum in receipt["files_sha256"].items():
        if digest(HERE / name) != checksum:
            raise ValueError(f"File fingerprint differs for {name}")
    for check in receipt["checks"]:
        result = subprocess.run(
            [sys.executable, "-B", str(HERE / check["script"]), *check["args"]],
            check=True,
            capture_output=True,
            timeout=240,
        )
        if hashlib.sha256(result.stdout).hexdigest() != check["stdout_sha256"]:
            raise ValueError(f"Output fingerprint differs for {check['script']}")
        print(f"PASS {check['script']}")
    print(f"Verified {len(receipt['files_sha256'])} files and {len(receipt['checks'])} outputs.")


if __name__ == "__main__":
    verify()

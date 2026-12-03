"""Verify the Round 26 theory checks using only their pinned project inputs in a fresh tree."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]


def sha(file):
    with file.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def main():
    receipt = json.loads((HERE / "verification.json").read_bytes())
    with TemporaryDirectory() as folder:
        project = Path(folder).resolve()
        stage = project / HERE.relative_to(PROJECT)
        for name, want in receipt["inputs_sha256"].items():
            source = (HERE / name).resolve()
            target = project / source.relative_to(PROJECT)
            target.parent.mkdir(parents=True, exist_ok=True)
            # Keep the large, read-only assessment and forecast archives in their original storage.
            if (
                source.suffix in (".gz", ".npz", ".csv")
                or source.stat().st_size > 10_000_000
            ):
                target.symlink_to(source)
            else:
                shutil.copyfile(source, target)
            if sha(target) != want:
                raise ValueError(f"Changed input at {name}")
        for check in receipt["checks"]:
            proc = subprocess.run(
                [sys.executable, "-B", str(stage / check["script"]), *check["args"]],
                cwd=project,
                capture_output=True,
                timeout=240,
            )
            if proc.returncode:
                raise RuntimeError(f"{check['script']} failed\n{proc.stderr.decode()}")
            if hashlib.sha256(proc.stdout).hexdigest() != check["stdout_sha256"]:
                raise ValueError(f"Changed output for {check['script']}")
            print(f"PASS {check['script']}", flush=True)
    print(
        f"Verified {len(receipt['checks'])} checks and {len(receipt['inputs_sha256'])} file fingerprints."
    )


if __name__ == "__main__":
    main()

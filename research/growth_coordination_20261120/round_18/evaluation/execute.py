"""Stage the sealed Thomas Street reserved-loss contract and run it against the two pinned City editions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def execute(out):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out/"execution_receipt.json").exists():
        raise FileExistsError("Choose an output directory without an existing completed execution.")
    guide = HERE.relative_to(ROOT)
    lock = json.loads((HERE/"implementation_lock.json").read_bytes())
    package = HERE/"execution_files.zip"
    if sha(package) != lock["package_sha256"]:
        raise ValueError("execution package hash differs")
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        with zipfile.ZipFile(package) as archive:
            for name, digest in lock["sha256"].items():
                path = Path(name)
                if path.is_absolute() or ".." in path.parts:
                    raise ValueError("unsafe registered path")
                dest = stage/path
                dest.parent.mkdir(parents=True, exist_ok=True)
                if name.endswith(".gz"):
                    shutil.copyfile(ROOT/path, dest)
                else:
                    dest.write_bytes(archive.read(name))
                if sha(dest)!=digest:
                    raise ValueError("registered input differs: "+name)
        shutil.copyfile(HERE/"implementation_lock.json",stage/guide/"implementation_lock.json")
        mutex = Path("research/pivot_20261024/TRAINING.lock")
        (stage/mutex).parent.mkdir(parents=True, exist_ok=True)
        os.symlink(ROOT/mutex,stage/mutex)
        subprocess.run([sys.executable,"-B",str(stage/guide/"run.py"),"--output-dir",str(out)],cwd=stage,check=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir",required=True,type=Path)
    execute(p.parse_args().output_dir)

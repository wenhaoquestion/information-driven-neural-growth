"""Execute the sealed practical study with a clean import tree and the three pinned editions."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,required=True)
    out=parser.parse_args().output_dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    lf=HERE/"implementation_lock.json"
    lock=json.loads(lf.read_bytes())
    package=HERE/"execution_files.zip"
    guide=HERE.relative_to(ROOT)
    assert sha(package)==lock["package_sha256"]
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        with zipfile.ZipFile(package) as archive:
            for name,wanted in lock["sha256"].items():
                if Path(name).is_absolute() or ".." in Path(name).parts:
                    raise ValueError("unsafe manifest member")
                dest=stage/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                if name.endswith(".csv.gz"):
                    shutil.copyfile(ROOT/name,dest)
                else:
                    dest.write_bytes(archive.read(name))
                if sha(dest)!=wanted:
                    raise ValueError(f"frozen file differs: {name}")
        shutil.copyfile(lf,stage/guide/lf.name)
        mutex=Path("research/pivot_20261024/TRAINING.lock")
        (stage/mutex).parent.mkdir(parents=True,exist_ok=True)
        os.symlink(ROOT/mutex,stage/mutex)
        subprocess.run([sys.executable,"-B",str(stage/guide/"run.py"),"--output-dir",str(out)],check=True,cwd=stage)
    outputs=("results.json","timing.json","allocations.json","ledgers/seattle.csv.gz","ledgers/seattle_warm.csv.gz")
    doc={"verified":True,"finished_utc":datetime.now(timezone.utc).isoformat(),"implementation_sha256":sha(lf),
         "frozen_package_sha256":sha(package),"runner_exit":0,"sha256":{f:sha(out/f) for f in outputs}}
    (out/"execution_receipt.json").write_text(json.dumps(doc,indent=2)+"\n")


if __name__=="__main__":
    main()

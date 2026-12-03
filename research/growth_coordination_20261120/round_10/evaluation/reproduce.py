"""Run the original frozen evaluator in an isolated copy of its registered inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]
MANIFEST=HERE/"implementation_lock.json"
API=HERE.parent/"prototype/API.md"
CODE_DIGEST="39b872a40b003f7cf718c549bb0f61436ead41cea54361465c158e9187b78c85"
# A native Round 7 control imports two additional Round 6 modules at load time.
IMPORTS={
    "research/growth_coordination_20261120/round_06/evaluation/grow_bank.py":"4577ce4332768d18f763d32cb10b12c62251e1133ccebf6ef1dd6d0ce303ede8",
    "research/growth_coordination_20261120/round_06/checks/lead_blocks.py":"e3c2f0cae156488eff5a0877461af252d1c8ccc0e0eda47a057659e9a2e04d13",
}


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,required=True)
    out=parser.parse_args().output_dir.resolve()
    if out==HERE:
        raise ValueError("Use a separate directory for the repeat run")
    assert sha(MANIFEST)==CODE_DIGEST
    manifest=json.loads(MANIFEST.read_bytes())["sha256"]
    files={**IMPORTS,**manifest,str(MANIFEST.relative_to(PROJECT)):CODE_DIGEST}
    with TemporaryDirectory() as tmp:
        stage=Path(tmp)
        for name,expected in files.items():
            src=PROJECT/name
            if src==API:
                src=HERE/"registration/prototype_api.md"
            if sha(src)!=expected:
                raise ValueError(f"Changed input {name}")
            dest=stage/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dest)
        # Share the same advisory trial-training mutex, opened read-only by the original runner.
        lock=Path("research/pivot_20261024/TRAINING.lock")
        (stage/lock).parent.mkdir(parents=True,exist_ok=True)
        os.symlink(PROJECT/lock,stage/lock)
        runner=(HERE/"run.py").relative_to(PROJECT)
        subprocess.run([sys.executable,"-B",str(stage/runner),"--output-dir",str(out)],cwd=stage,check=True)
    for filename in ("results.json","ledgers/seattle.csv.gz","ledgers/seattle_warm.csv.gz"):
        if sha(HERE/filename)!=sha(out/filename):
            raise ValueError(f"Independent directory differs on {filename}")
    print("Frozen runner completed. Results and both ledgers match the original bytes.",flush=True)


if __name__=="__main__":
    main()

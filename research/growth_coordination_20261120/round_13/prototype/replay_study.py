"""Re-execute the registered study in a clean project and compare all outputs."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FROZEN = "e0a04311ccb097cf0e9b975284099f67bf04b4ed931cec9c4c8f5cc36e4a01b6"
ORIGINAL = "eef80dbf24e254650fc65967ffc879c325beadafbe96ec011b12c480cbe81265"
TIMERS = {"construct_ns","warm_issue_ns","warm_release_ns","scored_issue_ns","scored_release_ns",
          "first_scored_issue_ns","terminal_release_ns","native_cut_commission_ns"}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def record(path):
    """Keep every key and value except the numeric readings of the two timing groups."""
    doc=json.loads(path.read_text())
    groups={"seed_timing":0,"mean_elapsed_ns":0}
    def mask(table,group):
        assert table.keys()==TIMERS,(group,table.keys())
        for k,v in table.items():
            assert type(v) in (int,float) and v>=0
            table[k]=None
            groups[group]+=1
    for law in doc["conditions"].values():
        for row in law["seeds"]:
            for arm_times in row["timing"].values():
                for times in arm_times.values(): mask(times,"seed_timing")
        for clock in law["summary"]["clocks"].values():
            for arm in clock["policies"].values(): mask(arm["mean_elapsed_ns"],"mean_elapsed_ns")
    data=json.dumps(doc,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return dict(sha256=sha(path),normalized_sha256=hashlib.sha256(data).hexdigest(),
                masked_values=groups,normalized_bytes=len(data),workers=doc["workers"],ledgers=doc["ledgers"])


def main():
    original = HERE/"results"
    lock=HERE/"freeze.json"
    assert sha(lock)==FROZEN and sha(original/"controlled.json")==ORIGINAL
    manifest=json.loads(lock.read_text())["sha256"]
    original_record=record(original/"controlled.json")
    now=lambda:datetime.now(timezone.utc).isoformat()
    receipt=dict(started_utc=now(),freeze_sha256=FROZEN,driver_sha256=sha(Path(__file__)),
                 staged_file_count=len(manifest)+1,staged_files=sorted([*manifest,str(lock.relative_to(ROOT))]),
                 canonicalization="UTF-8 JSON with sorted keys and compact separators. Replace only the eight "
                     "registered numeric timers at each seed/clock/policy timing object and their eight matching "
                     "clock/policy mean_elapsed_ns values by null. All other metadata, data, decisions and costs are compared.",
                 original_record=original_record)
    with tempfile.TemporaryDirectory(prefix="r13_registered_replay_") as directory:
        project=Path(directory)/"project"
        for name,expected in {**manifest,str(lock.relative_to(ROOT)):FROZEN}.items():
            rel=Path(name)
            assert not rel.is_absolute() and ".." not in rel.parts
            target=project/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/rel,target)
            assert sha(target)==expected,name
        assert sorted(str(f.relative_to(project)) for f in project.rglob("*") if f.is_file())==receipt["staged_files"]
        local=project/HERE.relative_to(ROOT)
        env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON")}
        env.update(PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1",OPENBLAS_NUM_THREADS="1",
                   VECLIB_MAXIMUM_THREADS="1",OMP_NUM_THREADS="1")
        subprocess.run([sys.executable,"-B",str(local/"study.py"),str(original_record["workers"])],
                       cwd=project,env=env,check=True)
        output=local/"results"
        new=record(output/"controlled.json")
        receipt["rerun_record"]=new
        mismatch=[]
        if original_record["normalized_sha256"]!=new["normalized_sha256"]:
            mismatch.append("controlled.json")
        receipt["archives"]={}
        for name,expected in original_record["ledgers"].items():
            a,b=sha(original/name),sha(output/name)
            assert a==expected
            receipt["archives"][name]=dict(original_sha256=a,rerun_sha256=b,byte_identical=a==b)
            if a!=b: mismatch.append(name)
        receipt["all_nontiming_values_identical"]="controlled.json" not in mismatch
        receipt["all_archive_bytes_identical"]=all(v["byte_identical"] for v in receipt["archives"].values())
        receipt["different_outputs"]=mismatch
        if mismatch:
            saved=HERE/"reproduction_differences"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            saved.mkdir(parents=True)
            for name in mismatch:
                shutil.copyfile(output/name,saved/name)
            receipt["saved_rerun_differences"]=str(saved.relative_to(ROOT))
        receipt["status"]="FAIL" if mismatch else "PASS"
    receipt["finished_utc"]=now()
    (HERE/"reproduction.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
    print(receipt["status"],receipt["different_outputs"],flush=True)
    if mismatch: raise SystemExit(1)


if __name__=="__main__":
    main()

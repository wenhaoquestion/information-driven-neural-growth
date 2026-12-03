"""Re-execute the registered study in a clean project and compare all outputs."""
from datetime import datetime, timezone
import hashlib
import json
import mmap
import re
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TIMERS = {"construct_ns","warm_issue_ns","warm_release_ns","scored_issue_ns","scored_release_ns",
          "first_scored_issue_ns","terminal_release_ns","native_commission_ns"}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def record(path):
    """Hash every serialized byte except numeric measurements in the two timing objects."""
    groups={"seed_timing":0,"mean_elapsed_ns":0}
    digest=hashlib.sha256()
    n=0
    decoder=json.JSONDecoder()

    def mask(table,group):
        assert set(table)==TIMERS,(group,table.keys())
        for key,value in table.items():
            assert type(value) in (int,float) and value>=0
            table[key]=None
            groups[group]+=1

    with path.open("rb") as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as buf:
        offset=0
        for hit in re.finditer(rb'"(timing|mean_elapsed_ns)":',buf):
            start=hit.end()
            # Native timing objects contain only ASCII keys and numbers. Decode
            # the object and calculate the exact end of its original byte span.
            frag=buf[start:start+65536].decode("ascii",errors="replace")
            value,length=decoder.raw_decode(frag)
            if hit.group(1)==b'timing':
                assert set(value)=={'1','2'}
                for arms in value.values():
                    assert len(arms)==11
                    for table in arms.values():mask(table,'seed_timing')
            else:mask(value,'mean_elapsed_ns')
            part=buf[offset:start];digest.update(part);n+=len(part)
            part=json.dumps(value,separators=(',',':'),allow_nan=False).encode('ascii')
            digest.update(part);n+=len(part)
            offset=start+length
        part=buf[offset:];digest.update(part);n+=len(part)
        pattern=b',"ledgers":'
        at=buf.rfind(pattern)
        assert at>=0
        ledgers,_=decoder.raw_decode(buf[at+len(pattern):at+len(pattern)+8192].decode('ascii'))
        workers=int(re.search(rb'"workers":([0-9]+)',buf[:16384]).group(1))
    assert groups=={'seed_timing':120*2*11*8,'mean_elapsed_ns':5*2*11*8}
    return dict(sha256=sha(path),normalized_sha256=digest.hexdigest(),masked_values=groups,
                normalized_bytes=n,workers=workers,ledgers=ledgers)


def main():
    original = HERE/"results"
    lock=HERE/"freeze.json"
    runtime=json.loads((original/"runtime.json").read_text())
    freeze_hash=sha(lock)
    assert freeze_hash==runtime["freeze_sha256"] and sha(original/"controlled.json")==runtime["controlled_sha256"]
    manifest=json.loads(lock.read_text())["sha256"]
    original_record=record(original/"controlled.json")
    now=lambda:datetime.now(timezone.utc).isoformat()
    receipt=dict(started_utc=now(),freeze_sha256=freeze_hash,driver_sha256=sha(Path(__file__)),
                 staged_file_count=len(manifest)+1,staged_files=sorted([*manifest,str(lock.relative_to(ROOT))]),
                 canonicalization="Hash the original serialized bytes, replacing only the eight "
                     "registered numeric timers at each seed/clock/policy timing object and their eight matching "
                     "clock/policy mean_elapsed_ns values by null. All other metadata, data, decisions and costs are compared.",
                 original_record=original_record)
    with tempfile.TemporaryDirectory(prefix="r15_registered_replay_") as directory:
        project=Path(directory)/"project"
        for name,expected in {**manifest,str(lock.relative_to(ROOT)):freeze_hash}.items():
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

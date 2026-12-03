"""Stage frozen sources and reproduce every registered case archive and deterministic event receipt."""
import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"results"
TIMERS={"construct_ns","warm_issue_ns","warm_release_ns","scored_issue_ns","scored_release_ns",
        "terminal_release_ns","first_scored_issue_ns","native_commission_ns"}


def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    started=utc();runtime=json.loads((OUT/"runtime.json").read_text())
    freeze=HERE/"freeze.json";files=json.loads(freeze.read_text())["sha256"]
    assert sha(freeze)==runtime["freeze_sha256"]
    manifest=json.loads((OUT/"controlled.json").read_text())
    assert sha(OUT/"controlled.json")==runtime["controlled_sha256"]
    result={}
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        layers={**files,str(freeze.relative_to(ROOT)):sha(freeze)}
        for name,digest in layers.items():
            assert sha(ROOT/name)==digest
            target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
            assert sha(target)==digest
        copy=root/HERE.relative_to(ROOT)
        env=dict(os.environ,**runtime["thread_environment"])
        subprocess.run([sys.executable,"-B",str(copy/"study.py"),str(runtime["workers"])],cwd=root,env=env,check=True)
        rerun=copy/"results";rep=json.loads((rerun/"controlled.json").read_text())
        orig_hashes=manifest.pop("event_ledgers");new_hashes=rep.pop("event_ledgers")
        assert manifest==rep
        for law in manifest["conditions"]:
            name=f"{law}.npz";log=f"{law}.jsonl.gz"
            a,b=sha(OUT/name),sha(rerun/name)
            assert a==b==manifest["ledgers"][name]
            assert sha(OUT/log)==orig_hashes[log] and sha(rerun/log)==new_hashes[log]
            digest=hashlib.sha256();timers=0
            with gzip.open(OUT/log,"rt") as lhs,gzip.open(rerun/log,"rt") as rhs:
                for seed,one,two in zip(manifest["seeds"],lhs,rhs,strict=True):
                    v,w=json.loads(one),json.loads(two);assert v["seed"]==w["seed"]==seed
                    ta,tb=v.pop("timing"),w.pop("timing"); assert set(ta)==set(tb)=={"1","2"}
                    for delay in ta:
                        assert set(ta[delay])==set(tb[delay])==set(manifest["native_policies"])
                        for mode in ta[delay]:
                            assert set(ta[delay][mode])==set(tb[delay][mode])==TIMERS
                            timers+=len(TIMERS)
                    assert v==w,(law,seed)
                    digest.update(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n")
            result[law]=dict(original_npz_sha256=a,rerun_npz_sha256=b,original_events_sha256=orig_hashes[log],
                rerun_events_sha256=new_hashes[log],all_nontiming_events_sha256=digest.hexdigest(),masked_timers=timers,
                case_archive_byte_identical=True,all_nontiming_seed_fields_equal=True)
    receipt=dict(status="PASS",started_utc=started,finished_utc=utc(),freeze_sha256=sha(freeze),files_staged=len(layers),
                 controlled_sha256=runtime["controlled_sha256"],driver_sha256=sha(Path(__file__)),
                 comparison="Case archive bytes and entire controlled manifest except hashes of timed event streams. Parsed full seed event records compared after omitting only eight named per-arm timers. Original timer-bearing files retained.",laws=result)
    (HERE/"reproduction.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print("Clean staged replay PASS",flush=True)


if __name__=="__main__":main()

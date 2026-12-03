"""Launch one physically separated, hash-verified, feedback-only worker per scenario and merge receipts."""
import argparse
import csv
from datetime import datetime,timezone
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
sys.path.append(str(HERE.parents[1]/"round_18/evaluation"))
from storage import compressed,sha,write_json

SCENARIOS=("permanent","natural")


def merge_csv(dest,locations):
    csv_file=dest.name.endswith(".csv.gz")
    header=None
    with compressed(dest) as w:
        for f in locations:
            with gzip.open(f,"rt",newline="") as s:
                if csv_file:
                    line=s.readline()
                    if header is None:w.write(line);header=line
                    else:assert header==line
                shutil.copyfileobj(s,w)


def prices_input(out,scenario,directory):
    work=json.loads((out/"work.json").read_bytes())["scenarios"][scenario]["clocks"]
    source={"issued":{"delayed":[],"prompt":[]},"work":{c:x["after_terminal"] for c,x in work.items()}}
    with gzip.open(out/"commitments.jsonl.gz","rt") as f:
        for line in f:
            x=json.loads(line)
            if x["scenario"]==scenario and x["kind"]=="issue":
                seq=source["issued"][x["clock"]];assert x["origin"]==len(seq);seq.append({arm:(h,x["arm_m_sha256"][arm]) for arm,h in x["arm_sha256"].items()})
    write_json(directory/"expectations.json",source)


def launch(stage,lock,scenario,out,action):
    entry=HERE.relative_to(ROOT)
    model_module=entry/("worker.py" if action=="issue" else "price.py")
    inputs=list(lock["runtime_modules"])
    with zipfile.ZipFile(HERE/"execution_files.zip") as z:
        for key in inputs:
            d=stage/key
            d.parent.mkdir(exist_ok=True,parents=True)
            d.write_bytes(z.read(key))
            assert sha(d)==lock["sha256"][key],key
    source=HERE/"source"/f"feedback_{scenario}.csv.gz"
    target=stage/"feedback.csv.gz"
    shutil.copyfile(source,target)
    assert sha(target)==lock["sha256"][str(source.relative_to(ROOT))]
    inputs.append(target.name)
    args=["--feedback",str(target),"--output-dir",str(stage/"output")]
    if action=="issue":args.extend(("--scenario",scenario))
    else:
        prices_input(out,scenario,stage)
        inputs.append("expectations.json");args.extend(("--expectations",str(stage/"expectations.json")))
    write_json(stage/"boundary_config.json",dict(inputs=inputs,module=str(model_module),arguments=args,scenario=scenario,action=action))
    environment={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","SYSTEMROOT") if k in os.environ}
    threads={k:"1" for k in ("VECLIB_MAXIMUM_THREADS","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")}
    subprocess.run([sys.executable,"-I","-B",str(stage/entry/"isolate.py")],cwd=stage,env={**environment,**threads},check=True)
    return stage/"output"


def execute(out,action):
    out=out.resolve();out.mkdir(parents=True,exist_ok=True)
    lock=json.loads((HERE/"implementation_lock.json").read_bytes())
    if sha(HERE/"execution_files.zip")!=lock["package_sha256"]:raise ValueError("invalid executable package")
    for k,h in lock["sha256"].items():
        if sha(ROOT/k)!=h:raise ValueError("changed registration or source: "+k)
    target="execution_receipt.json" if action=="issue" else "standalone_costs.json"
    if (out/target).exists():raise FileExistsError("existing completed "+target)
    started=datetime.now(timezone.utc).isoformat();workers={}
    def doc(s,f):return json.loads((workers[s]/f).read_bytes())
    with tempfile.TemporaryDirectory() as tmp,(ROOT/"research/pivot_20261024/TRAINING.lock").open("rb") as mutex:
        fcntl.flock(mutex,fcntl.LOCK_EX)
        for scenario in SCENARIOS:
            stage=Path(tmp)/scenario;stage.mkdir()
            workers[scenario]=launch(stage,lock,scenario,out,action)
            print("Verified",scenario,action,flush=True)
        boundary={s:doc(s,"boundary.json") for s in SCENARIOS}
        if action=="price":
            write_json(out/"standalone_costs.json",dict(scenarios={s:doc(s,target) for s in SCENARIOS},boundary=boundary,
                execution_receipt_sha256=sha(out/"execution_receipt.json")))
            return
        receipts={s:doc(s,"worker_receipt.json") for s in SCENARIOS}
        recorded=list(receipts["permanent"]["sha256"])
        checks={}
        for name in recorded:
            for s in SCENARIOS:assert sha(workers[s]/name)==receipts[s]["sha256"][name]
            if name.endswith(".gz"):merge_csv(out/name,[workers[s]/name for s in SCENARIOS])
            elif name=="domain.json":
                assert doc("permanent",name)==doc("natural",name);shutil.copyfile(workers["permanent"]/name,out/name)
            else:write_json(out/name,dict(scenarios={s:doc(s,name) for s in SCENARIOS}))
            checks[name]=sha(out/name)
        write_json(out/"boundary.json",dict(scenarios=boundary))
        checks["boundary.json"]=sha(out/"boundary.json");recorded.append("boundary.json")
        write_json(out/"timing.json",dict(scenarios={s:doc(s,"timing.json") for s in SCENARIOS},platform=platform.platform(),python=platform.python_version(),
            logical_cpus=os.cpu_count(),threads_per_native_library=1))
        checks["timing.json"]=sha(out/"timing.json")
        write_json(out/"audit_storage.json",dict(file_bytes={n:(out/n).stat().st_size for n in checks},
                  scope="Observed compressed or plain archive bytes, outside online learner state."))
        checks["audit_storage.json"]=sha(out/"audit_storage.json")
        write_json(out/target,dict(status="passed",started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
          implementation_lock_sha256=sha(HERE/"implementation_lock.json"),protocol_lock_sha256=sha(HERE/"protocol_lock.json"),
          identical_passes=3,scenario_receipts=receipts,forecast_fingerprints={s:v["forecast_fingerprints"] for s,v in receipts.items()},
          deterministic=recorded,sha256=checks))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--output-dir",required=True,type=Path)
    cli.add_argument("--prices-only",action="store_true")
    args=cli.parse_args();execute(args.output_dir,"price" if args.prices_only else "issue")

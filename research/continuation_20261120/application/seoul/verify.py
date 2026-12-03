"""Audit the held-out Seoul stream against the source and replay the frozen experiment."""
import argparse
import csv
from datetime import datetime, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE)
    parser.add_argument("--archive",type=Path,default=HERE/"data"/"seoul.zip")
    a=parser.parse_args()
    metrics=json.loads((a.out/"metrics.json").read_text())
    arms=metrics["groups"]["all"]["arms"]
    sums={k:[0.,0.,0] for k in arms}
    yes=saturated=missing=0
    prev=None
    old_count=None
    with ZipFile(a.archive) as z, z.open("SeoulBikeData.csv") as member, \
        io.TextIOWrapper(member,encoding="latin-1",newline="") as source,\
        (a.out/"hourly.csv").open(newline="") as outfile:
        trace=csv.DictReader(outfile)
        for i,record in enumerate(csv.DictReader(source)):
            stamp=datetime.strptime(record["Date"],"%d/%m/%Y").replace(hour=int(record["Hour"]))
            current=int(record["Rented Bike Count"])
            if i>=4380:
                line=next(trace)
                assert stamp==datetime.fromisoformat(line["timestamp"])
                history=old_count if prev+timedelta(hours=1)==stamp else None
                assert line["previous_count"]==(str(history) if history is not None else "")
                assert int(line["working_day"])==int(stamp.weekday()<5 and record["Holiday"]=="No Holiday")
                y=int(current>=200)
                assert int(line["target"])==y
                yes+=y
                missing+=int(history is None)
                saturated+=int(history is not None and history>=450)
                for arm in arms:
                    p=float(line[arm])
                    sums[arm][0]+= -math.log(p if y else 1-p)
                    sums[arm][1]+= (p-y)**2
                    sums[arm][2]+= int((p>=.5)==bool(y))
            prev,old_count=stamp,current
        assert i+1==8760 and next(trace,None) is None
    assert metrics["halves"]["scored"]["previous_450_or_higher"]==saturated
    assert metrics["halves"]["scored"]["previous_missing"]==missing
    assert metrics["halves"]["scored"]["positive"]==yes
    for arm,v in sums.items():
        for k,val in zip(("log_loss","brier","accuracy"),v):
            assert abs(val/4380-arms[arm][k])<1e-12
    with tempfile.TemporaryDirectory(prefix="grow-seoul-") as tmp:
        subprocess.run([sys.executable,"-B",str(HERE/"run.py"),"--out",tmp,"--archive",str(a.archive)],
                       check=True,stdout=subprocess.DEVNULL)
        matching={}
        for filename in ("hourly.csv","metrics.json","state_2018.json"):
            b=(a.out/filename).read_bytes()
            assert b==(Path(tmp)/filename).read_bytes()
            matching[filename]=hashlib.sha256(b).hexdigest()
        meta=json.loads((Path(tmp)/"run_receipt.json").read_text())
    verification={"source_rows_verified":8760,"scored_rows_verified":4380,"forecast_columns_scored":list(arms),
                  "byte_identical_full_replay_sha256":matching,"replay":meta}
    (a.out/"verification.json").write_text(json.dumps(verification,indent=2)+"\n")
    print(json.dumps(matching))


if __name__=="__main__":
    main()

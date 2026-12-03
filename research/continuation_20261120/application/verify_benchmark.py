"""Check every timestamp, raw forecast and reported overall score, then replay."""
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

sys.dont_write_bytecode = True
from features import feature_bits
from model import GrowingBernoulliTree

HERE = Path(__file__).resolve().parent
ARMS = ("growing", "frozen_routing", "stratified", "logistic", "monthly_cart", "mixture")
FILES = ("bike_tree_2011.json","bike_tree.json","metrics.json","hourly_predictions.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE)
    parser.add_argument("--archive",type=Path,default=HERE/"data"/"bike+sharing+dataset.zip")
    args = parser.parse_args()
    metrics = json.loads((args.out/"metrics.json").read_text())
    adaptive = GrowingBernoulliTree.load(args.out/"bike_tree_2011.json")
    frozen = GrowingBernoulliTree.load(args.out/"bike_tree_2011.json")
    frozen.max_leaves = frozen.leaf_count
    total = {arm:[0.,0.,0] for arm in ARMS}
    dates, n2011, positive, missing = set(),0,0,0
    prior_time,prior_count = None,None
    with ZipFile(args.archive) as z, z.open("hour.csv") as file, io.TextIOWrapper(file,newline="") as f, \
         (args.out/"hourly_predictions.csv").open(newline="") as tracefile:
        trace = csv.DictReader(tracefile)
        for record in csv.DictReader(f):
            date = datetime.strptime(record["dteday"]+" "+record["hr"], "%Y-%m-%d %H")
            if date.year==2012:
                row = next(trace)
                assert date.isoformat()==row["timestamp"] and date not in dates
                dates.add(date)
                is_contiguous = date-timedelta(hours=1)==prior_time
                lag = prior_count if is_contiguous else None
                missing += int(lag is None)
                assert row["previous_count"] == (str(lag) if is_contiguous else "")
                bits = feature_bits(date,int(record["workingday"]),lag)
                assert adaptive.predict(bits) == float(row["growing"])
                assert frozen.predict(bits) == float(row["frozen_routing"])
                assert int(row["width_before"]) == adaptive.leaf_count
                outcome = int(int(record["cnt"]) >= 200)
                positive += outcome
                assert outcome==int(row["target"])
                adaptive.update(bits,outcome)
                frozen.update(bits,outcome)
                assert int(row["width_after"]) == adaptive.leaf_count
                for arm in ARMS:
                    p=float(row[arm])
                    total[arm][0]+= -math.log(p) if outcome else -math.log1p(-p)
                    total[arm][1]+=(p-outcome)**2
                    total[arm][2]+=int((p>=.5)==bool(outcome))
            else:
                assert date.year==2011
                n2011 += 1
            prior_time,prior_count = date,int(record["cnt"])
        assert next(trace,None) is None
    assert len(dates)==metrics["groups"]["all"]["n"] and positive==metrics["groups"]["all"]["positive"]
    assert n2011==metrics["warmup_2011"]["n"] and missing==metrics["missing_lag_by_year"]["2012"]
    for arm,(ll,bs,acc) in total.items():
        for name,value in zip(("log_loss","brier","accuracy"),(ll,bs,acc)):
            assert abs(value/len(dates)-metrics["groups"]["all"]["arms"][arm][name])<1e-12
    hashed = {}
    with tempfile.TemporaryDirectory(prefix="bike-replay-") as tmp:
        cmd = [sys.executable,"-B",str(HERE/"benchmark.py"),"--archive",str(args.archive),"--out",tmp]
        subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
        for f in FILES:
            original=(args.out/f).read_bytes()
            assert original==(Path(tmp)/f).read_bytes(), f
            hashed[f]=hashlib.sha256(original).hexdigest()
        replay_receipt=json.loads((Path(tmp)/"run_receipt.json").read_text())
    receipt = dict(rechecked="All timestamps, immediate lags, labels, two trees' pre-update predictions and six overall scores",
                   verified_forecasts=len(dates),matching_full_replay_sha256=hashed,replay_run=replay_receipt)
    (args.out/"verification.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"verified_timestamps":len(dates),"byte_identical_outputs":len(hashed)}))


if __name__=="__main__":
    main()

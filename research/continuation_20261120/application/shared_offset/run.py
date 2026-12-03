"""Score the shared-offset null on the two existing chronological city protocols."""
import csv
import copy
from datetime import datetime, timedelta
import fcntl
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
APP = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(APP))
from benchmark import ARCHIVE, EXPECTED_HASH, LOCK, logloss
from features import FEATURE_NAMES, feature_bits
from state import DemandModel
from branch import CalibratedGrowth


def run(city):
    dc = city == "Washington"
    archive = ARCHIVE if dc else APP/"seoul/data/seoul.zip"
    expected = EXPECTED_HASH if dc else "139e9908f0a3544bb222386855c9ce107e96467306bb8e4ce936aab59e7baac4"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
    model = DemandModel()
    learner = model.tree
    common = CalibratedGrowth(len(FEATURE_NAMES),cap=1)
    last_stamp = last_count = None
    sample = positives = 0
    losses = {k:0. for k in ("shared_offset_tree","single_offset","ftrl","guarded","frozen_routing")}
    months = {}
    squared_errors = dict.fromkeys(losses,0.)
    width_at_cut = None
    frozen = None
    with ZipFile(archive) as z, z.open("hour.csv" if dc else "SeoulBikeData.csv") as handle, \
         io.TextIOWrapper(handle,encoding="utf8" if dc else "latin-1",newline="") as stream:
        for k,row in enumerate(csv.DictReader(stream),1):
            if dc:
                t = datetime.fromisoformat(row["dteday"]) + timedelta(hours=int(row["hr"]))
                workday = bool(int(row["workingday"]))
                scored = t.year == 2012
            else:
                t = datetime.strptime(row["Date"]+" "+row["Hour"],"%d/%m/%Y %H")
                workday = t.weekday()<5 and row["Holiday"]=="No Holiday"
                scored = k>4380
            if last_stamp and t<=last_stamp:
                raise ValueError("chronological order required")
            lag = last_count if last_stamp and t-last_stamp==timedelta(hours=1) else None
            bits = feature_bits(t,workday,lag)
            if scored and width_at_cut is None:
                width_at_cut = len(learner.events)+1
                frozen = copy.deepcopy(learner)
                frozen.cap = width_at_cut
                model.log_model_odds = 0.0  # launch the guard with equal weights
            f = model.predict(t,workday,lag)
            q = f["base"]
            p0, i0 = common.forecast(q,bits)
            count = int(row["cnt"] if dc else row["Rented Bike Count"])
            y = int(count >= 200)
            if scored:
                sample += 1
                positives += y
                month = months.setdefault(t.strftime("%Y-%m"),{"n":0, "loss":dict.fromkeys(losses,0.)})
                month["n"] += 1
                fixed, fixed_id = frozen.forecast(q,bits)
                for arm,pred in zip(losses,(f["adaptive"],p0,q,f["guarded"],fixed)):
                    realized = logloss(pred,y)
                    losses[arm] += realized
                    month["loss"][arm] += realized
                    squared_errors[arm] += (pred-y)**2
            if scored:
                frozen.update(q,bits,y,fixed_id)
            model.learn(t,workday,count,lag)
            common.update(q,bits,y,i0)
            last_stamp,last_count = t,count
    model.save(HERE/(city.lower()+".json"))
    restored = DemandModel.load(HERE/(city.lower()+".json"))
    future = last_stamp+timedelta(hours=1)
    assert restored.predict(future,False)==model.predict(future,False)
    delta = losses["guarded"]-min(losses["shared_offset_tree"],losses["ftrl"])
    assert -1e-8 < delta <= 0.69314718056+1e-8
    for month in months.values():
        month["loss"] = {k:v/month["n"] for k,v in month["loss"].items()}
    return {"guard_excess_total_nats":delta,"monthly":months,
            "brier":{k:v/sample for k,v in squared_errors.items()},"n":sample,"positive":positives,"log_loss":{k:v/sample for k,v in losses.items()},
            "initial_leaves":width_at_cut,"final_leaves":len(learner.events)+1,"events":learner.events}


def check():
    # First stream has the same 3/4 rate in each half. Second has opposite extremes.
    for hetero in (False,True):
        tree = CalibratedGrowth(1)
        for i in range(600):
            bit = i%2
            y = bit if hetero else int((i//2)%4 != 0)
            _, idx = tree.forecast(.5,(bit,))
            tree.update(.5,(bit,),y,idx)
        assert bool(tree.events) == hetero


if __name__ == "__main__":
    check()
    with LOCK.open("rb") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        result = {city:run(city) for city in ("Washington","Seoul")}
    (HERE/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    for city,r in result.items():
        print(city,r["log_loss"],r["initial_leaves"],r["final_leaves"])
